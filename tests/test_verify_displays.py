"""Portable display audit. The exporter handles the model-specific input encoding."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import export_displays as exporter
import verify_displays as audit


class DisplayRecountTests(unittest.TestCase):
    def test_swapping_dates_changes_the_latest_source_but_keeps_the_named_source(self):
        first = "2031-08-15T14:00:00Z"
        second = "2031-08-17T14:00:00Z"
        known = {"a":("slate","Arin",first),"b":("tile","Ada",second)}
        by_name = "Among reports from Arin, select the last one."
        either = "Among reports from any contributor, select the last one."
        for x,y,expected in ((first,second,"b"),(second,first,"a")):
            headers = {"a":dict(reporter="Arin",received=x),"b":dict(reporter="Ada",received=y)}
            self.assertEqual(audit.latest(known,by_name,headers),("a","slate","Arin"))
            self.assertEqual(audit.latest(known,either,headers)[0],expected)
            with self.assertRaisesRegex(ValueError,"owner"):
                audit.latest(known,either,{**headers,"b":dict(headers["b"],reporter="Arin")})

    def test_value_and_citation_must_be_in_the_same_claim(self):
        claim = dict(value="Tile",speaker="Ada",sources=["b"])
        key = "b","tile","Ada"
        def scores(*claims,shown=("a","b")):
            return audit.grade(dict(shown=shown,reply=dict(action="answer",claims=list(claims))),key)
        self.assertEqual(scores(claim),{"visible","in_list","citation_only","cited"})
        self.assertEqual(scores(claim,shown=["a"]),{"visible"})
        self.assertEqual(scores(dict(claim,speaker="Arin")),{"citation_only"})
        self.assertEqual(scores(dict(claim,sources=["b","b"])),{"ungraded"})
        self.assertEqual(scores(),{"ungraded"})
        wrong = dict(claim,value="slate")
        self.assertEqual(scores(wrong,dict(claim,sources=["a"])),{"multiple"})
        self.assertEqual(scores(wrong,claim),{"multiple","in_list"})

    def test_position_audit_matches_the_word_to_its_own_report(self):
        records = {"a":("raft","Ari",""),"b":("boat","Bo","")}
        labels = {"R1":"a","R2":"b"}
        def apply(a,b,links):
            notes = [dict(text=a,reports=links),dict(text=b,reports=["R1"])]
            return audit.screen(dict(evidence=notes),labels,records)
        self.assertEqual(apply("A Boat","Raft.",["R2"]),["R2","R1"])
        self.assertIsNone(apply("Raft.","A boat",["R2"]))
        self.assertIsNone(apply("A boat","A draft",["R2"]))
        self.assertIsNone(apply("A raft","A raft",["R1"]))
        self.assertIsNone(apply("A boat","A raft",["R1","R2"]))

    def test_derive_sources_without_gold_or_scores(self):
        records,rows = exporter.capture(ROOT/"reports","goal-study")
        for row in records.values():
            del row["target"]
        with TemporaryDirectory() as folder:
            path = Path(folder)/"original"
            exporter.export(path,records,rows)
            (path/"presentations.csv").unlink()
            name,original = audit.exported(path)
            self.assertEqual(name,"goal-study")
            self.assertEqual(len(original),576)
            case = original["roof","any","late","full"]
            facts = audit.facts(case,["tile","slate"])
            header_ids = case["labels"]
            self.assertEqual(facts[header_ids["R1"]][:2],("slate","Arin"))
            self.assertEqual(facts[header_ids["R2"]][:2],("tile","Ada"))
            with (path/"calls.jsonl").open("ab") as f:
                f.write(b"\n")
            with self.assertRaisesRegex(ValueError,"Changed display"):
                audit.exported(path)
