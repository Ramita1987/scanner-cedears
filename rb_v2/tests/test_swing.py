import unittest
from rb_v2.swing import evaluate

class SwingTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(close=101,open=100,low=99.8,ema20=100,sma50=95,
                        sma200=90,rsi=55,atr=2,relative_volume=1.5,resistance20=110)

    def test_valid(self):
        s = evaluate(self.row,.05,.03,.004,.004)
        self.assertIsNotNone(s)
        self.assertGreaterEqual(s.net_rr,2)
        self.assertAlmostEqual(s.levels(1500,10)["entry"],15150)

    def test_costs_and_filters(self):
        self.assertIsNone(evaluate(self.row,.05,.03,.03,.03))
        self.assertIsNone(evaluate(self.row,-.05,.03,0,0))
        self.assertIsNone(evaluate(dict(self.row,rsi=float("nan")),.05,.03,0,0))
        self.assertIsNone(evaluate(dict(self.row,resistance20=102),.05,.03,0,0))
        with self.assertRaises(ValueError):
            evaluate(self.row,.05,.03,-.01,0)
