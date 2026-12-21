"""The distributed worksheets include no system verdicts or hidden keys."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import state_review as sr
import form_pages
from test_pair_review import Page


class Worksheets(unittest.TestCase):
    def test_visibility_and_counts(self):
        pages = form_pages.pages(ROOT/"reports")
        orders = {}
        for filename, raw in pages.items():
            html = raw.decode("utf-8")
            self.assertIn("default-src 'none'",html)
            for marker in ("openai.com","localStorage","fetch(","XMLHttpRequest"):
                self.assertNotIn(marker,html)
            p = Page()
            p.feed(html)
            self.assertEqual(p.external,[])
            doc = json.loads(p.data)
            task, r = doc["task"],doc["reviewer"]
            steps = {"key":["required_source","wording"],"evidence":["meaning","first_source"],
                     "reply":["meaning_grade","source_grade"],"messages":["required_source","wording"],
                     "support":["meaning","first_source"]}
            self.assertEqual(doc["steps"],steps[task])
            self.assertEqual(doc["fields"][-3:-1],steps[task])
            self.assertIn("const keys=D.steps",html)
            self.assertNotIn("Object.keys(D.labels)",html)
            self.assertIn(r,("a","b"))
            self.assertTrue(filename.endswith("-"+r+".html"))
            codes = orders[task,r] = [row["item"] for row in doc["rows"]]
            self.assertEqual(len(set(codes)),len(codes))
            self.assertEqual(len(codes),{"key":96,"evidence":72,"reply":211,"messages":48,"support":29}[task])
            for row in doc["rows"]:
                self.assertEqual(set(row),set(sr.FIELDS[task])|{"item"})
                for private in ("expected","invalid_at","revises","valid_only","disagree","original_literal",
                                    "qwen","ministral","returned","grades"):
                    self.assertNotIn(private,str(row))
        for task in ("key","evidence","reply","messages","support"):
            self.assertNotEqual(orders[task,"a"],orders[task,"b"])
            self.assertCountEqual(orders[task,"a"],orders[task,"b"])

    def test_eight_message_review_covers_every_focal_case_and_no_answers(self):
        items = sr.material(ROOT/"reports","key","crowded")
        trial = {}
        for k,item in items.items():
            original, = item["links"]
            lines = item["content"]["transcript"].splitlines()
            self.assertEqual(len(lines),8)
            self.assertIn(original["value"].lower(),lines[int(original["expected"][1:])-1].lower())
            trial[k] = dict(required_source=original["expected"],wording="clear")
        matched = sr.focus_summary("messages",trial,items)
        self.assertEqual(len(matched["three_match_and_clear"]),16)
        trial[next(iter(trial))]["wording"] = "ambiguous"
        self.assertEqual(len(sr.focus_summary("messages",trial,items)["review"]),1)
        self.assertEqual(len(sr.by_reviewer("messages",trial,items)["inspect"]),1)
        evidence = sr.material(ROOT/"reports","evidence","crowded")
        trial = {}
        for k,item in evidence.items():
            self.assertEqual(len(item["content"]["statements"].splitlines()),5)
            self.assertTrue(item["content"]["question"].startswith("Use reports from "))
            linked, = {r["original_literal"] for r in item["links"]}
            trial[k]=dict(meaning="world",first_source="yes" if linked else "no")
        result = sr.focus_summary("support",trial,evidence)
        self.assertEqual((result["observed"],result["identical_sets"]),(16,3))
        self.assertEqual(len(result["loss_comparison"]["both_loss"]),10)
        with self.assertRaisesRegex(ValueError,"questions and evidence"):
            sr.material(ROOT/"reports","reply","crowded")

    def test_export_escapes_user_strings(self):
        bad = {"row":"</script><img src='local'>"}
        html = form_pages.render(bad).decode("utf-8")
        self.assertNotIn(bad["row"],html)
        page = Page()
        page.feed(html)
        self.assertEqual(json.loads(page.data),bad)

    def test_organizer_rollup_with_synthetic_flags_only(self):
        keys = sr.material(ROOT/"reports","key","focus")
        different = {k:{"required_source":"first","wording":"clear"} for k in keys}
        result = sr.focus_summary("key",different,keys)
        self.assertEqual((result["observed"],len(result["both_match"])),(48,0))
        panels = sr.material(ROOT/"reports","evidence","focus")
        self.assertEqual(sum(len(v["links"]) for v in panels.values()),96)
        test = {k:dict(meaning="world",first_source="yes" if v["links"][0]["original_literal"] else "no")
                for k,v in panels.items()}
        report = sr.focus_summary("evidence",test,panels)
        self.assertEqual((report["observed"],report["identical_sets"]),(48,24))
        self.assertEqual(len(report["loss_comparison"]["both_loss"]),24)
        self.assertFalse(report["loss_comparison"]["literal_only_loss"])
        first = next(iter(test))
        test[first]["first_source"]="uncertain"
        self.assertEqual(len(sr.focus_summary("evidence",test,panels)["loss_comparison"]["unresolved"]),1)
