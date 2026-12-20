"""Store-only secondary runs keep the worker calls and exclude reader answers."""
from copy import deepcopy
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import writer_check as wc
from test_reader_replay import Stub
from membench.fixtures import canonical


def make_records(root, episodes):
    model = Stub(root)
    def exchange(op):
        assert "facts" not in op and "target" not in op
        row = {"id": op["id"]}
        if op["op"] == "reset":
            exchange.sources = []
            exchange.hits = []
            return dict(row, ready=True)
        if op["op"] == "put":
            model.complete({"messages": [], "max_tokens": 32})
            exchange.sources.append(op["id"])
            if exchange.hits:
                exchange.hits[0]["invalid_at"] = op["at"]
            exchange.hits.append(dict(kind="test", unit="e" + str(len(exchange.hits)), sources=[op["id"]],
                                      text=op["author"] + " says " + op["text"],
                                      valid_at=op["at"], invalid_at=None, expired_at=None, unmapped=0))
            return dict(row, snapshot=exchange.hits)
        return dict(row, scope=exchange.sources, hits=exchange.hits)
    for ep in episodes:
        wc.collect(ep, exchange, model, root)
    (root / "finished").write_text(str(len(model.calls)) + "\n")
    return model.calls


class WriterCheckTests(unittest.TestCase):
    def test_planned_subset_and_replay(self):
        full, checks = wc.schedule("alternate"), wc.schedule("repeat")
        self.assertEqual(len(full), 240)
        self.assertEqual(len(checks), 24)
        self.assertEqual(checks, [e for i, e in enumerate(full)
                                  if i % 20 < 5 and e["variant"] in wc.MAIN])
        for mode, episodes in (("repeat", checks), ("alternate", full)):
            with TemporaryDirectory() as td:
                root = Path(td)
                (root / "run.json").write_text(canonical(dict(wc.design(mode), runtime_sha256="test")))
                calls = make_records(root, episodes)
                record, packets, recovered = wc.analyze(root)
                self.assertEqual((calls, len(packets)), (recovered, len(episodes)))
                self.assertEqual(record["summary"]["stories"], len(episodes) // (2 if mode == "repeat" else 5))
                n = record["summary"]["stories"]
                self.assertEqual(record["summary"]["branches"]["disagree"]["late"]["direct"],
                                 dict(before=n, lost=n))
                self.assertEqual(record["summary"]["branches"]["correction"]["late"]["direct"],
                                 dict(before=n, lost=0))
                joint = record["summary"]["joint"]
                self.assertEqual(len(joint["valid_only"]["second_only"]), n)
                self.assertEqual(len(joint["guarded"]["both"]), n)
                wc.journal.bundle(root, root/"packed", record, replay=wc.analyze)
                packed = wc.analyze(root/"packed")[0]
                wc.journal.verify(root/"packed", packed)
                self.assertEqual(packed, record)
                same = wc.compare(record["rows"], packed["rows"])
                for v in same.values():
                    self.assertEqual(v["different_first"], [])
                    self.assertEqual(v["different_second"], [])
                    self.assertEqual(v["early"]["changed_order_only"], 0)
                    self.assertEqual(v["late"]["changed_candidates"], 0)

    def test_orders_and_snapshots(self):
        a = dict(text="A", kind="test", sources=["r"], unmapped=0, valid_at=None, invalid_at=None)
        b = dict(a, text="B")
        self.assertEqual(wc.normalized([a,b]), wc.normalized([b,dict(a,unit="x",expired_at="ignored")]))
        self.assertNotEqual(wc.normalized([a,b], True), wc.normalized([b,a], True))
        self.assertNotEqual(wc.normalized([a,b]), wc.normalized([a,dict(b,sources=[])]))
        changes = wc.cross({"a": True, "b": False}, {"a": False, "b": True})
        self.assertEqual(changes, dict(first_only=["a"], second_only=["b"], both=[], neither=[]))

    def test_rejects_false_receipts(self):
        ep = wc.schedule("repeat")[:1]
        with TemporaryDirectory() as td:
            root = Path(td)
            calls = make_records(root, ep)
            rows = wc.load_records(root, "graphiti")
            wc.replay(ep, rows, calls)
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                wc.replay(ep, rows[:-1], calls)
            with self.assertRaisesRegex(ValueError, "Incorrect write"):
                wc.replay(ep, rows, [dict(calls[0],phase="noise"), calls[1]])
            for change, reason in ((dict(answers={}), "Unexpected"), (dict(scope=[]), "scope"),
                                    (dict(calls=[0,2]), "overlap")):
                with self.assertRaisesRegex(ValueError, reason):
                    wc.replay(ep, [*rows[:-1],dict(rows[-1], **change)], calls)
            corrupt = deepcopy(rows)
            corrupt[-1]["hits"][0]["sources"] = ["unknown"]
            with self.assertRaisesRegex(ValueError, "Unscoped"):
                wc.replay(ep, corrupt, calls)
