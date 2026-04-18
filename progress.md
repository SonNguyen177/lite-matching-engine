# Implementation Progress

## Phases

| Phase | Status | Description |
|-------|--------|-------------|
| 1 | ✅ Done | Core matching engine (Order, OrderBook, MatchingEngine, Trade) |
| 2 | ✅ Done | FastAPI REST + WebSocket API |
| 3 | ✅ Done | FIX 4.4 TCP server |
| 4 | ✅ Done | Admin React UI |
| 5 | ✅ Done | Client React UI |

## Phase 1 — Core Matching Engine

### Files Created
- `exchange/engine/pyproject.toml` — UV project config
- `exchange/engine/src/engine/order.py` — Order model, OrderStatus enum
- `exchange/engine/src/engine/trade.py` — Trade model
- `exchange/engine/src/engine/order_book.py` — SortedDict-based order book
- `exchange/engine/src/engine/matching.py` — Price-time priority matching
- `exchange/engine/src/stocks/config.py` — ACB, FPT, VCK stock configs
- `exchange/engine/tests/test_order_book.py` — Order book unit tests
- `exchange/engine/tests/test_matching.py` — Matching algorithm unit tests

### Design Decisions
- Bids stored with negated keys in SortedDict (highest price first)
- Asks stored with positive keys (lowest price first)
- FIFO deque per price level for time priority
- Market orders match against best available price; if book empty, order is cancelled

## Phase 2 — FastAPI REST + WebSocket API

### Files Created
- `exchange/engine/src/state.py` — Global AppState (market status, order books, trades, WS clients, logs)
- `exchange/engine/src/api/rest.py` — REST routes: market control, stock config CRUD, order submission, trades, client count
- `exchange/engine/src/api/ws.py` — WebSocket endpoints: `/ws/market-data` (snapshot + live updates), `/ws/admin` (admin feed)
- `exchange/engine/src/main.py` — FastAPI app entry point with CORS and lifespan
- `exchange/engine/tests/test_api.py` — 14 API integration tests

### REST Endpoints
- `POST /api/market/start|stop` — Market control
- `GET /api/market/status` — Current market status
- `GET|PUT /api/stocks/{symbol}` — Stock config CRUD
- `POST /api/orders` — Submit order (validates market open, price/qty steps)
- `GET /api/orders/{symbol}` — Resting orders for a symbol
- `GET /api/trades[/{symbol}]` — Trade history
- `GET /api/clients/count` — Connected clients (WS + FIX)
- `GET /api/logs` — Communication logs

### Tests: 14/14 passed ✅

## Phase 3 — FIX 4.4 TCP Server

### Files Created
- `exchange/engine/src/fix/messages.py` — simplefix message builders/parsers (Logon, Logout, Heartbeat, ExecutionReport, MarketDataSnapshot, Reject)
- `exchange/engine/src/fix/session.py` — Per-connection FIX session state (seq nums, heartbeat, subscriptions)
- `exchange/engine/src/fix/server.py` — asyncio TCP server on port 9876; handles Logon(A), Logout(5), Heartbeat(0), NewOrderSingle(D), MarketDataRequest(V)
- `exchange/engine/tests/test_fix_messages.py` — 7 message encode/decode tests
- `exchange/engine/tests/test_fix_server.py` — 5 TCP integration tests (logon, reject, order, fill, market data)

### Supported FIX Messages
- **Inbound**: Logon (A), Logout (5), Heartbeat (0), TestRequest (1), NewOrderSingle (D), MarketDataRequest (V)
- **Outbound**: Logon (A), Logout (5), Heartbeat (0), ExecutionReport (8), MarketDataSnapshotFullRefresh (W), Reject (3)

### Tests: 12/12 passed ✅

## Phase 4 — Admin React UI

### Files Created
- `exchange/admin/package.json` — Vite + React project config
- `exchange/admin/vite.config.js` — Dev server on :3001, proxy /api and /ws to :8000
- `exchange/admin/index.html` — HTML entry point
- `exchange/admin/src/main.jsx` — React root mount
- `exchange/admin/src/App.jsx` — Main layout with dual WebSocket connections (admin + market data)
- `exchange/admin/src/components/MarketControl.jsx` — Start/Stop market buttons with status badge
- `exchange/admin/src/components/StockConfig.jsx` — Inline-editable table for floor/ceiling/step per symbol
- `exchange/admin/src/components/OrderBook.jsx` — Side-by-side bid/ask table per symbol with spread
- `exchange/admin/src/components/TradeHistory.jsx` — Scrolling trade table (last 100, newest first)
- `exchange/admin/src/components/CommLogs.jsx` — FIX communication log viewer (last 200)
- `exchange/admin/src/components/ClientCount.jsx` — Connected clients badge

### Build: ✅ Passes

## Phase 5 — Client React UI

### Files Created
- `client/package.json` — Vite + React project config
- `client/vite.config.js` — Dev server on :3000, proxy /api and /ws to :8000
- `client/index.html` — HTML entry point
- `client/src/main.jsx` — React root mount
- `client/src/App.jsx` — Trading terminal with symbol tabs, MiniBook summaries, market data WS
- `client/src/components/OrderEntry.jsx` — Order form (side, type, price, qty) with validation hints
- `client/src/components/OrderBook.jsx` — Depth visualization with bar charts and spread indicator
- `client/src/components/TradeFeed.jsx` — Live trade feed (last 50, newest first)

### Build: ✅ Passes

---

## Test Summary

| Suite | Tests | Status |
|-------|-------|--------|
| test_order_book.py | 10 | ✅ All passed |
| test_matching.py | 12 | ✅ All passed |
| test_api.py | 14 | ✅ All passed |
| test_fix_messages.py | 7 | ✅ All passed |
| test_fix_server.py | 5 | ✅ All passed |
| **Total** | **48** | **✅ All passed** |
