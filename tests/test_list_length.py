"""The position of an ended note and how far the reader sees are separate choices."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import crossread
import depth_read
import host
import list_length
import paired_adapter as pa
import verify_crowded as independent
from test_reader_replay import Stub


class LengthTests(unittest.TestCase):
    def test_no_active_no_ended_and_different_budgets(self):
        names = ["Lee","Sam","Jay"]
        reset = dict(op="reset",id="root",protocol="membench/0.1",zone="UTC",default_readers=names,
                     principals={a:"member" for a in names},policy="All members may read every report.")
        ep = dict(name="example",variant="disagree",ops=[reset])
        docs = {"a":dict(at="2031-02-02",author="Lee"),"b":dict(at="2031-02-03",author="Sam")}
        q = dict(op="query",id="abc",reader="Jay",text="What did Lee say?",at="2031-02-04")
        key = {"claims":[dict(value="pink",proofs=[["a"]])]}
        live = dict(text="gold",sources=["b"],invalid_at=None)
        ended = dict(text="pink",sources=["a"],invalid_at="2031-02-03")
        for hits,identical in (([],10),([live],10),([ended],0),([ended,live],1),([ended,live,live],2)):
            row = list_length.inspect(ep,q,dict(hits=hits),docs,key)
            self.assertEqual(sum(r["equal"] for r in row["curve"].values()),identical)
        self.assertFalse(row["curve"]["2"]["valid_first"]["word"])
        self.assertTrue(row["curve"]["3"]["valid_first"]["word"])
        self.assertFalse(row["curve"]["3"]["valid_only"]["word"])

    def test_fixed_lists_and_call_plan(self):
        root = ROOT/"reports"
        curve = list_length.build(root)
        for key,expected in (("study",24),("crowded",128)):
            self.assertEqual(curve[key]["all"]["counts"]["5"]["equal"],expected)
        named = curve["crowded"]["disagree"]["named"]["counts"]
        self.assertEqual([named[str(k)]["valid_first"]["word"] for k in range(1,11)],
                         [2,4,5,6,6,6,9,14,16,16])
        jobs,_ = crossread.plan(root,"depth")
        plan = depth_read.inventory(root,jobs)
        self.assertEqual(plan["sha256"],"049e55dd21a53bf84611df4f3b4d6562a5bf14daa7e9ec22c7ba8c239028ee14")
        self.assertEqual((plan["calls"],plan["occurrences"],plan["relabeled"]),(479,512,128))
        self.assertEqual(set(plan["displaced"])-set(plan["missing_label"]),{"raceflag"})

    def test_new_calls_match_old_requests_and_full_support(self):
        reports = ROOT/"reports"
        jobs,binary = crossread.plan(reports,"depth")
        plan = depth_read.inventory(reports,jobs)
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            (root/"crowded").symlink_to(reports/"crowded",target_is_directory=True)
            for phase in ("depth","crowded"):
                folder = root/("readers-"+phase)
                folder.mkdir()
                prompts,_ = crossread.plan(reports,phase)
                for name,model in crossread.MODELS.items():
                    raw = root/(name+phase)
                    raw.mkdir()
                    with patch.object(host,"MODEL",model):
                        crossread.generate(Stub(raw),prompts,raw)
                    stats = crossread.analyze(prompts,model,raw,binary)
                    crossread.policies.portable(raw,folder/name,stats)
            output = depth_read.build(root,jobs,binary,plan)
            dest = root/"public"
            pa.export(pa.schedule(task=pa.CROWDED),"text",dest,pa.CROWDED)
            schedule = independent.public_schedule(dest/"runner")
            selected,subsets = independent.graph_inputs(schedule,root/"crowded",depth=True)
            self.assertEqual(subsets,{k:plan[k] for k in ("displaced","missing_label")})
            for name,data in output["readers"].items():
                counted = independent.answers(schedule,selected,root/"readers-depth"/name,subsets)
                self.assertEqual(counted,{p:{g:row[p]["passed"] for g,row in data["views"].items()}
                                          for p in depth_read.VIEWS})
                for p in ("five","returned"):
                    self.assertEqual(data["controls"][p],dict(n=128,grade=[],response=[]))
                self.assertEqual(data["changes"]["displaced"]["five_to_all_first"]["n"],10)
            self.assertEqual(output["limits"]["five"]["disagree_named"]["ceiling"],7)
            self.assertEqual(output["limits"]["all_first"]["disagree_named"]["ceiling"],16)
