import unittest
from datetime import datetime, timezone, timedelta
from rb_v2.data912 import Quote
from rb_v2.arbitrage import Costs, cash_and_carry

class CarryTests(unittest.TestCase):
    def test_costs_and_unknown_exchange_time(self):
        now = datetime.now(timezone.utc)
        spot = Quote("USD","spot",99,100,1000,1000,now)
        future = Quote("USD-F","future",110,111,10,10,now)
        result = cash_and_carry(spot,future,units=1,multiplier=100,days=30,
            margin=2000,costs=Costs(.01,.01,0,10,.365,.365),now=now)
        self.assertAlmostEqual(result["fees_ars"],240)
        self.assertAlmostEqual(result["net_ars"],400)
        self.assertAlmostEqual(result["capital_ars"],12240)
        self.assertFalse(result["executable"])
        self.assertFalse(result["quote_checks_passed"])

    def test_liquidity(self):
        now = datetime.now(timezone.utc)
        spot = Quote("USD","spot",99,100,99,99,now)
        future = Quote("USD-F","future",110,111,10,10,now)
        self.assertIsNone(cash_and_carry(spot,future,units=1,multiplier=100,
            days=30,margin=0,costs=Costs(0,0,0,0,0,0),now=now))

    def test_stale_and_fresh(self):
        now = datetime.now(timezone.utc)
        spot = Quote("USD","spot",99,100,100,100,now,now,True)
        for age, expected in [(1,True),(10,False)]:
            future = Quote("USD-F","future",110,111,1,1,now,
                           now-timedelta(seconds=age),True)
            r = cash_and_carry(spot,future,units=1,multiplier=100,days=30,
                margin=0,costs=Costs(0,0,0,0,0,0),now=now,verified_contract=True)
            self.assertEqual(r["quote_checks_passed"],expected)
            self.assertFalse(r["executable"])
