"""Compare the current-state selectors and report-deadline selectors without a model."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "integrations"))
import check_stalebench as bridge


class SelectorTests(unittest.TestCase):
    def test_stable_order_and_future_end(self):
        later = "2031-08-17T14:00:00Z"
        rows = [dict(id=i,invalid_at=end) for i,end in enumerate((later,None,later,None))]
        out = bridge.selectors(rows)
        self.assertEqual([r["id"] for r in out["valid_first"]],[1,3,0,2])
        self.assertEqual([r["id"] for r in out["valid_only"]],[1,3])
        self.assertEqual([r["id"] for r in rows],[0,1,2,3])

    def test_reject_modified_source_before_loading(self):
        with TemporaryDirectory() as td:
            p = Path(td)/"diagnostic.py"
            p.write_text("raise Exception()",encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Wrong StaleBench"):
                bridge.upstream(p)

    def test_same_questions_two_keys(self):
        result = bridge.build(ROOT/"reports","study")
        for row in result["matched"]["late"]["critical"].values():
            self.assertEqual((row["n"],row["equal"],row["same_presentation"]),(96,96,96))
        self.assertEqual(result["matched"]["early"]["critical"]["valid_only"]["equal"],1)
        a,b = [result["ranks"][t]["valid_first"]["1"] for t in bridge.TARGETS]
        self.assertEqual((a["before"],a["after"],b["before"],b["after"]),(41,19,4,25))
        self.assertEqual(len(set(a["loss"]) & set(b["gain"])),20)
        self.assertEqual((a["gain"],b["loss"]),([],[]))
        self.assertEqual(len(result["ranks"]["named"]["valid_only"]["5"]["loss"]),24)
        self.assertEqual(result["ranks"]["latest"]["valid_only"]["5"]["after"],48)
        self.assertEqual(result["missing_disagree"],[])
