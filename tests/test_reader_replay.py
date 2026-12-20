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
from host import Qwen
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

    def test_filter_removes_only_out_of_range_hits(self):
        op = dict(target=dict(before="2030-02-01T00:00:00Z"))
        older = dict(sources=["a"], valid_at=None, invalid_at="2030-01-31T18:30:00Z")
        kept = dict(sources=["a"], valid_at=None, invalid_at="2030-01-31T19:00:00-05:00")
        future = dict(sources=["b"], valid_at=op["target"]["before"], invalid_at=None)
        row = dict(scope=["a", "b"], hits=[future, kept, older])
        arms = contrasts.choose("validity", row, op, {"a": {}, "b": {}})
        self.assertEqual(arms["filtered"][1], [kept])
        self.assertEqual(arms["control"][1], row["hits"])
