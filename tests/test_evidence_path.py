"""Separate screening, transition, exposure and paired response denominators."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import evidence_path as path
import reader_matrix as matrix
from membench.fixtures import iso
from two_reports import cases


class PathTests(unittest.TestCase):
    def test_split_links_and_values(self):
        a = dict(unit="a", text="Nela recalls a cello.", sources=["r1"])
        b = dict(unit="b", text="A cello appears here.", sources=["r2"])
        c = dict(unit="c", text="Nela was at the event.", sources=["r1"])
        def report(hits):
            return path.availability(hits, "r1", "cello", "Nela")
        self.assertTrue(report([a])["named"])
        for hits, label in [([], "lost_both"), ([b], "lost_link"), ([c], "lost_value"), ([b,c], "split")]:
            result = report(hits)
            self.assertFalse(result["direct"])
            self.assertEqual(path.split_loss(result), label)
        self.assertTrue(report([dict(b,text=a["text"])])["either"])
        with self.assertRaises(ValueError):
            path.split_loss(report([a]))

    def test_exclusion_reason_does_not_assume_every_end_is_the_arrival(self):
        first, second = cases()[1]["ops"][1:3]
        boundary = iso("2031-08-19T00:00:00Z")
        def cause(start, end):
            return path.excluded_for(dict(valid_at=start, invalid_at=end), boundary, first, second)
        self.assertEqual(cause(None, second["at"]), "second_receipt")
        self.assertEqual(cause(None, first["at"]), "first_receipt")
        self.assertEqual(cause(None, "2031-08-04T13:00:00Z"), "event_day")
        self.assertEqual(cause(None, "2031-08-09T13:00:00Z"), "other_end")
        self.assertEqual(cause("2031-08-19T00:00:00Z", None), "later_start")
        self.assertEqual(cause("2031-08-19T00:00:00Z", first["at"]), "both_bounds")
        with self.assertRaises(ValueError):
            cause(None, "2031-08-19T00:00:00Z")

    def test_multi_source_and_missing_search(self):
        ep = cases()[1]
        first, second = ep["ops"][1:3]
        base = dict(text="Nela recalls a cello.", unit="one", sources=[first["id"]], unmapped=0,
                    valid_at=first["at"], invalid_at=None, kind="recall")
        initial = [base]
        ended = dict(base, invalid_at=second["at"])
        later = dict(base, unit="two", text="The solo was on a harp.", sources=[second["id"]],
                     valid_at=second["at"])
        records = [dict(id=q["id"]) for q in ep["ops"]]
        records[1]["snapshot"], records[2]["snapshot"] = initial, [ended, later]
        for row in records[3:]:
            row.update(scope=[first["id"],second["id"]], hits=[ended,later])
        data = path.inspect(ep, records)
        self.assertTrue(data["late"]["strict_path"])
        self.assertFalse(data["early"]["lost"])
        self.assertTrue(data["early_presentations"]["returned"]["later_link"])
        self.assertFalse(data["early_presentations"]["valid_only"]["later_link"])
        records[-1]["hits"] = [later]
        data = path.inspect(ep, records)
        self.assertTrue(data["strict"])
        self.assertFalse(data["late"]["strict_path"])
        self.assertFalse(data["late"]["lost"])
        records[3]["hits"] = [dict(ended, text="Nela recalls a cello and a harp.")]
        exposed = path.inspect(ep, records)["early_presentations"]
        self.assertTrue(exposed["received"]["alternative_without_link"])

    def test_failed_calls_are_included_once(self):
        a = dict(seconds=1.0, phase="x/put", usage={"prompt_tokens": 10, "completion_tokens": 3})
        details = dict(inputs=dict(collection=dict(failures=[dict(calls=[a])], original_calls=2)))
        costs = path.resources(details,[a])
        self.assertEqual((costs["total"]["prompt"],costs["failed"]["generated"]), (20,3))
        self.assertEqual(costs["complete"]["seconds"], 1)
        with self.assertRaisesRegex(ValueError, "Unbalanced"):
            path.resources(details,[])


class MatrixTests(unittest.TestCase):
    def test_missing_branch_changes_observed_set(self):
        layout = matrix.groups(cases())
        cells = {(s,b,t,"returned"):dict(cited=True) for s, tests in layout["all"].items() for b,t in tests}
        del cells["walk","agree","early","returned"]
        self.assertEqual(len(matrix.rollup(cells, layout["pair"], "returned")), 4)
        self.assertEqual(len(matrix.rollup(cells, layout["early"], "returned")), 3)
        self.assertEqual(len(matrix.rollup(cells, layout["all"], "returned")), 3)
        cells["walk","correction","late","returned"]["cited"] = None
        grades = matrix.rollup(cells, layout["pair"], "returned")
        self.assertIsNone(grades["walk"])
        cells["walk","disagree","late","returned"]["cited"] = False
        self.assertIs(matrix.rollup(cells, layout["pair"], "returned")["walk"], False)

    def test_one_shared_prompt_does_not_prove_correctness(self):
        layout = matrix.groups(cases())["early"]
        rows = {("walk",b,t,"p"):dict(rendered="Same wrong value.", prompt="p", cited=False)
                for b,t in layout["walk"]}
        report = matrix.early_variation(rows,"p",{"walk"},{"walk"},layout)
        self.assertEqual(report["reply_changed"], [])
        rows["walk","disagree","early","p"]["rendered"] = "Other wrong value."
        with self.assertRaisesRegex(ValueError, "identical cached"):
            matrix.early_variation(rows,"p",{"walk"},{"walk"},layout)
        rows["walk","disagree","early","p"]["prompt"] = "variant"
        report = matrix.early_variation(rows,"p",{"walk"},{"walk"},layout)
        self.assertEqual(report["reply_changed_same_first"], ["walk"])
