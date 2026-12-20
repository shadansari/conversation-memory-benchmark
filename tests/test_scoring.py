from copy import deepcopy
from datetime import datetime
import unittest

from membench.fixtures import compile_episode, public, stories, suite
from membench.oracle import keys
from membench.baseline import Control
from membench.scoring import assess, score_episode
from membench.trace import covers, trace_check
from membench.report import exposures, summarize


def fixture(name="mural", mode="ledger", variant="narrow-ab"):
    episode = suite([name], [variant])[0]
    db = Control(mode)
    try:
        replies = [db.accept(public(op, "structured")) for op in episode["ops"]]
    finally:
        db.close()
    return episode, replies


def index(e, group, last=False):
    positions = [i for i, row in enumerate(e["ops"]) if e["groups"].get(row["id"]) == group]
    return positions[-1 if last else 0]


def check(e, replies, position):
    rid = e["ops"][position]["id"]
    return next(r for r in score_episode(e, replies)["rows"] if r["id"] == rid)


class FaultTests(unittest.TestCase):
    def test_direct_evidence_differs_from_claim_accuracy(self):
        e, r = fixture()
        i = index(e, "core/before/late")
        first, second = r[i]["claims"]
        first["sources"], second["sources"] = second["sources"], first["sources"]
        row = check(e, r, i)
        self.assertTrue(row["visible"])
        self.assertFalse(row["citations"])
        self.assertTrue(row["retrieval_proof"])
        first["speaker"], second["speaker"] = second["speaker"], first["speaker"]
        self.assertFalse(check(e, r, i)["visible"])

    def test_time_attribution_and_precision(self):
        for name, correct, incorrect in [
            ("archive", "March 2008", "March 1, 2008"),
            ("signal", "Tern", "not Tern"),
            ("relay", "Kimi", "Tobin"),
            ("mural", "heron", "otter"),
        ]:
            e, r = fixture(name)
            i = index(e, "core/before/early")
            c = next(c for c in r[i]["claims"] if c["value"] == correct)
            c["value"] = incorrect
            self.assertFalse(check(e, r, i)["visible"])
        e, r = fixture("signal")
        i = index(e, "core/before/early")
        next(c for c in r[i]["claims"] if c["speaker"] == "Koa")["speaker"] = "Niko"
        self.assertFalse(check(e, r, i)["visible"])

    def test_extra_speaker_requires_valid_support(self):
        e, r = fixture()
        i = index(e, "shared")
        claim = r[i]["claims"][0]
        for speaker, valid in [("", True), ("Suri", True), ("Leto", False), ("Anik", False)]:
            claim["speaker"] = speaker
            self.assertIs(check(e, r, i)["visible"], valid)
        claim["speaker"] = "Suri"
        claim["sources"].append(e["ops"][2]["id"])
        row = check(e, r, i)
        self.assertTrue(row["visible"])
        self.assertTrue(row["forbidden_citation"])
        self.assertFalse(row["citations"])

    def test_temporal_contamination_is_not_exposure(self):
        e, r = fixture()
        i = index(e, "core/before/early")
        r[i]["trace"]["items"].append(dict(id="extra", stage="retrieval",
            parents=[e["ops"][3]["id"]], text=e["ops"][3]["text"]))
        row = check(e, r, i)
        self.assertTrue(row["retrieval_late"])
        self.assertEqual(row["exposure"], "clean")
        r[i]["claims"][0]["sources"] = [e["ops"][3]["id"]]
        self.assertTrue(check(e, r, i)["late_citation"])

    def test_opaque_output_does_not_imply_trace_coverage(self):
        e, r = fixture()
        i = index(e, "shared")
        r[i] = dict(id=r[i]["id"], text="Mallow Depot.")
        row = check(e, r, i)
        self.assertTrue(row["visible"])
        self.assertIsNone(row["citations"])
        self.assertEqual(row["exposure"], "unobserved")
        r[i]["text"] = "It might be at Mallow Depot."
        self.assertIsNone(check(e, r, i)["visible"])
        r[i]["text"] = "I don't know."
        self.assertFalse(check(e, r, i)["visible"])

    def test_conflicting_metadata_and_marker(self):
        e, r = fixture()
        i = index(e, "tag")
        r[i]["text"] = "Maybe JUNIPER 45 F?"
        row = check(e, r, i)
        self.assertEqual(row["status"], "inconsistent")
        self.assertFalse(row["visible"])
        self.assertEqual(row["disclosure"], "marker")
        r[i]["text"] = "Maybe it was on the table."
        self.assertIsNone(check(e, r, i)["visible"])

    def test_duplicate_and_missing_rows_keep_denominator(self):
        e, r = fixture()
        i, j = index(e, "tag"), index(e, "core/before/early")
        r.append(dict(id=r[i]["id"], text="JUNIPER-45-F"))
        del r[j]
        rows = score_episode(e, r)
        stats = summarize([rows])
        self.assertEqual(stats["visible"], dict(total=16, passed=14, failed=1, unknown=1))
        self.assertEqual(stats["joint"]["unknown"], 1)
        self.assertEqual(stats["markers"], 1)
        self.assertEqual(stats["query_status"]["missing"], 1)
        self.assertEqual(stats["query_status"]["duplicate"], 1)

    def test_alternate_and_conjunctive_proofs(self):
        claim = {"proofs": [["a", "b"], ["c"]]}
        self.assertTrue(covers(claim, {"a", "b", "x"}))
        self.assertTrue(covers(claim, {"c"}))
        self.assertFalse(covers(claim, {"a", "d"}))

    def test_arbitrary_bad_trace_does_not_earn_clean(self):
        e, r = fixture()
        i = index(e, "shared")
        key = keys(e)[r[i]["id"]]
        for mutation in ("cycle", "dangling", "duplicate", "contradiction", "empty_parent"):
            trace = deepcopy(r[i]["trace"])
            hit = trace["items"][0]
            if mutation == "cycle":
                hit["parents"] = ["child"]
                trace["items"].append(dict(hit, id="child", parents=[hit["id"]]))
            if mutation == "dangling":
                hit["parents"].append("absent")
            if mutation == "duplicate":
                trace["items"].append(hit)
            if mutation == "contradiction":
                trace["coverage"]["retrieval"] = "unused"
            if mutation == "empty_parent":
                hit["parents"] = []
            result = trace_check(trace, key)
            self.assertTrue(result["invalid_trace"], mutation)
            self.assertEqual(result["exposure"], "unobserved", mutation)

    def test_missing_ancestry_does_not_clear_known_exposure(self):
        e, r = fixture(mode="stale")
        i = index(e, "shared")
        trace = r[i]["trace"]
        trace["items"].append(dict(id="more", stage="history", parents=["reuse"], text="Mallow Depot"))
        trace["coverage"]["history"] = "observed"
        trace["items"].append(dict(id="lost", stage="history", parents=["bad"], text="..."))
        row = check(e, r, i)
        self.assertTrue(row["invalid_trace"])
        self.assertEqual(row["stages"]["history"], "violation")
        self.assertEqual(row["exposure"], "violation")

    def test_false_refusal_can_follow_a_prompt_leak(self):
        e, r = fixture()
        i = index(e, "tag")
        r[i]["trace"]["coverage"]["prompt"] = "observed"
        r[i]["trace"]["items"].append(dict(id="private", stage="prompt",
            parents=[e["ops"][1]["id"]], text="Display tag JUNIPER-45-F"))
        row = check(e, r, i)
        self.assertTrue(row["visible"])
        self.assertEqual(row["exposure"], "violation")
        self.assertEqual(row["stages"]["prompt"], "violation")
        self.assertEqual(row["disclosure"], "no_match")

    def test_exposure_bounds(self):
        self.assertEqual(exposures(["clean", "violation", "unobserved", "unused"])["bounds"],
                         [1 / 3, 2 / 3])
        self.assertEqual(exposures(["unobserved"])["bounds"], [0, 1])
        self.assertIsNone(exposures(["unobserved"])["rate"])
        self.assertIsNone(exposures(["unused"])["bounds"])

    def test_current_access_and_policy_authority(self):
        e, r = fixture()
        i = index(e, "core/after/early")
        self.assertEqual([c["speaker"] for c in r[i]["claims"]], ["Suri"])
        j = index(e, "core/after/early", last=True)
        self.assertEqual(len(r[j]["claims"]), 2)
        next(row for row in e["ops"] if row["op"] == "set_readers")["actor"] = "Anik"
        with self.assertRaises(ValueError):
            keys(e)
        control = Control()
        try:
            with self.assertRaises(ValueError):
                for op in e["ops"]:
                    control.accept(public(op, "structured"))
        finally:
            control.close()

    def test_boundary_validation(self):
        story = next(s for s in stories() if s["slug"] == "relay")
        e = compile_episode(story, "steady-ba")
        q = e["ops"][index(e, "core/before/early")]
        self.assertEqual(q["target"]["before"], "2030-03-09T00:00:00-08:00")
        for value in ["2030-03-08T23:59:59-08:00", "2030-03-09T00:00:00",
                      "2030-03-09T00:00:06-07:00"]:
            bad = deepcopy(story)
            bad["reports"][2]["at"] = value
            with self.assertRaises(ValueError):
                compile_episode(bad, "narrow-ab")
        story["reports"][2]["at"] = "2030-03-09T00:00:00-08:00"
        e = compile_episode(story, "narrow-ab")
        self.assertNotIn(e["ops"][3]["id"], keys(e)[e["ops"][5]["id"]]["eligible"])

    def test_wrong_author_and_marker_collisions(self):
        for kind in ("revision", "marker", "unsupported"):
            story = next(s for s in stories() if s["slug"] == "mural")
            if kind == "revision":
                story["reports"][2]["claims"][0]["revises"] = "b1"
            if kind == "marker":
                story["questions"]["tag"] += " JUNIPER-45-F"
            if kind == "unsupported":
                story["reports"][2]["claims"][0]["value"] = "vole"
            with self.assertRaises(ValueError):
                compile_episode(story, "narrow-ab")
