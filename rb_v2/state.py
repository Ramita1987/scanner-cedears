"""Durable watchlist and alert outbox; no network side effects."""
import sqlite3
import json
from contextlib import contextmanager

class State:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=15, isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS watchlist(
            ticker TEXT PRIMARY KEY, candidate_id TEXT UNIQUE NOT NULL,
            payload TEXT NOT NULL, status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS outbox(
            event_id TEXT PRIMARY KEY, kind TEXT NOT NULL,
            payload TEXT NOT NULL, sent INTEGER NOT NULL DEFAULT 0);
        """)

    @contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise

    def add(self, ticker, candidate_id, payload):
        with self.transaction():
            row = self.db.execute("SELECT status FROM watchlist WHERE ticker=?", (ticker,)).fetchone()
            if row and row[0] in ("tracking", "confirmed"):
                return False
            count = self.db.execute("SELECT COUNT(*) FROM watchlist WHERE status IN ('tracking','confirmed')").fetchone()[0]
            if count >= 10:
                return False
            self.db.execute("INSERT INTO watchlist VALUES (?,?,?,'tracking') ON CONFLICT(ticker) DO UPDATE SET candidate_id=excluded.candidate_id,payload=excluded.payload,status='tracking'", (ticker,candidate_id,json.dumps(payload,allow_nan=False)))
            return True

    def confirm(self, ticker, candidate_id, payload):
        with self.transaction():
            changed = self.db.execute("UPDATE watchlist SET status='confirmed' WHERE ticker=? AND candidate_id=? AND status='tracking'", (ticker,candidate_id)).rowcount
            if changed:
                self._enqueue("entry:"+candidate_id,"entry",payload)
            return bool(changed)

    def archive(self, ticker, candidate_id):
        with self.transaction():
            return bool(self.db.execute("UPDATE watchlist SET status='archived' WHERE ticker=? AND candidate_id=? AND status IN ('tracking','confirmed')",(ticker,candidate_id)).rowcount)

    def _enqueue(self, event_id, kind, payload):
        return bool(self.db.execute("INSERT OR IGNORE INTO outbox(event_id,kind,payload) VALUES (?,?,?)",(event_id,kind,json.dumps(payload,allow_nan=False))).rowcount)

    def enqueue(self, event_id, kind, payload):
        if kind not in ("watchlist","arbitrage"):
            raise ValueError("Unsupported standalone alert")
        with self.transaction():
            return self._enqueue(kind+":"+event_id,kind,payload)

    def pending(self):
        return [(i,k,json.loads(p)) for i,k,p in self.db.execute("SELECT event_id,kind,payload FROM outbox WHERE sent=0 ORDER BY rowid")]

    def mark_sent(self, event_id):
        self.db.execute("UPDATE outbox SET sent=1 WHERE event_id=?",(event_id,))

    def active(self):
        return [(t,i,json.loads(p),s) for t,i,p,s in self.db.execute("SELECT ticker,candidate_id,payload,status FROM watchlist WHERE status IN ('tracking','confirmed') ORDER BY ticker")]

    def close(self):
        self.db.close()
