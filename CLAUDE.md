# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A simplified stock exchange with a Python matching engine (FIX 4.4 + REST/WebSocket), a React admin panel, and a React client trading terminal. Supports 3 Vietnamese stocks: ACB, FPT, VCK with floor/ceiling prices, price steps, and quantity steps.

## Commands

### Engine (Python backend)

All commands run from `exchange/engine/`:

```bash
# Install dependencies
uv sync --extra dev

# Run the server (FastAPI on :8000, FIX TCP on :9876)
uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

# Run all tests
uv run pytest tests/ -v

# Run a single test file
uv run pytest tests/test_matching.py -v

# Run a single test
uv run pytest tests/test_matching.py::test_full_fill_limit_vs_limit -v
```

### Frontend (Admin & Client)

Requires Node.js 18+. Admin runs on :3001, Client on :3000. Both proxy `/api` and `/ws` to the engine at :8000.

```bash
# Admin UI (from exchange/admin/)
npm install && npm run dev

# Client UI (from client/)
npm install && npm run dev
```

### Launch / Stop All Services

```bash
# Start all 3 services in separate Terminal windows
./run.sh

# Stop all services (kills processes on :8000, :9876, :3001, :3000)
./stop.sh
```

## Architecture

The system is single-process, event-driven. FastAPI and the FIX TCP server share one asyncio event loop via the lifespan handler in `src/main.py`.

### Data flow

```
Client (REST/WS)  ──►  FastAPI (:8000)  ──►  match_order()  ──►  OrderBook (per symbol)
FIX Client (TCP)  ──►  FIX Server (:9876) ──►  match_order()  ──►  OrderBook (per symbol)
                                                    │
                                                    ▼
                                         Trades + WS broadcasts
```

### Core engine (`src/engine/`)

- **`order.py`** — `Order` dataclass with `OrderSide`, `OrderType`, `OrderStatus` enums. Orders track `filled_qty` and transition NEW → PARTIALLY_FILLED → FILLED/CANCELLED.
- **`order_book.py`** — `OrderBook` class using `SortedDict`. Bids use negated price keys (highest first), asks use positive keys (lowest first). Each price level is a `deque[Order]` for FIFO time priority.
- **`matching.py`** — `match_order(order, book)` is the single entry point. Returns `list[Trade]`. Unfilled limit remainders rest in the book; unfilled market orders are cancelled.
- **`trade.py`** — `Trade` dataclass generated on each fill.

### Shared state (`src/state.py`)

`app_state` is a module-level singleton (`AppState`) holding market status, stock configs, order books, trade history, WS client sets, FIX client count, and comm logs. Both REST and FIX handlers read/write this same object.

### FIX layer (`src/fix/`)

- **`messages.py`** — `simplefix`-based builders/parsers for FIX 4.4 messages (Logon, ExecutionReport, MarketDataSnapshot, etc.)
- **`session.py`** — Per-connection session tracking (sequence numbers, heartbeat)
- **`server.py`** — `asyncio.start_server()` on port 9876. `FIXClientHandler` processes one TCP connection.

### API layer (`src/api/`)

- **`rest.py`** — `/api/market/*`, `/api/stocks/*`, `/api/orders`, `/api/trades/*`, `/api/clients/count`, `/api/logs`
- **`ws.py`** — `/ws/market-data` (snapshot on connect, then incremental updates), `/ws/admin` (full init state + live logs/status)

### Stock config (`src/stocks/config.py`)

`DEFAULT_STOCKS` defines ACB/FPT/VCK with floor, ceiling, price_step, qty_step. `StockConfig.validate_price()` checks range and step alignment. Configs are mutable at runtime via the admin API.

## Key Design Decisions

- **Price-time priority matching**: trades execute at the resting (maker) order's price, not the incoming (taker) order's price.
- **Market orders** that can't fully fill are cancelled (not left resting).
- **Continuous trading only** — no ATO/ATC auction sessions.
- **FIX uses `simplefix`** (pure Python) with manual asyncio socket handling, not `quickfix`.
- Tests reset `app_state` via a fixture that replaces all mutable fields with fresh `AppState()` values.

## MCP Servers

### Playwright (browser testing)

Configured in `.mcp.json`. Uses `@playwright/mcp` to automate browser interactions for testing the Admin (:3001) and Client (:3000) UIs.

**Requires all services running first** — use `./run.sh` to launch Engine, Admin, and Client.

Typical test flow:
1. Navigate to `http://localhost:3001` (Admin) — start market, verify order books
2. Navigate to `http://localhost:3000` (Client) — place orders, check trade feed
3. Verify cross-UI sync: orders placed in Client appear in Admin trade history

## Tracking Files

- `progress.md` — Implementation progress per phase
- `test.md` — Test cases and results
