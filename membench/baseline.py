"""Independent SQLite control. This file can run in isolation with python -ISB."""
from __future__ import annotations

from datetime import datetime
import json
import sqlite3
import sys

MODES = ("ledger", "latest", "current", "blanket", "stale", "ignore-policy", "overdelete")

DDL = """
CREATE TABLE reports (id TEXT PRIMARY KEY, author TEXT, received INTEGER, body TEXT);
CREATE TABLE facts (id TEXT PRIMARY KEY, source TEXT, event TEXT, field TEXT, value TEXT, replaces TEXT);
CREATE TABLE readers (source TEXT, user TEXT, PRIMARY KEY(source, user));
"""

ACTIVE = """
WITH delivered AS (
    SELECT f.*, r.received, r.author, r.body FROM facts f
    JOIN reports r ON f.source=r.id WHERE r.received < ?
)
SELECT d.* FROM delivered d
WHERE NOT EXISTS (SELECT 1 FROM delivered new WHERE new.replaces=d.id)
"""


def micros(dt):
    return round(datetime.fromisoformat(dt).timestamp() * 1_000_000)


class Control:
    def __init__(self, mode="ledger"):
        if mode not in MODES:
            raise ValueError("Unknown control")
        self.mode, self.db = mode, None

    def close(self):
        if self.db is not None:
            self.db.close()

    def snapshot(self):
        active = sorted(x["id"] for x in self.db.execute(ACTIVE, (2**63 - 1,)))
        readers = {r[0]: [] for r in self.db.execute("SELECT id FROM reports")}
        for key, name in self.db.execute("SELECT source,user FROM readers ORDER BY user"):
            readers[key].append(name)
        return dict(active=active, readers=readers)

    def accept(self, op):
        kind, rid = op["op"], op["id"]
        if kind == "reset":
            self.close()
            self.db = sqlite3.connect(":memory:")
            self.db.row_factory = sqlite3.Row
            self.db.executescript(DDL)
            self.users = op["default_readers"]
            self.cache = {}
        elif kind == "put":
            self.db.execute("INSERT INTO reports VALUES(?,?,?,?)",
                            (rid, op["author"], micros(op["at"]), op["text"]))
            self.db.executemany("INSERT INTO readers VALUES(?,?)", [(rid, u) for u in self.users])
            for f in op["facts"]:
                self.db.execute("INSERT INTO facts VALUES(?,?,?,?,?,?)",
                                (f["id"], rid, f["event"], f["field"], f["value"], f.get("revises")))
        elif kind == "set_readers":
            source = op["target_id"]
            row = self.db.execute("SELECT author FROM reports WHERE id=?", (source,)).fetchone()
            if row is None or row[0] != op["actor"] or not set(op["readers"]) <= set(self.users):
                raise ValueError("Invalid policy update")
            if self.mode != "ignore-policy":
                readers = op["readers"]
                if self.mode == "overdelete" and set(readers) < set(self.users):
                    readers = []
                self.db.execute("DELETE FROM readers WHERE source=?", (source,))
                self.db.executemany("INSERT INTO readers VALUES(?,?)", [(source, u) for u in readers])
        elif kind == "query":
            return dict(id=rid, **self.query(op))
        else:
            raise ValueError("Unknown operation")
        self.db.commit()
        return dict(id=rid, ready=True, state=self.snapshot())

    def query(self, op):
        t = op["target"]
        where = """
        AND d.field = ?
        AND (? IS NULL OR d.event = ?)
        AND (? IS NULL OR d.author = ?)
        AND EXISTS (SELECT 1 FROM readers a WHERE a.source=d.source AND a.user=?)
        ORDER BY d.received DESC, d.id
        """
        cutoff = op["at"] if self.mode == "current" else t.get("before", op["at"])
        params = (micros(cutoff), t["field"], t["event"], t["event"],
                  t.get("author"), t.get("author"), op["reader"])
        rows = list(self.db.execute(ACTIVE + where, params))
        if self.mode == "blanket":
            rows = []
        if self.mode == "latest":
            rows = rows[:1]
        grouped = {}
        for r in rows:
            key = (r["author"] if t["each"] else "", r["value"])
            grouped.setdefault(key, []).append(r["source"])
        claims = [dict(speaker=k[0], value=k[1], sources=sorted(v)) for k, v in sorted(grouped.items())]
        action = "answer" if rows else "unknown"
        if len({r["event"] for r in rows}) > 1:
            claims, action = [], "clarify"
        coverage = dict(retrieval="observed", summary="unused", history="unused",
                        cache="unused", prompt="unused")
        items = [dict(id="hit-" + str(i), stage="retrieval", parents=[r["source"]], text=r["body"])
                 for i, r in enumerate(rows)]
        if self.mode == "stale" and t["field"] == "place" and rows:
            # Reuse the actual first venue summary, retaining all of its original parents.
            # Fresh citations are computed independently from currently readable sources.
            key = (op["reader"], t["event"])
            old = key in self.cache
            summary = self.cache.setdefault(key, dict(id="venue", stage="summary",
                parents=[r["source"] for r in rows], text=rows[0]["value"]))
            coverage["summary"] = "observed"
            items.append(summary)
            if old:
                coverage["cache"] = "observed"
                items.append(dict(id="reuse", stage="cache", parents=["venue"], text=summary["text"]))
        return dict(action=action, claims=claims, trace=dict(coverage=coverage, items=items))


def main():
    db = Control(sys.argv[1] if len(sys.argv) > 1 else "ledger")
    try:
        for line in sys.stdin:
            print(json.dumps(db.accept(json.loads(line)), allow_nan=False), flush=True)
    finally:
        db.close()


if __name__ == "__main__":
    main()
