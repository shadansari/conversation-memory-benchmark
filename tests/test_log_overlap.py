"""Directly check changes on the latest report against the five IDs seen by the reader."""
import gzip
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import log_overlap


class OverlapTests(unittest.TestCase):
    def test_account_presence_and_joint_switches(self):
        reports = ROOT/"reports"
        original = json.loads((reports/"log-search.json").read_bytes())
        history = {r["story"]:r for r in original["rows"] if r["branch"] == "disagree"}
        observed = log_overlap.build(reports)
        comparison = json.loads((reports/"readers-log/comparison.json").read_bytes())
        self.assertEqual([observed["groups"][k]["n"] for k in ("both","added","removed","neither")],
                         [4,12,0,0])
        for m,reader in comparison["readers"].items():
            folder = reports/"readers-log"/m
            with gzip.open(folder/"answers.jsonl.gz") as src:
                calls = {r["result"]["call"]:r["result"]["shown"] for r in map(json.loads,src)}
            data = json.loads((folder/"analysis.json").read_bytes())
            rows = {(r["story"],r["policy"]):calls[r["call"]] for r in data["rows"]
                    if r["cutoff"]=="any" and r["branch"]=="disagree"}
            changes = reader["changes"]
            n,a = (changes["disagree_"+k]["recent_to_bm25"] for k in ("named","any"))
            both = set(n["gains"]) & set(a["losses"])
            self.assertEqual(sorted(both),observed["groups"]["added"][m]["named_gained_latest_lost"])
            for s,h in history.items():
                first,last = h["named"]["source"],h["any"]["source"]
                self.assertNotEqual(first,last)
                for p in ("recent","bm25"):
                    selected = rows[s,p]
                    self.assertIn(last,selected)
                    self.assertEqual(len(selected),5)
                    loc = observed["cases"][s]["positions"][p]
                    self.assertEqual(loc["first"],selected.index(first)+1 if first in selected else None)
                    self.assertEqual(loc["latest"],selected.index(last)+1)
                    if s in a["losses"]:
                        self.assertEqual(first in selected,p=="bm25")
                self.assertEqual(observed["cases"][s]["readers"][m]["any"]=="gain",s in a["gains"])
                self.assertEqual(observed["cases"][s]["readers"][m]["any"]=="loss",s in a["losses"])

    def test_ungraded_is_a_separate_outcome(self):
        self.assertEqual(log_overlap.status(None,False),"ungraded")
        self.assertEqual(log_overlap.status(True,None),"ungraded")
        self.assertEqual(log_overlap.status(False,True),"gain")
        self.assertEqual(log_overlap.status(True,False),"loss")
        self.assertEqual(log_overlap.status(False,False),"miss")
        self.assertEqual(log_overlap.status(True,True),"pass")
