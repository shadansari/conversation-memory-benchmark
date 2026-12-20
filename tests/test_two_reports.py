"""Exercise new stories, legitimate changes, synthetic closures and journal integrity."""
from argparse import Namespace
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
from analyze import bundle, verify
import policies
from harness import walk
from recheck import analyze, design, transition
from test_reader_replay import Stub
from two_reports import CASES, CONDITIONS, cases
from membench.fixtures import canonical, public
from membench.oracle import keys


class TrialTests(unittest.TestCase):
    def test_order_and_answer_matrix(self):
        items = cases()
        self.assertEqual(len(items), 16)
        for i in range(4):
            self.assertEqual(Counter(e["variant"] for e in items[i::4]), Counter(CONDITIONS))
        for case, old, updated in zip(CASES, ("cello", "Kestrel", "spirals", "bakery"),
                                      ("harp", "Saffron", "triangles", "windmill"), strict=True):
            variants = {e["variant"]: e for e in items if e["name"] == case.name}
            self.assertEqual(len({canonical(e["ops"][1]) for e in variants.values()}), 1)
            a, b, c = [public(variants[k]["ops"][2]) for k in CONDITIONS[:3]]
            self.assertEqual(dict(a, text=a["text"].replace(old, updated)), b)
            self.assertEqual(dict(b, text=b["text"].replace("August 4", "August 11")), c)
            for mode, ep in variants.items():
                key = keys(ep)
                for i, op in enumerate(ep["ops"][3:]):
                    change = i == 1 and mode == "correction"
                    expected = updated if change else old
                    gold = key[op["id"]]
                    self.assertEqual([c["value"] for c in gold["claims"]], [expected])
                    self.assertEqual(gold["claims"][0]["proofs"], [[ep["ops"][2 if change else 1]["id"]]])
                    self.assertNotIn("target", public(op))
                    self.assertNotIn(old, op["text"])
                    self.assertNotIn(updated, op["text"])

    def test_unattributed_disappeared_and_alternate(self):
        ep = cases()[1]
        first, second = ep["ops"][1:3]
        first_hit = dict(unit="edge1", text="A cello played", sources=[first["id"]], unmapped=0,
                         valid_at=first["at"], invalid_at=None, kind="instrument")
        ended = dict(first_hit, invalid_at=second["at"])
        rows = [{}, dict(snapshot=[first_hit]), dict(snapshot=[ended])]
        self.assertTrue(transition(ep, rows)["broad"])
        self.assertFalse(transition(ep, rows)["strict"])
        first_hit["text"] = ended["text"] = "Nela remembers a cello"
        self.assertTrue(transition(ep, rows)["strict"])
        rows[2]["snapshot"].append(dict(first_hit, unit="edge2"))
        self.assertFalse(transition(ep, rows)["broad"])
        rows[2]["snapshot"] = []
        result = transition(ep, rows)
        self.assertEqual(result["disappeared"], ["edge1"])
        self.assertFalse(result["strict"])

    def test_full_dry_run(self):
        def exchange(op):
            row = dict(id=op["id"])
            if op["op"] == "reset":
                exchange.docs = []
                return dict(row, ready=True)
            if op["op"] == "put":
                exchange.docs.append(op)
                first = exchange.docs[0]
                expiry = op["at"] if len(exchange.docs) == 2 else None
                exchange.hit = dict(unit="test-edge", sources=[first["id"]], valid_at=first["at"],
                                    text=first["author"] + " says " + first["text"], invalid_at=expiry,
                                    kind="test", unmapped=0)
                return dict(row, snapshot=[exchange.hit])
            return dict(row, scope=[d["id"] for d in exchange.docs], hits=[exchange.hit])

        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            folder = Path(td)
            raw = folder / "stub"
            raw.mkdir()
            model = Stub(raw)
            spec = dict(design(), runtime_sha256="stub")
            (raw / "run.json").write_text(canonical(spec))
            for episode in cases():
                walk(Namespace(out=raw, smoke=False), "graphiti", episode, model, exchange)
            (raw / "finished").write_text(str(len(model.calls)) + "\n")
            report, packets, _ = analyze(raw)
            self.assertEqual(report["reader_calls"], 64)
            self.assertEqual(report["overall"]["strict"], 16)
            self.assertEqual(report["overall"]["early"]["after_filter"], 16)
            self.assertEqual(report["overall"]["late"]["before_filter"], 12)
            self.assertEqual(report["overall"]["late"]["after_filter"], 0)
            self.assertEqual(report["overall"]["correct_with_lost_support"], 0)
            self.assertEqual(set(report["first_snapshots"].values()), {1})
            portable = folder / "portable"
            bundle(raw, portable, report, replay=analyze)
            verify(portable, analyze(portable)[0])
            jobs = policies.plan(packets, model.calls)
            self.assertEqual(len(jobs), 32)
            for arm in CONDITIONS:
                for cutoff in ("early", "late"):
                    orders = [j["order"] for j in jobs if j["arm"] == arm and j["cutoff"] == cutoff]
                    for position in zip(*orders):
                        self.assertEqual(set(position), set(policies.ARMS))
            policies.generate(model, jobs, raw / "policies")
            result = policies.analyze(jobs, raw / "policies")
            self.assertEqual(result["calls"], 128)
            self.assertEqual(len(model.calls), 64)
            self.assertEqual(result["overall"]["returned"]["any_support"], 28)
            self.assertEqual(result["overall"]["valid_only"]["any_support"], 16)
            self.assertEqual(result["overall"]["received"]["any_support"], 28)
            self.assertEqual(result["overall"]["valid_first"]["same_input"], 32)
            policies.portable(raw / "policies", portable / "policies", result)
            policies.verify(portable / "policies", policies.analyze(jobs, portable / "policies"))
            bad = json.loads((portable / "run.json").read_text())
            bad["episode_sha256"] = "changed"
            (portable / "run.json").write_text(canonical(bad))
            with self.assertRaisesRegex(ValueError, "Study design changed"):
                analyze(portable)
