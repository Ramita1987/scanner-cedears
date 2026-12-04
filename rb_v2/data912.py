"""Educational Data912 snapshots. Receipt time is NOT exchange time."""
from dataclasses import dataclass
from datetime import datetime, timezone
from math import isfinite
from urllib.request import urlopen, Request
import json

MARKETS = frozenset(("arg_cedears", "arg_stocks", "arg_notes", "arg_bonds", "arg_corp", "arg_options"))

@dataclass(frozen=True)
class Quote:
    symbol: str
    market: str
    bid: float
    ask: float
    bid_qty: float
    ask_qty: float
    received_at: datetime
    exchange_at: datetime | None = None
    executable: bool = False

def parse_snapshot(rows, market, received_at):
    if market not in MARKETS or not isinstance(rows, list):
        raise ValueError("Unsupported snapshot")
    if received_at.utcoffset() is None:
        raise ValueError("Timezone required")
    result = {}
    duplicates = set()
    for row in rows:
        try:
            symbol = row["symbol"]
            if not isinstance(symbol, str) or not symbol.strip():
                continue
            symbol = symbol.strip()
            if symbol in result:
                duplicates.add(symbol)
            values = tuple(float(row[k]) for k in ("px_bid","px_ask","q_bid","q_ask"))
            if not all(isfinite(x) and x > 0 for x in values) or values[0] > values[1]:
                continue
            result[symbol] = Quote(symbol, market, *values, received_at)
        except (KeyError, TypeError, ValueError, OverflowError):
            continue
    for symbol in duplicates:
        result.pop(symbol, None)
    return result

def fetch_snapshot(market, timeout=10):
    if market not in MARKETS:
        raise ValueError("Unsupported market")
    request = Request("https://data912.com/live/" + market, headers={"Accept":"application/json"})
    # HTTP errors (including 429) propagate; caller must back off, never reuse stale data.
    with urlopen(request, timeout=timeout) as response:
        raw = response.read(8_000_001)
        if len(raw) > 8_000_000:
            raise ValueError("Oversized snapshot")
        rows = json.loads(raw)
    return parse_snapshot(rows, market, datetime.now(timezone.utc))
