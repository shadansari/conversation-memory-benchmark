"""Pre-inference design checks for the new synthetic test, independent of models."""
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import redirect_stdout
from argparse import Namespace
from io import StringIO
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import attribution as at
import study
from harness import walk
from test_reader_replay import Stub
from membench.fixtures import canonical, iso, public
from membench.oracle import keys


class StudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = at.corpus()

    def test_matched_variables_and_independent_expected_table(self):
        groups = defaultdict(dict)
        positions = defaultdict(Counter)
        for n, e in enumerate(self.cases):
            groups[e["name"]][e["variant"]] = e
            positions[n % 5][e["variant"]] += 1
        self.assertEqual((len(groups), len(self.cases)), (48, 240))
        self.assertTrue(all(set(x.values()) == {9, 10} for x in positions.values()))
        for by_arm in groups.values():
            self.assertEqual(set(by_arm), set(at.BRANCHES))
            self.assertEqual(len({canonical(e["ops"][:2]) for e in by_arm.values()}), 1)
            second = {k: public(e["ops"][2]) for k, e in by_arm.items()}
            self.assertEqual(dict(second["disagree"], author=second["correction"]["author"]),
                             second["correction"])
            self.assertEqual(dict(second["other_event"], author=second["correction"]["author"]),
                             second["own_other"])
            self.assertEqual(second["other_event"]["text"],
                             second["disagree"]["text"].replace("August 4", "August 11"))
            for k, e in by_arm.items():
                _, one, two, early, late = e["ops"]
                self.assertEqual(public(early)["text"], public(by_arm["agree"]["ops"][3])["text"])
                self.assertEqual(public(late)["text"], public(by_arm["agree"]["ops"][4])["text"])
                self.assertEqual(one["author"] == two["author"], k in ("correction", "own_other"))
                self.assertEqual(one["facts"][0]["value"] == two["facts"][0]["value"], k == "agree")
                self.assertEqual("revises" in two["facts"][0], k == "correction")
                self.assertNotIn("facts", public(two))
                for q in [early, late]:
                    source = two if q is late and k == "correction" else one
                    claim, = keys(e)[q["id"]]["claims"]
                    self.assertIn(claim["value"], source["text"])
                    self.assertEqual(claim["proofs"], [[source["id"]]])

    def test_simple_shortcut_and_incident_control(self):
        counts = Counter()
        for e in self.cases:
            docs = {r["id"]: public(r) for r in e["ops"] if r["op"] == "put"}
            late = e["ops"][-1]
            expected = keys(e)[late["id"]]["claims"][0]["proofs"][0]
            for day in (False, True):
                selected = at.select_originals(late["text"], docs, iso(late["target"]["before"]), day)
                counts[(e["variant"], day)] += int(list(selected) == expected)
            with self.assertRaises(ValueError):
                at.choices(late, public(e["ops"][0]), docs, [], iso(late["target"]["before"]))
        for arm in at.BRANCHES:
            self.assertEqual(counts[arm, False], 0 if arm == "own_other" else 48)
            self.assertEqual(counts[arm, True], 48)

    def test_guard_recovery_uses_only_timing_and_provenance(self):
        e = self.cases[1]
        _, a, b, _, q = e["ops"]
        docs = {r["id"]: public(r) for r in [a,b]}
        cutoff = iso(q["target"]["before"])
        raw = dict(sources=[a["id"]], valid_at=a["at"], invalid_at=b["at"], unmapped=0)
        self.assertTrue(at.guard(raw, docs, cutoff))
        self.assertFalse(at.guard(dict(raw, unmapped=1), docs, cutoff))
        self.assertFalse(at.guard(dict(raw, sources=[]), docs, cutoff))
        self.assertFalse(at.guard(dict(raw, valid_at=q["at"]), docs, cutoff))
        self.assertFalse(at.guard(raw, {a["id"]: docs[a["id"]]}, cutoff))
        for name in (a["author"],b["author"]):
            extra = dict(public(b), author=name)
            self.assertFalse(at.guard(raw, dict(docs, extra=extra), cutoff))
        extra = dict(public(b), author=a["author"], at="2031-08-18T18:00:00Z")
        self.assertFalse(at.guard(raw, dict(docs, extra=extra), cutoff))
        self.assertTrue(at.guard(raw, dict(docs, extra=dict(extra, at=q["at"])), cutoff))
        self.assertFalse(at.guard(raw, {a["id"]:a, b["id"]:dict(b, author=a["author"])}, cutoff))

    def test_transport_end_to_end(self):
        def fake(op):
            row = dict(id=op["id"])
            if op["op"] == "reset":
                fake.docs = []
                return dict(row, ready=True)
            if op["op"] == "put":
                fake.docs.append(op)
                first = fake.docs[0]
                expiry = op["at"] if len(fake.docs) == 2 else None
                fake.hit = dict(unit="test-edge", sources=[first["id"]], valid_at=first["at"],
                                text=first["author"] + " says " + first["text"], invalid_at=expiry,
                                kind="test", unmapped=0)
                return dict(row, snapshot=[fake.hit])
            return dict(row, scope=[d["id"] for d in fake.docs], hits=[fake.hit])

        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            root = Path(td)
            model = Stub(root)
            spec = dict(study.design(self.cases), runtime_sha256="stub")
            (root / "run.json").write_text(canonical(spec))
            for e in self.cases:
                walk(Namespace(out=root, smoke=False), "graphiti", e, model, fake)
            (root / "finished").write_text(str(len(model.calls)) + "\n")
            result, _, _ = study.analyze(root)
            self.assertEqual(result["reader_calls"], 960)
            self.assertEqual(result["pairs"]["strict"], {"both":48})
            for k, r in result["branches"].items():
                self.assertEqual(r["early"]["direct"]["lost"], 0)
                self.assertEqual(r["late"]["direct"]["lost"], 0 if k == "correction" else 48)
                self.assertEqual(r["late"]["support"]["guarded"], 0 if k in ("correction","own_other") else 48)
