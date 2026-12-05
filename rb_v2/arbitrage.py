"""ARS cash-and-carry research calculator; never submits orders."""
from dataclasses import dataclass
from math import isfinite
from datetime import datetime

@dataclass(frozen=True)
class Costs:
    # All-in fractional rates on notional, including taxes; fixed ARS per leg.
    spot_buy: float
    future_sell: float
    settlement: float
    fixed: float
    funding_tna: float
    margin_tna: float

    def __post_init__(self):
        if not all(isfinite(v) and v >= 0 for v in vars(self).values()):
            raise ValueError("Invalid costs")

def cash_and_carry(spot, future, *, units, multiplier, days, margin, costs,
                   now, max_age=5, max_skew=2, verified_contract=False):
    """Buy deliverable underlying, short matching future.
    Caller must verify currency, settlement, deliverability, lot sizes and
    contract equivalence. Cash-settled FX futures have basis risk.
    Margin is total ARS collateral; funding and margin carry are simple ACT/365.
    """
    if not all(isfinite(v) and v > 0 for v in (units,multiplier,days,max_age,max_skew)):
        raise ValueError("Invalid trade parameters")
    if units % 1 or days % 1 or not isfinite(margin) or margin < 0:
        raise ValueError("Invalid contracts, days or margin")
    if now.utcoffset() is None:
        raise ValueError("Timezone required")
    quantity = units * multiplier
    if not all(isfinite(v) and v > 0 for v in (spot.ask,future.bid,spot.ask_qty,future.bid_qty)):
        raise ValueError("Invalid quotes")
    if spot.ask_qty < quantity or future.bid_qty < units:
        return None
    paid = spot.ask * quantity
    proceeds = future.bid * quantity
    fees = paid*costs.spot_buy + proceeds*(costs.future_sell+costs.settlement) + 3*costs.fixed
    funding = paid*costs.funding_tna*days/365
    margin_carry = margin*costs.margin_tna*days/365
    capital = paid + margin + fees
    net = proceeds-paid-fees-funding-margin_carry
    timestamps = (spot.exchange_at,future.exchange_at)
    fresh = all(t is not None and t.utcoffset() is not None and
                0 <= (now-t).total_seconds() <= max_age for t in timestamps)
    synced = fresh and abs((timestamps[0]-timestamps[1]).total_seconds()) <= max_skew
    # No guarantee of fills, margin sufficiency or convergence.
    return dict(net_ars=net, capital_ars=capital, net_return=net/capital,
                tna=net/capital*365/days, fees_ars=fees, funding_ars=funding,
                margin_carry_ars=margin_carry, profitable=net>0,
                executable=False,
                quote_checks_passed=bool(synced and spot.executable and future.executable and verified_contract))
