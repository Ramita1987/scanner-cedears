"""Long-only USD swing setup; pure calculations, no execution."""
from dataclasses import dataclass, asdict
from math import isfinite

@dataclass(frozen=True)
class Setup:
    entry: float
    stop: float
    target: float
    net_rr: float
    score: int

    def levels(self, ccl, ratio):
        if not all(isfinite(x) and x > 0 for x in (ccl, ratio)):
            raise ValueError("Invalid conversion")
        return {k: getattr(self, k)*ccl/ratio for k in ("entry","stop","target")}

def evaluate(row, rs_spy, rs_sector, buy_cost, sell_cost):
    """Evaluate a completed daily bar; entry is indicative, not a fill.
    Costs are fractional all-in proportional rates per leg.
    """
    if not all(isfinite(x) and 0 <= x < 1 for x in (buy_cost,sell_cost)):
        raise ValueError("Invalid costs")
    keys = ("close","open","low","ema20","sma50","sma200","rsi","atr",
            "relative_volume","resistance20")
    v = {k: float(row[k]) for k in keys}
    if not all(isfinite(x) for x in (*v.values(),rs_spy,rs_sector)):
        return None
    c,e,a = v["close"],v["ema20"],v["atr"]
    if min(c,e,a,v["low"]) <= 0:
        return None
    if not (c > e > v["sma50"] > v["sma200"] and
            45 <= v["rsi"] <= 65 and rs_spy > 0 and rs_sector > 0 and
            v["relative_volume"] >= 1.2 and c > v["open"] and
            e-a <= v["low"] <= e+0.25*a and c <= e+a):
        return None
    stop = min(v["low"],e)-0.5*a
    target = v["resistance20"]
    if not 0 < stop < c < target:
        return None
    paid = c*(1+buy_cost)
    risk = paid-stop*(1-sell_cost)
    reward = target*(1-sell_cost)-paid
    rr = reward/risk
    if rr < 2:
        return None
    score = 70 + min(10,int((v["relative_volume"]-1.2)*10)) + min(20,int((rr-2)*10))
    return Setup(c,stop,target,rr,score)
