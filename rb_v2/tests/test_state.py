import tempfile
import unittest
from pathlib import Path
from rb_v2.state import State

class StateTests(unittest.TestCase):
    def test_persistence_and_deduplication(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"state.sqlite"
            s = State(path)
            self.assertTrue(s.add("NVDA","nvda-1",{"price":100}))
            self.assertFalse(s.add("NVDA","nvda-2",{}))
            self.assertTrue(s.confirm("NVDA","nvda-1",{"price":101}))
            self.assertFalse(s.confirm("NVDA","nvda-1",{}))
            s.close()
            s = State(path)
            self.assertEqual(len(s.pending()),1)
            self.assertEqual(s.active()[0][3],"confirmed")
            s.mark_sent("entry:nvda-1")
            self.assertEqual(s.pending(),[])
            self.assertTrue(s.archive("NVDA","nvda-1"))
            self.assertTrue(s.add("NVDA","nvda-2",{}))
            s.close()

    def test_capacity_and_daily_alert(self):
        s = State(":memory:")
        for i in range(10):
            self.assertTrue(s.add(str(i),str(i),{}))
        self.assertFalse(s.add("11","11",{}))
        self.assertTrue(s.enqueue("2026-12-02","watchlist",{}))
        self.assertFalse(s.enqueue("2026-12-02","watchlist",{}))
        self.assertEqual(len(s.pending()),1)
        s.close()

if __name__ == "__main__":
    unittest.main()
