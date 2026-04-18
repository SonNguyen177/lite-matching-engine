"""REST API routes for market control, stock config, and order submission."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..state import app_state, MarketStatus
from ..engine.order import Order, OrderSide, OrderType
from ..engine.matching import match_order
from ..stocks.config import SUPPORTED_SYMBOLS

router = APIRouter(prefix="/api")


# ------------------------------------------------------------------
# Request / Response schemas
# ------------------------------------------------------------------

class OrderRequest(BaseModel):
    symbol: str
    side: str        # "BUY" | "SELL"
    order_type: str  # "LIMIT" | "MARKET"
    price: float | None = None
    qty: int
    cl_ord_id: str = ""


class StockConfigUpdate(BaseModel):
    floor: float | None = None
    ceiling: float | None = None
    price_step: float | None = None
    qty_step: int | None = None


# ------------------------------------------------------------------
# Market control
# ------------------------------------------------------------------

@router.post("/market/start")
async def start_market():
    app_state.market_status = MarketStatus.OPEN
    log = app_state.add_log("OUT", "REST", "Market OPENED")
    await app_state.broadcast_admin({"type": "market_status", "status": "OPEN"})
    await app_state.broadcast_admin({"type": "log", "entry": log.to_dict()})
    return {"status": "OPEN"}


@router.post("/market/stop")
async def stop_market():
    app_state.market_status = MarketStatus.CLOSED
    log = app_state.add_log("OUT", "REST", "Market CLOSED")
    await app_state.broadcast_admin({"type": "market_status", "status": "CLOSED"})
    await app_state.broadcast_admin({"type": "log", "entry": log.to_dict()})
    return {"status": "CLOSED"}


@router.get("/market/status")
async def market_status():
    return {"status": app_state.market_status.value}


# ------------------------------------------------------------------
# Stock config
# ------------------------------------------------------------------

@router.get("/stocks")
async def list_stocks():
    return {sym: cfg.to_dict() for sym, cfg in app_state.stock_configs.items()}


@router.get("/stocks/{symbol}")
async def get_stock(symbol: str):
    symbol = symbol.upper()
    cfg = app_state.stock_configs.get(symbol)
    if cfg is None:
        raise HTTPException(404, f"Unknown symbol: {symbol}")
    return cfg.to_dict()


@router.put("/stocks/{symbol}")
async def update_stock(symbol: str, body: StockConfigUpdate):
    symbol = symbol.upper()
    cfg = app_state.stock_configs.get(symbol)
    if cfg is None:
        raise HTTPException(404, f"Unknown symbol: {symbol}")

    if body.floor is not None:
        cfg.floor = body.floor
    if body.ceiling is not None:
        cfg.ceiling = body.ceiling
    if body.price_step is not None:
        cfg.price_step = body.price_step
    if body.qty_step is not None:
        cfg.qty_step = body.qty_step

    if cfg.floor >= cfg.ceiling:
        raise HTTPException(400, "Floor must be less than ceiling")

    log = app_state.add_log("IN", "REST", f"Updated config for {symbol}")
    await app_state.broadcast_admin({"type": "stock_config", "config": cfg.to_dict()})
    await app_state.broadcast_admin({"type": "log", "entry": log.to_dict()})
    return cfg.to_dict()


# ------------------------------------------------------------------
# Orders
# ------------------------------------------------------------------

@router.post("/orders")
async def submit_order(req: OrderRequest):
    # Validate market is open
    if app_state.market_status != MarketStatus.OPEN:
        raise HTTPException(400, "Market is closed")

    symbol = req.symbol.upper()
    if symbol not in SUPPORTED_SYMBOLS:
        raise HTTPException(400, f"Unsupported symbol: {symbol}")

    try:
        side = OrderSide(req.side.upper())
    except ValueError:
        raise HTTPException(400, f"Invalid side: {req.side}")

    try:
        order_type = OrderType(req.order_type.upper())
    except ValueError:
        raise HTTPException(400, f"Invalid order_type: {req.order_type}")

    # Validate price for limit orders
    cfg = app_state.stock_configs[symbol]
    if order_type == OrderType.LIMIT:
        if req.price is None:
            raise HTTPException(400, "Price required for limit orders")
        if not cfg.validate_price(req.price):
            raise HTTPException(
                400,
                f"Price {req.price} invalid: must be between {cfg.floor}-{cfg.ceiling}, step {cfg.price_step}",
            )
    if not cfg.validate_qty(req.qty):
        raise HTTPException(
            400,
            f"Qty {req.qty} invalid: must be positive multiple of {cfg.qty_step}",
        )

    order = Order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        price=req.price,
        qty=req.qty,
        cl_ord_id=req.cl_ord_id,
        source="REST",
    )

    book = app_state.order_books[symbol]
    trades = match_order(order, book)
    app_state.all_orders.append(order)
    app_state.trades.extend(trades)

    # Log
    log = app_state.add_log(
        "IN", "REST",
        f"Order {order.order_id[:8]} {side.value} {order_type.value} {symbol} "
        f"qty={req.qty} price={req.price} → {order.status.value}",
    )

    # Broadcast updates
    snapshot = book.get_snapshot()
    await app_state.broadcast_market_data({
        "type": "book_update",
        "book": snapshot,
    })
    for t in trades:
        await app_state.broadcast_market_data({
            "type": "trade",
            "trade": t.to_dict(),
        })
    await app_state.broadcast_admin({"type": "log", "entry": log.to_dict()})

    return {
        "order": order.to_dict(),
        "trades": [t.to_dict() for t in trades],
    }


@router.get("/orders/{symbol}")
async def get_orders(symbol: str):
    symbol = symbol.upper()
    if symbol not in SUPPORTED_SYMBOLS:
        raise HTTPException(400, f"Unsupported symbol: {symbol}")
    book = app_state.order_books[symbol]
    return [o.to_dict() for o in book.all_orders()]


@router.get("/trades")
async def get_all_trades():
    return [t.to_dict() for t in app_state.trades]


@router.get("/trades/{symbol}")
async def get_trades(symbol: str):
    symbol = symbol.upper()
    if symbol not in SUPPORTED_SYMBOLS:
        raise HTTPException(400, f"Unsupported symbol: {symbol}")
    return [t.to_dict() for t in app_state.trades if t.symbol == symbol]


# ------------------------------------------------------------------
# Clients
# ------------------------------------------------------------------

@router.get("/clients/count")
async def client_count():
    return {
        "ws_clients": len(app_state.market_data_clients),
        "fix_clients": app_state.fix_client_count,
        "total": app_state.total_clients(),
    }


# ------------------------------------------------------------------
# Comm logs
# ------------------------------------------------------------------

@router.get("/logs")
async def get_logs():
    return [l.to_dict() for l in app_state.comm_logs]
