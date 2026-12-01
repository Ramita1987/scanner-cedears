# R&B Trading System 2.0

Development only. Do not merge or deploy until validated. No order execution.

## Acceptance criteria
- Liquid Argentine CEDEAR universe verified locally; technical analysis in USD, actual local quotes and theoretical ARS levels with verified ratio and CCL.
- Three full scans per session, persistent maximum 10 candidates, 30-minute monitoring, 3–15 trading sessions, net reward/risk >= 2.
- EMA20, SMA20/50/100/200, Wilder RSI and ATR, relative volume, relative strength vs SPY and sector. MACD excluded. Validate setups out of sample with costs and no lookahead.
- SQLite or durable database, atomic state transitions and deduplicated alert outbox. Telegram only morning watchlist, confirmed entry, possible arbitrage.
- Data912 free initial provider; validate coverage, timestamps, bid/ask, quantities and rate limits. Never label stale or unsynchronized quotes executable. Primary adapter optional only with authorized access.
- Arbitrage scan every 60 seconds during sessions; ARS cash flows, ECO and Veta Flat Pro configurable costs, margin, funding, minimum lots, net return and annualized rates. No assumed free execution.
- Secrets exclusively via environment variables; rotate exposed legacy keys. No live credentials in this branch.
- Deployment separate from main; durable storage and scheduler required. Paper trading and tests before activation.

Status: specification only; implementation and live validation pending.
