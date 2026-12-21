"""Changing question weights leaves graded cases and denominators intact."""
from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"integrations"))
import question_mix as mix


class QuestionMixTests(unittest.TestCase):
    def test_endpoints_and_ties(self):
        self.assertEqual(mix.tie(-18,19), "19/37")
        self.assertEqual(mix.tie(1,-2), "2/3")
        self.assertEqual(mix.tie(0,1), "1")
        self.assertEqual(mix.tie(1,0), "0")
        self.assertEqual(mix.tie(0,0), "all")
        self.assertEqual(mix.tie(2,2), "none")
        self.assertEqual(mix.tie(-2,-1), "none")
        self.assertEqual(mix.tie(1,2), "none")

    def test_one_ungraded_response_per_view(self):
        t = mix.rates(4, [[3,1],[1,2]], [[0,1],[1,0]])
        self.assertEqual(t["delta"], [-2,1])
        self.assertEqual(t["tie"], "1/3")
        self.assertEqual(t["points"]["50"], dict(before="1/2", after="3/8",
                                                   change="-1/8", bounds=["-1/4","0"]))
        self.assertEqual(t["points"]["0"]["bounds"], ["0","1/4"])
        self.assertEqual(t["points"]["100"]["bounds"], ["-1/2","-1/4"])
        self.assertEqual(t["points"]["75"]["change"], "-5/16")
        with self.assertRaisesRegex(ValueError, "Invalid question"):
            mix.rates(3, [[3,1],[1,2]], [[1,0],[0,0]])
        with self.assertRaisesRegex(ValueError, "two observed"):
            mix.rates(0, [[0,0],[0,0]], [[0,0],[0,0]])

    def test_against_individual_grades(self):
        # Grade in receipt order of the policies. Only the first two cases are in the cohort.
        cohorts = {
            "disagree": {"a":(True,False), "b":(True,None), "c":(True,True)},
            "correction": {"a":(False,True), "b":(False,True), "c":(False,True)}
        }
        items = {branch: dict(missing=["x"], **{k:{v:[s for s in grades if grades[s][i] is status]
                      for i,v in enumerate(mix.VIEWS)} for k,status in (("passed",True),("unresolved",None))})
                 for branch,grades in cohorts.items()}
        answer = mix.count(items, {"a","b"})
        for w in mix.WEIGHTS:
            rate = answer["points"][str(w)]
            for i,phase in enumerate(("before","after")):
                expected = sum(Fraction(weight,200) for s in ("a","b")
                               for b,weight in zip(mix.BRANCHES,[w,100-w]) if cohorts[b][s][i])
                self.assertEqual(Fraction(rate[phase]), expected)
        with self.assertRaisesRegex(ValueError, "Missing branch"):
            mix.count(items, {"a","x"})
        items["disagree"]["passed"]["valid_only"].append("b")
        with self.assertRaisesRegex(ValueError, "Duplicated"):
            mix.count(items, {"a","b"})
