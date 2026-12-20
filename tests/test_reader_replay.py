"""Exercise the paired and natural-language journals without a model or network."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import contrasts
import clock_pairs
from precision import proof_detail, repeated, time_errors
from host import Qwen
from harness import walk
from argparse import Namespace
from receipts import load_records, replay_engine
from membench.fixtures import public, suite
from membench.oracle import keys
from natural import verify


class Stub(Qwen):
    """Use the real request encoder and journal, substituting just the transport."""
    def __init__(self, out):
        self.out, self.calls, self.lock = out, [], Lock()

    def http(self, route, body):
        request = json.loads(body)
        if self.phase.startswith("date/"):
            assert set(json.loads(request["messages"][1]["content"])) == {"question", "zone"}
            reply = dict(through="")
        else:
            reply = dict(action="unknown", claims=[])
        return dict(usage=dict(completion_tokens=1, prompt_tokens=1),
                    choices=[dict(finish_reason="stop", message=dict(content=json.dumps(reply)))])


def fake_primary():
    cases, calls = [], []
    for ep in suite():
        gold = keys(ep)
        reset = public(ep["ops"][0])
        docs = {d["id"]: public(d) for d in ep["ops"] if d["op"] == "put"}
        rows = []
        for op in ep["ops"]:
            row = {}
            if op["op"] == "query":
                scope = gold[op["id"]]["allowed"]
                hits = [dict(text=docs[r]["text"], sources=[r], valid_at=docs[r]["at"], invalid_at=None)
                        for r in scope]
                row = dict(scope=scope, hits=hits, answers={})
                for path in ("full", "derived"):
                    job = dict(op=public(op), path=path, reset=reset,
                               arms={"control": ({r: docs[r] for r in scope}, hits)})
                    calls.append(dict(input_sha256=contrasts.request_hash(job, "control")))
                    row["answers"][path] = dict(call=len(calls), reply=dict(action="unknown", claims=[]))
            rows.append(row)
        cases.append((ep, rows))
    return {"stub": True}, calls, {"graphiti": cases, "full": cases}


class JournalTests(unittest.TestCase):
    def test_workerless_full_control_roundtrip(self):
        case = suite(["archive"], ["narrow-ab"])[0]
        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            folder = Path(td)
            model = Stub(folder)
            walk(Namespace(out=folder, smoke=False), "full", case, model, None)
            rows = load_records(folder, "full")
            self.assertNotIn("ready", rows[0])
            packets, used = replay_engine("full", rows, [case], model.calls)
            self.assertEqual(used, list(range(1, 17)))
            self.assertEqual(len(packets[0][1]), 22)
            with self.assertRaisesRegex(ValueError, "Worker not ready"):
                replay_engine("graphiti", rows[:1], [case], model.calls, partial=True)
            rows[0]["ready"] = True
            with self.assertRaisesRegex(ValueError, "worker activity"):
                replay_engine("full", rows, [case], model.calls)

    def test_ambiguous_journal_refused(self):
        with TemporaryDirectory() as td:
            folder = Path(td)
            (folder / "calls.jsonl").write_text("{}\n")
            (folder / "calls.jsonl.gz").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "Conflicting raw"):
                contrasts.load_records(folder, "calls")

    def test_all_pairs_language_and_replay(self):
        with patch.object(contrasts, "audit", return_value=fake_primary()):
            run, jobs = contrasts.plan(None)
        self.assertEqual(Counter(j["kind"] for j in jobs), {"prefix": 80, "validity": 128})
        self.assertEqual(sum(j["order"][0] == "control" for j in jobs), 104)
        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            folder = Path(td)
            model = Stub(folder)
            contrasts.play(model, jobs, folder)
            self.assertEqual(len(model.calls), 416)
            stats = contrasts.evaluate(run, jobs, folder)
            self.assertEqual(stats["language"]["early"]["n"], 80)
            self.assertEqual(stats["language"]["early"]["candidate_later"], 80)
            self.assertEqual(stats["language"]["prompt_tokens"], 108)
            self.assertEqual(stats["groups"]["prefix"]["overall"]["both_pass"], 16)
            self.assertEqual(stats["groups"]["validity"]["overall"]["identical"], 64)
            packed = folder / "portable"
            contrasts.portable(folder, packed, stats)
            verify(packed / "language")
            self.assertEqual(contrasts.evaluate(run, jobs, packed), stats)
            path = folder / "language" / "calls.jsonl"
            path.write_text(path.read_text().replace("date/", "altered/"))
            with self.assertRaisesRegex(ValueError, "Misaligned date"):
                contrasts.evaluate(run, jobs, folder)
            jobs[0]["original_input"] = "changed"
            with self.assertRaisesRegex(ValueError, "input drift"):
                contrasts.evaluate(run, jobs, packed)

    def test_strict_citation_vs_sufficient_support(self):
        docs = {"c": {"author": "Sky"}, "d": {"author": "Rio"}, "z": {"author": "Sky"}}
        key = dict(claims=[dict(value="trail", speaker="", proofs=[["c"], ["d"]])],
                   late=["z"], blocked=["x"])
        def check(ids, speaker=""):
            return proof_detail(dict(claims=[dict(speaker=speaker, value="trail", sources=ids)]), key, docs)
        self.assertEqual(check(["c", "d"])["extra_reports"], [])
        self.assertEqual(check(["c", "z", "x"])["missing_claim_positions"], [])
        self.assertEqual(check(["c", "z", "x"])["extra_late"], ["z"])
        self.assertEqual(check(["c", "z", "x"])["extra_forbidden"], ["x"])
        self.assertEqual(check(["d"], "Sky")["missing_claim_positions"], [0])
        self.assertEqual(check(["d"], "Sky")["extra_reports"], ["d"])
        self.assertEqual(check(["c", "d"], "Sky")["extra_reports"], ["d"])

    def test_old_answer_plus_amendment_differs_from_later_value(self):
        e = suite(["mural"], ["steady-ab"])[0]
        docs = {r["id"]: r for r in e["ops"] if r["op"] == "put"}
        truth = keys(e)
        early, late = e["ops"][5], e["ops"][7]
        reply = dict(claims=[dict(value=x) for x in ("heron", "otter", "fox")])
        self.assertEqual(time_errors(early, reply, truth[early["id"]], docs), ["later_same_incident"])
        self.assertEqual(time_errors(late, reply, truth[late["id"]], docs), ["old_and_new", "superseded"])
        reply["claims"] = [dict(value="badger")]
        self.assertEqual(time_errors(late, reply, truth[late["id"]], docs),
                         ["different_incident", "missing_value"])

    def test_prompt_repetition_reports_both_inputs_and_calls(self):
        r = dict(input="a", reply="a", gold="a", visible=True, citation=False)
        counts = repeated([r, r, dict(r, reply="b", citation=True), dict(r, input="c")])
        self.assertEqual(counts, dict(scheduled=4, distinct=2, repeated_inputs=1, repeated_calls=3,
                                      changed_reply=1, changed_verdict=0, changed_citation_verdict=1,
                                      inconsistent_keys=0))

    def test_different_clocks_and_masked_text(self):
        boundary = clock_pairs.iso("2030-02-01T00:00:00Z")
        docs = {"a": {"at": "2030-01-10T10:00:00Z"}, "b": {"at": "2030-02-01T00:00:00Z"}}
        ended = dict(unit="e", text="Ria reported Copper", sources=["a"], unmapped=0,
                     invalid_at="2030-01-15T10:00:00Z")
        other = dict(ended, unit="f", text="Ria supplied a receipt", invalid_at=None)
        late = dict(other, unit="g", sources=["a", "b"])
        hits = [ended, other, late, dict(other, unit="h", unmapped=1), dict(other, unit="i", sources=[])]
        self.assertEqual(clock_pairs.by_report(hits, docs, boundary), [ended, other])
        claim = dict(speaker="Ria", value="Copper", proofs=[["a"]])
        alert = dict(unit="e", speaker="Ria", value="Copper", affected="a", invalid_at=ended["invalid_at"])
        a, b, changed = clock_pairs.restore(hits, [other], [alert], {"claims": [claim]}, boundary)
        self.assertEqual(changed, ["e"])
        self.assertEqual(b, [ended, other])
        self.assertEqual(a, [dict(ended, text=clock_pairs.PLACEHOLDER), other])
        self.assertEqual(clock_pairs.restore(hits, [other], [alert], {"claims": []}, boundary),
                         ([other], [other], []))

    def test_filter_removes_only_out_of_range_hits(self):
        op = dict(target=dict(before="2030-02-01T00:00:00Z"))
        older = dict(sources=["a"], valid_at=None, invalid_at="2030-01-31T18:30:00Z")
        kept = dict(sources=["a"], valid_at=None, invalid_at="2030-01-31T19:00:00-05:00")
        future = dict(sources=["b"], valid_at=op["target"]["before"], invalid_at=None)
        row = dict(scope=["a", "b"], hits=[future, kept, older])
        arms = contrasts.choose("validity", row, op, {"a": {}, "b": {}})
        self.assertEqual(arms["filtered"][1], [kept])
        self.assertEqual(arms["control"][1], row["hits"])
