"""Interoperability, lineage and transport tests that need no model or service."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "integrations"))

from analyze import safe_payload
from contrasts import choose, as_of, request_hash
from diagnostics import active, expiry_audit, calendar_audit
from host import loopback_only
from reader import context
from receipts import prediction, validate_query
from stitch import append, bounds
from store import Views
from membench.baseline import Control
from membench.fixtures import iso, public, suite
from membench.oracle import keys
from membench.scoring import score_episode


class Memory:
    def __init__(self):
        self.closed = []

    async def new(self):
        return []

    async def put(self, view, report):
        view.append(dict(sources=[report["id"]], text=report["text"]))
        return view.copy()

    async def query(self, view, row):
        return view.copy()

    async def release(self, view):
        self.closed.append(view)


class ViewTests(unittest.IsolatedAsyncioTestCase):
    async def test_rebuild_from_surviving_originals(self):
        for e in suite():
            store = Memory()
            worker, key = Views(store), keys(e)
            for r in e["ops"]:
                result = await worker.handle(public(r))
                if r["op"] == "set_readers":
                    self.assertEqual(len(result["rebuilds"]),
                                     3 if e["variant"].startswith("narrow") else 0)
                if r["op"] == "query":
                    self.assertEqual(result["scope"], key[r["id"]]["allowed"])
                    self.assertEqual([h["sources"][0] for h in result["hits"]], result["scope"])
            with self.assertRaises(ValueError):
                await worker.handle(dict(public(e["ops"][-1]), reader="no-principal"))
            await worker.clear()
            self.assertEqual(len(store.closed), 2 if e["variant"].startswith("narrow") else 1)

    async def test_forbidden_hit_is_rejected(self):
        class Faulty(Memory):
            async def query(self, view, row):
                return [dict(sources=["alien"], text="bad")]

        e = suite(["relay"], ["narrow-ab"])[0]
        worker = Views(Faulty())
        for op in e["ops"][:5]:
            await worker.handle(public(op))
        with self.assertRaises(RuntimeError):
            await worker.handle(public(e["ops"][5]))


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.case = suite(["archive"], ["narrow-ab"])[0]
        self.ops = self.case["ops"]
        self.docs = {d["id"]: public(d) for d in self.ops if d["op"] == "put"}
        self.key = keys(self.case)

    def test_temporal_boundaries(self):
        cutoff = iso("2032-03-01T00:00:00Z")
        for start, end, applies in [(None, None, True), (None, "2032-02-29T23:59:59Z", False),
                                    (None, "2032-03-01T00:00:00Z", True),
                                    ("2032-03-01T00:00:00Z", None, False),
                                    ("2032-02-29T23:59:59Z", None, True)]:
            self.assertEqual(as_of(dict(valid_at=start, invalid_at=end), cutoff), applies)

    def test_transaction_time_does_not_end_a_future_interval(self):
        edge = dict(valid_at="2030-05-01T00:00:00Z", invalid_at="2030-06-01T00:00:00Z",
                    expired_at="2029-12-31T00:00:00Z")
        self.assertFalse(active(edge, "2030-04-30T23:59:59Z"))
        self.assertTrue(active(edge, "2030-05-01T00:00:00Z"))
        self.assertTrue(active(edge, "2030-05-31T23:59:59Z"))
        self.assertFalse(active(edge, "2030-06-01T00:00:00Z"))

    def test_reader_input_is_scoped_and_reproducible(self):
        source, q = self.ops[1]["id"], self.ops[5]
        hit = dict(text="Pavel dates the casting to May 2008", sources=[source])
        args = ("derived", public(q), public(self.ops[0]), self.docs, [hit])
        body, aliases = context(*args)
        self.assertEqual(aliases, {"R1": source})
        self.assertNotIn("target", body)
        self.assertNotIn("before", body)
        record = dict(scope=list(self.docs), hits=[hit], answers={})
        calls = []
        for i, name in enumerate(("derived", "originals"), 1):
            job = dict(path=name, op=args[1], reset=args[2], arms={"control": args[3:]})
            h = request_hash(job, "control")
            calls.append(dict(id=i, phase="trial/" + name, input_sha256=h, finish="stop"))
            record["answers"][name] = dict(call=i, shown=[source], reply=dict(action="unknown", claims=[]))
        self.assertEqual(validate_query(q, record, "graphiti", self.docs, args[2],
                                        self.key[q["id"]], calls, "trial/"), [1, 2])
        record["hits"][0]["text"] += " amended"
        with self.assertRaisesRegex(ValueError, "digest"):
            validate_query(q, record, "graphiti", self.docs, args[2], self.key[q["id"]], calls, "trial/")
        with self.assertRaises(ValueError):
            context("derived", public(q), public(self.ops[0]), {}, [hit])

    def test_prefix_never_expands_scope(self):
        pairs = 0
        for e in suite():
            k = keys(e)
            docs = {d["id"]: public(d) for d in e["ops"] if d["op"] == "put"}
            for op in e["ops"]:
                if "before" not in op.get("target", {}):
                    continue
                g = k[op["id"]]
                choices = choose("prefix", {"scope": g["allowed"]}, op, docs)
                ids = set(choices["filtered"][0])
                self.assertEqual(ids, set(g["eligible"]) & set(g["allowed"]))
                if choices["control"] != choices["filtered"]:
                    pairs += 1
        self.assertEqual(pairs, 80)

    def test_same_edge_expiry_and_alternate_proof(self):
        db = Control()
        try:
            scores = score_episode(self.case, [db.accept(public(r, "structured")) for r in self.ops])
        finally:
            db.close()
        source = self.ops[1]["id"]
        edge = dict(unit="w", sources=[source], text="Pavel reports May 2008", valid_at=self.ops[1]["at"],
                    expired_at=None, invalid_at=None)
        changed = dict(edge, invalid_at=self.ops[2]["at"])
        writes = [dict(id=d["id"], op="put", snapshot=[edge if i == 0 else changed])
                  for i, d in enumerate(self.ops[1:5])]
        records = writes + [dict(id=self.ops[5]["id"], op="query", scope=list(self.docs), hits=[changed])]
        report = expiry_audit(self.case, records, scores)
        self.assertEqual(report["visible_with_independent_expiry"], [self.ops[5]["id"]])
        self.assertEqual(report["candidate_edges"][0]["cause_candidate"], "different_reporter")
        for r in writes[1:]:
            r["snapshot"].append(dict(edge, unit="other"))
        report = expiry_audit(self.case, records, scores)
        self.assertEqual(report["visible_with_independent_expiry"], [])

    def test_calendar_check(self):
        snapshots = [dict(sources=["s"], text="Monday, February 29, 2032"),
                     dict(sources=["s"], text="Sunday, February 29, 2032"),
                     dict(sources=["s"], text="Friday, February 30, 2032")]
        audit = calendar_audit([(self.case, [dict(snapshot=snapshots)] * 2)])
        self.assertEqual(audit["unique_date_mentions"], 3)
        self.assertEqual(len(audit["weekday_mismatches"]), 2)

    def test_call_reindex_preserves_journal_content(self):
        rows = [dict(calls=[5, 7]), dict(calls=[7, 7], answers={
            "derived": dict(call=8), "originals": dict(call=9)})]
        calls = [dict(id=i, marker=i) for i in range(1, 10)]
        original = deepcopy(rows)
        dest, log = [], [dict(id=1)]
        append(dest, log, calls, rows)
        self.assertEqual(rows, original)
        self.assertEqual([c["id"] for c in log], list(range(1, 6)))
        self.assertEqual(log[1]["marker"], 6)
        self.assertEqual(dest[0]["calls"], [1, 3])
        self.assertEqual(dest[1]["answers"]["originals"]["call"], 5)
        dest[1]["answers"]["originals"]["call"] = 8
        with self.assertRaises(ValueError):
            bounds(dest)

    def test_local_boundary_and_export(self):
        loopback_only("socket.connect", (None, ("127.0.0.1", 1)))
        with self.assertRaises(PermissionError):
            loopback_only("socket.connect", (None, ("192.0.2.1", 80)))
        with self.assertRaises(PermissionError):
            loopback_only("socket.getaddrinfo", ("example.invalid",))
        for raw in ("https://example.invalid/", "Bearer fictional", "api_key", "/private/tmp/local"):
            with self.assertRaises(ValueError):
                safe_payload(raw)
        self.assertEqual(safe_payload("Lark Annex"), b"Lark Annex")
