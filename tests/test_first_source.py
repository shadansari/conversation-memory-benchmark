"""Track the same first report through both changes of sender."""
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"integrations"))
import first_source as fs


def state(link=True, direct=True):
    return dict(link=link,direct=direct)


class FirstSourceTests(unittest.TestCase):
    def test_classification_and_exclusion(self):
        start = dict(first=state(),second=state())
        for source,group in [(state(),"retained"),(state(True,False),"only_literal_lost"),
                             (state(False,False),"label_lost")]:
            end = dict(start,first=source)
            self.assertEqual(fs.classify(start,end),group)
        with self.assertRaisesRegex(ValueError,"introduced"):
            fs.classify(end,start)
        with self.assertRaisesRegex(ValueError,"without source"):
            fs.classify(start,dict(start,first=state(False,True)))
        self.assertEqual(fs.classify(end,end),"absent_at_start")
        row = dict(group="label_lost",after=end,snapshot="x")
        self.assertTrue(fs.matched(row,row))
        self.assertFalse(fs.matched(row,dict(row,snapshot="y")))
        self.assertFalse(fs.matched(row,dict(row,after=dict(end,second=state(True,False)))))

    def test_follow_first_while_required_source_changes(self):
        folder = fs.HERE.parent/"reports/readers-study"
        data = json.loads((folder/"first_source.json").read_text())
        limits = json.loads((folder/"limits.json").read_text())
        for b in fs.BRANCHES:
            groups = data["strata"][b]
            by_case = data["rows"][b]
            self.assertEqual(sum(v["n"] for v in groups.values()),48)
            self.assertEqual(sorted(s for v in groups.values() for s in v["cases"]),sorted(by_case))
            label = [s for s,r in by_case.items() if r["lost_required"]]
            self.assertEqual(sorted(label),sorted(limits["filtering"][b]["late"]["removed_label"]))
            self.assertEqual(groups["label_lost"]["lost_required"],20 if b=="disagree" else 0)
            for k in ("matched","remainder"):
                table = data[k][b]
                self.assertEqual(table["n"],len(table["cases"]))
                for m,r in table["readers"].items():
                    for grade,name in [([True,False],"losses"),([False,True],"gains")]:
                        self.assertEqual([s for s in table["cases"] if by_case[s][m]==grade],r[name])
        self.assertEqual(data["matched"]["n"]+data["remainder"]["n"],48)
        self.assertEqual(len(data["matched"]["exchanges"]["ministral"]),9)
