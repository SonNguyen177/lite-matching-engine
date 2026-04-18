# Test Log

**Run all tests:** `cd exchange/engine && uv run pytest tests/ -v`

**Last run:** 48/48 passed

---

## Phase 1 — Core Matching Engine

### test_order_book.py (10 tests)

| Test | Status | Notes |
|------|--------|-------|
| test_add_bid | ✅ Pass | |
| test_add_ask | ✅ Pass | |
| test_best_bid_highest_price | ✅ Pass | Verifies SortedDict negated-key ordering |
| test_best_ask_lowest_price | ✅ Pass | |
| test_empty_book_best_prices | ✅ Pass | Returns None for empty book |
| test_cancel_order | ✅ Pass | Order removed, status set to CANCELLED |
| test_cancel_nonexistent_order | ✅ Pass | Returns None gracefully |
| test_cancel_one_of_multiple_at_same_price | ✅ Pass | Other orders at same price level preserved |
| test_snapshot_structure | ✅ Pass | Correct bids/asks/best_bid/best_ask |
| test_snapshot_aggregates_qty_at_same_price | ✅ Pass | Multiple orders at same price → summed qty |

### test_matching.py (12 tests)

| Test | Status | Notes |
|------|--------|-------|
| test_no_match_no_cross | ✅ Pass | Buy 25000 vs Sell 26000 → no trade |
| test_full_fill_limit_vs_limit | ✅ Pass | Equal qty → both FILLED |
| test_partial_fill_buy_larger | ✅ Pass | Buy 100 vs Sell 50 → buy rests with 50 remaining |
| test_partial_fill_sell_larger | ✅ Pass | |
| test_buy_crosses_multiple_ask_levels | ✅ Pass | Sweeps 2 price levels |
| test_trade_price_is_resting_price | ✅ Pass | Trade at maker price, not taker price |
| test_price_priority | ✅ Pass | Lower ask fills before higher ask |
| test_time_priority_same_price | ✅ Pass | FIFO at same price level |
| test_market_buy_full_fill | ✅ Pass | |
| test_market_sell_full_fill | ✅ Pass | |
| test_market_order_empty_book_cancelled | ✅ Pass | No liquidity → CANCELLED |
| test_market_order_partial_then_cancelled | ✅ Pass | Fills what's available, cancels rest |

---

## Phase 2 — FastAPI REST + WebSocket API

### test_api.py (14 tests)

| Test | Status | Notes |
|------|--------|-------|
| test_health | ✅ Pass | GET /health → 200 |
| test_market_start_stop | ✅ Pass | POST start → OPEN, POST stop → CLOSED |
| test_list_stocks | ✅ Pass | Returns ACB, FPT, VCK configs |
| test_update_stock | ✅ Pass | PUT /api/stocks/ACB → floor updated |
| test_update_stock_invalid | ✅ Pass | Floor >= ceiling → 400 |
| test_order_market_closed | ✅ Pass | Order rejected when market CLOSED |
| test_order_limit_success | ✅ Pass | Limit order placed, status NEW |
| test_order_crossing_produces_trade | ✅ Pass | Crossing orders → 1 trade, FILLED |
| test_order_invalid_price_step | ✅ Pass | Price 25050 (step 100) → 400 |
| test_order_invalid_qty_step | ✅ Pass | Qty 50 (step 100) → 400 |
| test_order_unsupported_symbol | ✅ Pass | Symbol XYZ → 400 |
| test_get_orders | ✅ Pass | GET /api/orders/ACB returns resting orders |
| test_get_trades | ✅ Pass | GET /api/trades/ACB returns trade history |
| test_client_count | ✅ Pass | GET /api/clients/count → 0 |

---

## Phase 3 — FIX 4.4 TCP Server

### test_fix_messages.py (7 tests)

| Test | Status | Notes |
|------|--------|-------|
| test_build_parse_logon | ✅ Pass | Roundtrip: build → encode → parse → verify fields |
| test_build_parse_logout | ✅ Pass | |
| test_build_parse_heartbeat | ✅ Pass | Includes TestReqID field |
| test_build_parse_execution_report | ✅ Pass | All fields: OrderID, ClOrdID, ExecType, Symbol, etc. |
| test_build_parse_md_snapshot | ✅ Pass | Bids + Asks entries with prices and sizes |
| test_parse_invalid_returns_none | ✅ Pass | Garbage bytes → None |
| test_roundtrip_multiple_messages | ✅ Pass | Two concatenated messages parsed correctly |

### test_fix_server.py (5 tests)

| Test | Status | Notes |
|------|--------|-------|
| test_fix_logon_logout | ✅ Pass | TCP connect → Logon(A) → Logout(5) |
| test_fix_new_order_rejected_market_closed | ✅ Pass | Order → ExecType=8 (Rejected) |
| test_fix_new_order_accepted | ✅ Pass | Limit buy → ExecType=0 (New) |
| test_fix_order_fill | ✅ Pass | Sell rests, buy crosses → ExecType=2 (Filled) |
| test_fix_market_data_request | ✅ Pass | MarketDataRequest(V) → Snapshot(W) |

---

## Phase 4 — Admin UI (Manual)

| Test | Status | Notes |
|------|--------|-------|
| Vite build passes | ✅ Pass | `npm run build` — 0 errors, 32 modules |
| Dev server starts on :3001 | ✅ Pass | Vite proxy to engine :8000 |
| Start/Stop market | ✅ Pass | MarketControl buttons toggle status, badge updates green/red |
| Edit stock config | ✅ Pass | Inline edit floor/ceiling/step, PUT saves to engine |
| Live order book updates | ✅ Pass | All 3 symbols (ACB/FPT/VCK) show bids/asks via WS |
| Trade history display | ✅ Pass | Trades appear in real-time, newest first, scrollable |
| Comm logs | ✅ Pass | FIX messages logged with direction arrows and timestamps |
| Client count | ✅ Pass | Badge updates when WS/FIX clients connect/disconnect |

## Phase 5 — Client UI (Manual)

| Test | Status | Notes |
|------|--------|-------|
| Vite build passes | ✅ Pass | `npm run build` — 0 errors, 29 modules |
| Dev server starts on :3000 | ✅ Pass | Vite proxy to engine :8000 |
| Submit limit order | ✅ Pass | BUY/SELL limit with price/qty validation, shows success/error |
| Submit market order | ✅ Pass | Market order hides price field, fills against resting orders |
| Order book displays | ✅ Pass | Depth bars, bid/ask colors, spread indicator |
| Trade feed updates | ✅ Pass | Live trades per symbol, newest first |
| Symbol tabs | ✅ Pass | ACB/FPT/VCK tabs switch all panels, MiniBook summaries below |
| Cross-UI sync | ✅ Pass | Orders from client appear in admin order book and trade history |
