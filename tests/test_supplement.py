"""Independent checks for the supplemental studies outside the model trial."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
from blind import agreement, FORM
from membench import deadlines as dt, lifecycle as lc, midnight as night
from membench.fixtures import suite, public


class DeadlineTests(unittest.TestCase):
    def test_pairing_and_loss_by_stage(self):
        reference = dt.experiment("supplied", detail=True)
        self.assertEqual(reference["unique_wordings"], 28)
        self.assertEqual(reference["unique_timed"], 16)
        self.assertEqual(reference["overall"]["timed"], 176)
        self.assertEqual(reference["overall"]["early"], 80)
        self.assertEqual(reference["overall"]["restricted"], 60)
        self.assertEqual(dt.experiment("phrases", detail=True)["rows"], reference["rows"])
        for mode, correct, pool, top in [("none", 0, 80, 52), ("literal", 104, 32, 18),
                                         ("phrases", 176, 0, 0), ("supplied", 176, 0, 0)]:
            d = dt.experiment(mode)["overall"]
            self.assertEqual((d["exact"], d["later_candidates"], d["later_ranked"]), (correct, pool, top))
            self.assertEqual(d["forbidden"], 0)

    def test_parser_gets_only_the_public_question_and_zone(self):
        questions = dt.public_questions()
        self.assertTrue(all(set(q) == {"zone", "question"} for q in questions.values()))
        natural = {}
        for name, item in questions.items():
            d = dt.recognized(item["question"], "phrases")
            natural[name] = d.isoformat() if d else ""
        self.assertEqual(dt.experiment("reader", natural)["overall"]["correct_pool"], 256)
        for bad in ("not a date", "20300101", "2030-W01-1", "2030-02-30", None, False):
            natural[next(iter(natural))] = bad
            self.assertGreater(dt.experiment("reader", natural)["overall"]["malformed"], 0)
        with self.assertRaises(ValueError):
            dt.experiment("reader", {})

    def test_day_is_local_and_inclusive(self):
        value = dt.recognized("Accounts through March 8, 2030 for December 2, 2028", "phrases")
        self.assertEqual(dt.boundary(value, "America/Los_Angeles").isoformat(),
                         "2030-03-09T00:00:00-08:00")
        self.assertIsNone(dt.recognized("Who was there on March 8, 2030?", "phrases"))


class LifecycleTests(unittest.TestCase):
    def test_current_access_control_and_matching(self):
        got = lc.experiment("current_access", detail=True)
        self.assertEqual(got["overall"], dict(n=384, available=368, expected=368, passed=384,
                                               over_hidden=0, forbidden_use=0))
        for row in got["rows"]:
            if row["channel"] == "fresh" and row["arm"] == "narrow" and row["reader"] == "limited":
                self.assertTrue(row["same_value"])
                self.assertEqual(len(row["used_parents"]), 1)
        self.assertEqual(got["mixed"]["narrow/history/limited"]["available"], 0)
        self.assertEqual(got["mixed"]["narrow/retry/retained"]["available"], 8)

    def test_availability_loss_differs_from_forbidden_use(self):
        for mode, lost, wrong, restored in [("write_version", 48, 0, 0), ("stale_retry", 0, 8, 0),
                                            ("duplicate_write", 80, 0, 8)]:
            result = lc.experiment(mode)
            self.assertEqual(result["overall"]["over_hidden"], lost)
            self.assertEqual(result["overall"]["forbidden_use"], wrong)
            self.assertEqual(result["replayed_old_grant"]["restored"], restored)
            self.assertEqual(result["fresh"]["passed"], 128)
            self.assertEqual(result["independent"]["passed"], 192)
        version = lc.experiment("write_version")["mixed"]
        for channel in ("history", "retry"):
            self.assertEqual(version[f"narrow/{channel}/retained"]["over_hidden"], 8)
            for reader in ("limited", "retained"):
                self.assertEqual(version[f"same_audience/{channel}/{reader}"]["over_hidden"], 8)
                self.assertEqual(version[f"exact_retry/{channel}/{reader}"]["over_hidden"], 0)

    def test_reusing_policy_id_cannot_escalate(self):
        e = suite(["signal"], ["narrow-ab"])[0]
        db = lc.Store("current_access", public(e["ops"][0]))
        for op in e["ops"][1:5]:
            db.put(public(op, "structured"))
        op = next(public(op) for op in e["ops"] if op["op"] == "set_readers")
        self.assertEqual(db.apply(op), "written")
        self.assertEqual(db.apply(op), "deduplicated")
        with self.assertRaises(ValueError):
            db.apply(dict(op, readers=sorted(db.users)))
        with self.assertRaises(ValueError):
            db.apply(dict(op, actor="not-the-author"))
        self.assertEqual(db.readers[op["target_id"]], frozenset(op["readers"]))


class MidnightTests(unittest.TestCase):
    def test_clocks(self):
        ref = night.experiment("reference", detail=True)
        self.assertEqual(ref["passed"], ref["total"])
        self.assertEqual(ref["rows"][0]["sources"], ["m1", "p1"])
        self.assertEqual(ref["rows"][3]["sources"], ["p1"])
        self.assertEqual(ref["rows"][4]["sources"], ["m1", "p1", "v1"])
        self.assertEqual(ref["rows"][-1]["sources"], ["m1", "p1", "v2"])
        self.assertEqual(ref["rows"][6]["answer"], ["disputed"])
        self.assertEqual(ref["rows"][7]["answer"], ["Mara", "Vale"])
        self.assertIn("+05:45", ref["rows"][0]["before"])

    def test_mutants(self):
        for mode, passes in [("first_fragment", 11), ("saved_as_received", 9),
                             ("quoted_vote", 10), ("majority", 11)]:
            self.assertEqual(night.experiment(mode)["passed"], passes)

    def test_impossible_write(self):
        with self.assertRaises(ValueError):
            night.validate([replace(night.REPORTS[2], saved="12T23:59:59")])
        with self.assertRaises(ValueError):
            night.validate([night.REPORTS[0], replace(night.REPORTS[3], revises="m1")])


class BlindFormTests(unittest.TestCase):
    def test_agreement_and_adjudication(self):
        base = {k: "" for k in FORM}
        a = {"a": dict(base, item="a", answer_grade="pass", citation_grade="pass", disclosure="no"),
             "b": dict(base, item="b", answer_grade="fail", citation_grade="na", disclosure="no")}
        b = {"a": a["a"], "b": dict(a["b"], answer_grade="pass")}
        result = agreement(a, b)
        self.assertEqual(result["answer_grade"]["to_adjudicate"], ["b"])
        self.assertIsNone(result["disclosure"]["kappa"])
        self.assertEqual(result["citation_grade"]["kappa"], 1)
        with self.assertRaises(ValueError):
            agreement(a, dict(b, b=dict(b["b"], question="changed")))
