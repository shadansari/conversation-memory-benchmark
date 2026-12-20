"""Verify all levels and null conventions of the human-readable analysis export."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import export_results as ex


class AnalysisExportTests(unittest.TestCase):
    def test_all_observations_and_calls(self):
        with TemporaryDirectory() as td:
            out = Path(td)/"tables"
            counts = ex.export(ex.HERE.parent/"reports","pilot",out)
            self.assertEqual(counts, {"graphs.csv":16,"questions.csv":32,"answers.csv":512,"reader_calls.csv":190})
            inventory = ex.json.loads((out/"manifest.json").read_text("utf-8"))
            tables = {}
            for name, num in counts.items():
                self.assertEqual(sha256((out/name).read_bytes()).hexdigest(),inventory["files"][name]["sha256"])
                with (out/name).open(encoding="utf-8",newline="") as f:
                    tables[name] = list(csv.DictReader(f))
                self.assertEqual(len(tables[name]),num)
            uses = ex.Counter((r["reader"],r["call"]) for r in tables["answers.csv"])
            self.assertEqual(len(uses),len(tables["reader_calls.csv"]))
            for c in tables["reader_calls.csv"]:
                self.assertEqual(uses[c["reader"],c["call"]], int(c["uses"]))
            self.assertEqual(sum(r["branch"] == "disagree" and r["deadline"] == "late" and
                                 r["strict_path"] == "1" for r in tables["questions.csv"]),3)
            self.assertEqual(sum(r["strict"] == "1" for r in tables["graphs.csv"]),7)
            self.assertEqual(sum(r["branch"] == "correction" and r["deadline"] == "late" and
                                 r["policy"] == "valid_only" and r["cited"] == "1"
                                 for r in tables["answers.csv"]),8)

    def test_graph_only_and_no_silent_coercion(self):
        tables,_ = ex.capture(ex.HERE.parent/"reports","pilot",False)
        self.assertEqual(set(tables),{"graphs.csv","questions.csv"})
        self.assertEqual([ex.cell(k) for k in (True,False,None," =A1","no_search")],
                         [1,0,"","' =A1","no_search"])
