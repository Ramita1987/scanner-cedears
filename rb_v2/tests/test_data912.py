import unittest
from datetime import datetime, timezone
from rb_v2.data912 import parse_snapshot

class Data912Tests(unittest.TestCase):
    def test_snapshot_never_executable(self):
        row = dict(symbol="AL30", px_bid=100, px_ask=101, q_bid=50, q_ask=20)
        now = datetime.now(timezone.utc)
        q = parse_snapshot([row], "arg_bonds", now)["AL30"]
        self.assertEqual(q.ask_qty, 20)
        self.assertIsNone(q.exchange_at)
        self.assertFalse(q.executable)
        self.assertEqual(q.received_at, now)

    def test_invalid_and_duplicate(self):
        row = dict(symbol="AL30", px_bid=100, px_ask=101, q_bid=50, q_ask=20)
        now = datetime.now(timezone.utc)
        self.assertEqual(parse_snapshot([row,row], "arg_bonds", now), {})
        for bad in (dict(row,px_bid=102),dict(row,q_ask=0),dict(row,px_ask="nan"),{}):
            self.assertEqual(parse_snapshot([bad], "arg_bonds", now), {})
        with self.assertRaises(ValueError):
            parse_snapshot({}, "arg_bonds", now)
