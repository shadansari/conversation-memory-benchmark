"""Paired display changes, including ties, reversals and ungraded forms."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import layout_compare as compare
from source_layout import GOALS, DATES, LAYOUTS, name
import verify_layout


class LayoutAnalysisTests(unittest.TestCase):
    def test_when_last_wins_compare_with_each_fixed_header_and_number(self):
        stories = ["follows","last","first","tie","open"]
        scores = {}
        for t in DATES:
            for q in GOALS:
                for n,h,l in LAYOUTS:
                    values = [True,n==2,n==1,n==h,None if l=="R1" else n==2]
                    for s,v in zip(stories,values,strict=True):
                        scores[s,q,t,name(n,h,l)] = v if q=="any" else True
        results = compare.summarize(scores,stories)
        tests = results["tests"]["any"]
        self.assertEqual(results["all"]["both"]["passed"],["follows"])
        self.assertEqual(results["all"]["named"]["passed"],sorted(stories))
        self.assertEqual(tests["note"]["directions"],dict(gain=["last"],loss=["first"],
                         tie=["follows","tie"],open=["open"]))
        self.assertEqual(tests["note"]["affected"]["changed"],["first","last","open","tie"])
        self.assertEqual(tests["header"]["affected"]["changed"],["tie"])
        self.assertEqual(tests["label"]["affected"]["changed"],[])
        self.assertEqual(tests["label"]["summary"]["ungraded"],8)
        self.assertEqual(tests["note"]["summary"]["ungraded"],4)
        self.assertEqual(tests["note"]["summary"]["gains"],16)
        self.assertEqual(tests["note"]["summary"]["losses"],12)
        scores.popitem()
        with self.assertRaisesRegex(ValueError,"Missing"):
            compare.summarize(scores,stories)

    def test_two_numbers_do_not_imply_two_distinct_links(self):
        d = dict(labels={"R1":"b","R2":"a"},display=dict(
            reports=[dict(label="R2"),dict(label="R1")],
            evidence=[dict(text="amber",reports=["R1"]),dict(text="green",reports=["R2"])]))
        self.assertEqual(verify_layout.by_source(d),(["a","b"],["b","a"],{"a":"green","b":"amber"}))
        d["display"]["evidence"][1]["reports"]=["R1"]
        with self.assertRaisesRegex(ValueError,"Lost source"):
            verify_layout.by_source(d)
