"""Software fixtures only. No human grades are generated or imported."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import reply_review as rr
import state_review as sr
from test_state_review import save_fixture_form


class ReplyReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = sr.material(ROOT/"reports","reply","focus")

    def test_exact_duplicates_and_original_mappings(self):
        self.assertEqual(len(self.items),211)
        totals = Counter()
        for item in self.items.values():
            reply = item["content"]
            self.assertEqual(set(reply),set(rr.FIELDS))
            self.assertTrue(all(r["grades"]==item["links"][0]["grades"] for r in item["links"]))
            for record in item["links"]:
                totals[record["branch"],record["model"],record["policy"]]+=1
                if record["grades"]["exact"] is None:
                    self.assertEqual((record["story"],record["model"]),("roof","qwen"))
                    self.assertEqual((reply["action"],reply["value"],reply["citations"]),("answer","","None"))
        self.assertEqual((len(totals),set(totals.values())),(8,{48}))
        with self.assertRaisesRegex(ValueError,"original focused study"):
            sr.material(ROOT/"reports","reply","pilot")

    def test_defined_failure_dominates_uncertainty(self):
        self.assertIsNone(rr.joint([True,None]))
        self.assertFalse(rr.joint([False,None]))
        self.assertTrue(rr.joint([True,True]))
        rows = {(s,b,v):v==("valid_only" if b=="correction" else "returned")
                for s in ("one","two") for b in rr.BRANCHES for v in rr.VIEWS}
        rows["one","disagree","valid_only"]=None
        result = rr.contrast(rows)
        self.assertEqual(result["exchanges"],["two"])
        self.assertEqual(result["pair"]["after_unresolved"],1)
        rows.popitem()
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            rr.contrast(rows)

    def test_machine_self_check_separate_from_human_comparison(self):
        # A temporary test fixture copies existing machine verdicts and exercises every join.
        labels = {True:"pass",False:"fail",None:"uncertain"}
        with TemporaryDirectory() as path:
            a,b = (Path(path)/name for name in ("a.csv","b.csv"))
            data = [dict(item=k,**v["content"],meaning_grade=labels[v["links"][0]["grades"]["exact"]],
                         source_grade="pass") for k,v in self.items.items()]
            save_fixture_form(a,data,"reply")
            save_fixture_form(b,[dict(r,meaning_grade="uncertain") for r in reversed(data)],"reply")
            result = sr.compare("reply",[a,b],self.items,focus=True)
            self.assertEqual(result["agreement"]["meaning_grade"]["n"],len(data))
            first = result["first"]["paired"]
            self.assertEqual(first["occurrences"],384)
            values = json.loads((ROOT/"reports/readers-study/values.json").read_text())["readers"]
            for model,r in first["readers"].items():
                ref = values[model]["criteria"]["exact"]
                self.assertEqual(r["complete"]["observed"],47)
                planned = json.loads((ROOT/"reports/readers-study/populations.json").read_text())["complete"]
                self.assertEqual(r["complete"]["pair"]["matrix"],
                                 planned["readers"][model]["exact"]["changes"]["pair"]["matrix"])
                for g in ("pair","correction","disagree"):
                    self.assertEqual(ref[g]["comparison"],r[g])
                    self.assertEqual(result["second"]["paired"]["readers"][model][g]["scoreable"],0)
                self.assertEqual(ref["both_branches"]["exchanges"],r["exchanges"])
                self.assertEqual(len(r["automatic"]["exact"]["inspect"]),int(model=="qwen"))
            data[0]["citations"]="Altered"
            save_fixture_form(a,data,"reply")
            with self.assertRaisesRegex(ValueError,"Modified review content"):
                sr.compare("reply",[a,b],self.items,focus=True)
