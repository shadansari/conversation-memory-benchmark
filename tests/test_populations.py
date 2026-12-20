"""Completion depends on store attempts, never on reader grades."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import populations
import verify_readers


class AnalysisSets(unittest.TestCase):
    def test_availability(self):
        names = {"all","no_agreement","no_peer","no_graph"}
        records = {(s,b) for s in names-{"no_graph"} for b in populations.BRANCHES}
        records -= {("no_agreement","agree"),("no_peer","disagree")}
        self.assertEqual(populations.partition(names,records),
                         dict(complete={"all"},observed={"all","no_agreement"}))
        self.assertEqual(populations.partition({"no_peer"},records),dict(complete=set(),observed=set()))

    def test_recount_and_loss_denominators(self):
        path = ROOT/"reports/readers-study/populations.json"
        d = json.loads(path.read_text("utf-8"))
        self.assertEqual(d["disagreements"]["late"]["direct"],dict(before=46,lost=24))
        self.assertEqual(d["complete"]["branches"]["disagree"]["late"]["direct"],dict(before=45,lost=23))
        for pool,n in (("complete",47),("observed",48)):
            main = d[pool]
            self.assertEqual(len(main["cases"]),n)
            self.assertEqual(sum(v[pool]["n"] for v in d["topics"].values()),n)
            for model,tests in main["readers"].items():
                raw = verify_readers.recount(model,complete=pool=="complete")
                for p,r in raw.items():
                    record = tests["exact"]["policies"][p]
                    self.assertEqual(r["n"],n)
                    self.assertEqual(r["count"],record["pair"])
                    self.assertTrue(set(r["pairs"])<=set(main["cases"]))
                    for b in populations.CORE:
                        self.assertEqual(r[b],record[b])
                for x,table in tests.items():
                    self.assertEqual(table["pooled"]["n"],2*n)
                    for change in table["changes"].values():
                        self.assertEqual(change["n"],n)
                        self.assertEqual(change["common"],main["cases"])
            m = main["readers"]["ministral"]["exact"]["pooled"]
            self.assertEqual((m["before"],m["after"]),(n+2,50))
            self.assertEqual(m["matrix"]["pass"]["miss"]+m["matrix"]["miss"]["pass"],n-8)
