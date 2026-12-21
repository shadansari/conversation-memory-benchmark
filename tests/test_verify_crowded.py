"""The separate text recount must work without any exported evaluator files."""
import json
from pathlib import Path
import sys
import unittest
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import paired_adapter as pa
import verify_crowded as independent


class RecountTests(unittest.TestCase):
    def test_public_text_yields_all_message_ids_and_bm25_orders(self):
        with TemporaryDirectory() as td:
            path = Path(td)/"packets"
            episodes = pa.schedule(task=pa.CROWDED)
            pa.export(episodes,"text",path,pa.CROWDED)
            (path/"evaluator").rename(path/"ignored")
            schedule = independent.public_schedule(path/"runner")
            selections, ranks = independent.log_inputs(schedule)
            self.assertEqual(len(selections),384)
            self.assertEqual(len(ranks),128)
            saved = json.loads((ROOT/"reports/log-search.json").read_bytes())
            for v in saved["rows"]:
                docs,keys=schedule[v["story"],v["branch"]]
                for g in ("any","named"):
                    self.assertEqual(keys[g]["source"],v[g]["source"])
                    self.assertEqual(ranks[v[g]["query"]],v[g]["order"]["bm25"])
                    self.assertEqual(v[g]["order"]["recent"],[d["id"] for d in reversed(docs)])
            first = path/"runner"/"001.jsonl"
            before = first.read_text()
            self.assertIn("through March 15, 2032",before)
            first.write_text(before.replace("through March 15, 2032","through March 10, 2032"))
            with self.assertRaisesRegex(ValueError,"deadline"):
                independent.public_schedule(path/"runner")
            first.rename(path/"unused")
            with self.assertRaisesRegex(ValueError,"Incomplete"):
                independent.public_schedule(path/"runner")

    def test_depth_recounts_positions_and_labels_separately(self):
        with TemporaryDirectory() as td:
            dest = Path(td)/"packets"
            pa.export(pa.schedule(task=pa.CROWDED),"text",dest,pa.CROWDED)
            schedule = independent.public_schedule(dest/"runner")
        reports = ROOT/"reports"/"crowded"
        graph,primary = independent.graph_inputs(schedule,reports)
        display,subsets = independent.graph_inputs(schedule,reports,depth=True)
        self.assertEqual(len(display),512)
        expected = sorted(set(primary["returned"])-set(primary["valid_first"]))
        self.assertEqual(len(expected),10)
        self.assertEqual(subsets["displaced"],expected)
        self.assertEqual(set(expected)-set(subsets["missing_label"]),{"raceflag"})
        self.assertEqual(len(subsets["missing_label"]),9)
        for s,b in schedule:
            for g in independent.GOALS:
                five = display[s,b,g,"five"]
                self.assertEqual(five,graph[s,b,g,"valid_first"])
                self.assertEqual(display[s,b,g,"returned"],graph[s,b,g,"ten"])
                self.assertEqual(display[s,b,g,"all_first"],graph[s,b,g,"ten"])
                self.assertLessEqual(set(five),set(display[s,b,g,"all_only"]))
                self.assertLessEqual(set(display[s,b,g,"all_only"]),set(display[s,b,g,"returned"]))

    def test_grade_checks_source_speaker_value_and_support(self):
        key = dict(source="m3",author="Gio",value="tile")
        def run(allowed=True,**changes):
            c=dict(dict(sources=["m3"],value="Tile",speaker="Gio"),**changes)
            return independent.passed(dict(reply=dict(action="answer",claims=[c]),
                                            shown=["m3","m4"] if allowed else ["m4"]),key)
        self.assertTrue(run())
        self.assertTrue(run(speaker=""))
        self.assertTrue(run(value=" ＴＩＬＥ "))
        self.assertFalse(run(speaker=" "))
        for case in (dict(allowed=False),dict(sources=["m3","m4"]),dict(sources=["m4"]),
                     dict(speaker="Taylor"),dict(value="tiles"),dict(stray="x"),dict(value=1)):
            self.assertFalse(run(**case))
