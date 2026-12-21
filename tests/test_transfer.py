"""Run the second-store protocol on a simulated fact worker and reader transport."""
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"integrations"))
import collect
import crossread
import harness
import transfer
import transfer_compare
from test_collection import GraphWithFailure


class PlainFacts(GraphWithFailure):
    def send(self, op):
        record = super().send(op)
        for k in ("snapshot","hits"):
            if k in record:
                # A store with no graph timestamps or persistent edge identifiers.
                record[k] = [{p:hit[p] for p in ("kind","text","sources","unmapped")}
                             for hit in record[k]]
        return record


class TransferTests(unittest.TestCase):
    def test_source_choice_and_three_presentations(self):
        episode = next(ep for ep in transfer.corpus() if ep["variant"] == "disagree")
        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            out = Path(td)
            store = PlainFacts(out,set())
            harness.walk(Namespace(out=out,smoke=False),"hindsight",episode,store.model,store.send)
            entries = transfer.load_records(out,"hindsight")
            calls = transfer.load_records(out,"calls")
            packets, used = transfer.replay_engine("hindsight",entries,[episode],calls)
            self.assertEqual(len(used),6)
            checks = transfer.inspect(episode,entries)
            self.assertTrue(checks["early"]["linked_full"])
            self.assertTrue(checks["early"]["views"]["returned"]["second"])
            self.assertFalse(checks["early"]["views"]["received"]["second"])
            self.assertTrue(checks["late"]["views"]["received"]["second"])
            bank = crossread.Bank()
            transfer.populate(bank,packets,calls,crossread.reference)
            self.assertEqual(sum(len(j["occurrences"]) for j in bank.ordered()),6)
            entries[-1]["hits"][0]["invalid_at"] = None
            with self.assertRaisesRegex(ValueError,"schema"):
                transfer.inspect(episode,entries)

    def test_transfer_collection_preserves_a_failed_write(self):
        plan = transfer.corpus()[:10]
        with TemporaryDirectory() as td, redirect_stdout(StringIO()), patch.object(transfer,"corpus",return_value=plan):
            root = Path(td)
            (root/"episodes").mkdir()
            broken = {(plan[0]["name"], "agree")}
            control = PlainFacts(root,broken)
            args = Namespace(runtime=root)
            config = dict(transfer.design(plan), runtime_sha256="stub")
            with patch.object(collect, "main_service", control.service), (
                    patch.object(collect.harness, "worker", control.worker)), (
                    patch.object(collect.host, "digest", return_value="stub")):
                collect.collect(args, "transfer", root, config, plan, 0, 1)
            self.assertEqual(collect.prefix(root,plan,"hindsight"),(10,1))
            collect.export(root,root/"transfer","transfer",plan,config,None)
            result, _, _ = transfer.analyze(root/"transfer")
            self.assertEqual((result["planned"],result["completed"],result["calls"]),(10,9,54))
            self.assertEqual(result["inputs"]["collection"]["original_calls"],56)
            self.assertEqual(result["failed"][0]["branch"],"agree")
            jobs, _ = crossread.plan(root,"transfer")
            self.assertEqual(sum(len(j["occurrences"]) for j in jobs),9*2*3)

    def test_intersections_and_ungraded_cells(self):
        a = {"one":True,"two":False,"three":None,"four":True}
        b = {"one":False,"two":True,"three":True,"five":False}
        transitions = transfer_compare.changes(a,b)
        self.assertEqual(transitions["n"],3)
        self.assertEqual(transitions["gains"],["two"])
        self.assertEqual(transitions["losses"],["one"])
        self.assertEqual(transitions["matrix"]["unresolved"]["pass"],1)
        self.assertEqual(transitions["left_only"],["four"])
        self.assertEqual(transitions["right_only"],["five"])

    def test_late_pair_still_observed_if_an_unrelated_write_fails(self):
        plan = transfer.corpus()[:10]
        original, second = {}, {}
        for ep in plan:
            for time in ("early","late"):
                for p in ("returned","received","linked","full"):
                    key = ep["name"], ep["variant"], time, p
                    row = dict(original=True, visible=True, original_proof=True, proof=True,
                               original_reply="same", response="same", prompt="input", cited=True)
                    if p != "linked":
                        original[key] = row
                    if p != "full" and not (ep["name"] == plan[0]["name"] and ep["variant"] == "agree"):
                        second[key] = row
        data = transfer_compare.summaries(plan,original,second)
        comp = data["across"]["returned"]
        self.assertEqual(comp["pair"]["n"],2)
        self.assertEqual(comp["pair_complete"]["n"],1)
        self.assertEqual(comp["early_agree"]["n"],1)
        self.assertEqual(comp["early_correction"]["n"],2)
        self.assertEqual(comp["late"]["n"],1)
        self.assertEqual(comp["all"]["left_only"],[plan[0]["name"]])
        self.assertEqual(data["matched_inputs"]["full_vs_linked"]["common"],18)
