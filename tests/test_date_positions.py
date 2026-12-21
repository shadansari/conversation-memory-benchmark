"""The top note may be either label. The two questions require exactly the same evidence."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"integrations"))
import date_positions as pos


class DatePositionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = ROOT/"reports"
        cls.calls, entries = pos.capture(root, "receipt-study")
        cls.rows = {tuple(r[k] for k in ("reader","story","branch","cutoff","policy")):r for r in entries}
        cls.subset = pos.strict_json((root/"readers-receipt-study/comparison.json").read_text())["plan"]["two_notes"]

    def test_original_rank_and_header_number_are_not_the_position(self):
        self.assertEqual(len(self.subset),34)
        self.assertEqual({labels[0] for labels in self.subset.values()},{"R1","R2"})
        cells = pos.positions(self.calls,self.rows,"qwen",self.subset)
        for name,order in self.subset.items():
            for p,label in enumerate(order,1):
                q = cells[name,label,"latest",p]
                r = cells[name,label,"named",p]
                self.assertEqual((q["policy"],r["policy"]),("returned","returned"))
                self.assertEqual((q["label"],r["label"]),(label,label))
                self.assertEqual(q["required_source"],r["required_source"])
                self.assertEqual(cells[name,label,"latest",3-p]["policy"],"reverse")
        results = pos.within(cells,self.subset,"citation_only")
        self.assertEqual([(r["latest"]["before"],r["latest"]["after"]) for r in results.values()],
                         [(14,34),(29,34)])
        self.assertEqual(results["R1"]["named"]["before"],34)
        self.assertIn("chime",results["R1"]["latest"]["gains"])

    def test_moved_links_and_bad_dates_fail(self):
        story = "chime"
        key = "qwen",story,"any","swapped","returned"
        idx = self.rows[key]["call"]
        for field in ("date","link","question","source"):
            with self.subTest(field=field):
                bad = deepcopy(self.calls[idx])
                display = bad["display"]
                if field == "date":
                    display["reports"][0]["received"] = "2031-08-12T14:00:00Z"
                elif field == "link":
                    display["evidence"].reverse()
                elif field == "question":
                    idx2 = self.rows["qwen",story,"first","swapped","returned"]["call"]
                    display["question"] = self.calls[idx2]["display"]["question"]
                else:
                    bad["labels"]["R1"] = "wrong"
                with self.assertRaisesRegex(ValueError,"dates, source"):
                    pos.positions({**self.calls,idx:bad},self.rows,"qwen",{story:self.subset[story]})

    def test_missing_grade_is_neither_a_gain_nor_a_loss(self):
        d = pos.compare(dict(a=True,b=None,c=False,d=True),dict(a=None,b=True,c=True,d=False))
        self.assertEqual(d["gains"],["c"])
        self.assertEqual(d["losses"],["d"])
        self.assertEqual((d["n"],d["scoreable"],d["ungraded"]),(4,2,["a","b"]))
        self.assertEqual(pos.choice(dict(status="blank_value",chosen="R2",response="answer")),"?")
        self.assertEqual(pos.choice(dict(status="scored",chosen="R1|R2",response="answer")),"-")
        with self.assertRaisesRegex(ValueError,"Unpaired"):
            pos.compare({"a":True},{"b":False})
