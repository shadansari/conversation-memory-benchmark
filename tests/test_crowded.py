"""Check the eight-report budget, failure prefixes and matched grades with simulated transport only."""
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import collect
import crowded
import crowded_compare
import crossread
import host
import paired_adapter
import verify_crowded
from test_collection import GraphWithFailure
from test_reader_replay import Stub


def simulate(root, missing):
    episodes = crowded.corpus()
    spec = dict(crowded.design(episodes),runtime_sha256="stub")
    dest = root/"crowded"
    raw = root/"collected"
    (raw/"episodes").mkdir(parents=True)
    server = GraphWithFailure(raw,missing,at=8)
    with patch.object(collect,"main_service",server.service), patch.object(collect.harness,"worker",server.worker), (
            patch.object(collect.host,"digest",return_value="stub")):
        collect.collect(Namespace(runtime=root),"crowded",raw,spec,episodes,0,1)
    collect.export(raw,dest,"crowded",episodes,spec,None)
    return crowded.analyze(dest)


def read(root):
    jobs, executable = crossread.plan(root,"crowded")
    folder = root/"readers-crowded"
    folder.mkdir()
    for k, model in crossread.MODELS.items():
        raw = root/k
        raw.mkdir()
        with patch.object(host,"MODEL",model):
            crossread.generate(Stub(raw),jobs,raw)
        stats = crossread.analyze(jobs,model,raw,executable)
        crossread.policies.portable(raw,folder/k,stats)
    return jobs


class DepthTests(unittest.TestCase):
    def test_filter_can_leave_a_different_match_below_the_budget(self):
        for field in ("literal","label"):
            ranks = {p:{"earlier":{field:r}} for p,r in (("returned",1),("valid_first",2),("valid_only",2))}
            rows = [dict(story="two-links",named=dict(target="earlier",ranks=ranks))]
            first = crowded.transitions(rows,"named","valid_only",1,field)
            self.assertEqual(first["loss"],first["lower_copy"])
            self.assertEqual((first["lower_copy"],first["removed"],first["displaced"]),(["two-links"],[],[]))
            self.assertEqual(crowded.transitions(rows,"named","valid_first",1,field)["displaced"],["two-links"])
            self.assertEqual(crowded.transitions(rows,"named","valid_only",5,field)["both"],["two-links"])
            ranks["valid_only"]["earlier"][field]=3
            with self.assertRaisesRegex(ValueError,"prefix"):
                crowded.transitions(rows,"named","valid_only",1,field)

    def test_export_after_completed_collection_checks_original_journal(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            simulate(root,set())
            raw = root/"collected"
            spec = dict(crowded.design(crowded.corpus()),runtime_sha256="stub")
            def export(path):
                collect.export(raw,root/path,"crowded",crowded.corpus(),spec,None)
            export("copy")
            for entry in (root/"crowded").iterdir():
                self.assertEqual(entry.read_bytes(),(root/"copy"/entry.name).read_bytes())
            data = raw/"accepted"/"calls.jsonl"
            data.write_bytes(data.read_bytes()+b'{}\n')
            with self.assertRaisesRegex(ValueError,"differs"):
                export("unused")
            self.assertFalse((root/"unused").exists())
            self.assertTrue(data.read_bytes().endswith(b'{}\n'))

    def test_untruncated_and_displaced(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            missed = {("raceflag","disagree"),("glaze","correction")}
            stats,packets,calls = simulate(root,missed)
            self.assertEqual((stats["planned"],stats["completed"],stats["reader_calls"]),(64,62,248))
            self.assertEqual(stats["primary"]["missing"],["raceflag"])
            self.assertEqual(len(calls),62*12)
            self.assertEqual(stats["resources"]["total"]["n"],len(calls)+16)
            self.assertTrue(all(r["details"]["write"] == 8 for r in stats["failed"]))
            self.assertEqual(crowded.check_policies(packets,crowded.bridge.selectors),124)
            a = stats["primary"]
            self.assertEqual((a["n"],a["before"],a["after"]),(15,15,12))
            self.assertEqual((a["loss"],a["removed"]),(a["displaced"],[]))
            depth = stats["branches"]["disagree"]["named"]["retrieval"]
            self.assertEqual(depth["valid_first"]["10"]["literal"]["loss"],[])
            self.assertEqual(depth["valid_only"]["10"]["literal"]["removed"],a["loss"])
            jobs = read(root)
            self.assertEqual(sum(len(j["occurrences"]) for j in jobs),62*12)
            result = crowded_compare.build(root)
            public = paired_adapter.schedule(task=paired_adapter.CROWDED)
            paired_adapter.export(public,"text",root/"export",paired_adapter.CROWDED)
            check = verify_crowded.public_schedule(root/"export"/"runner")
            displayed,recount = verify_crowded.graph_inputs(check,root/"crowded")
            self.assertEqual(recount["missing"],["raceflag"])
            self.assertEqual(set(recount["returned"])-set(recount["valid_first"]),set(a["loss"]))
            for model,reader in result["readers"].items():
                fresh=verify_crowded.answers(check,displayed,root/"readers-crowded"/model)
                self.assertEqual(fresh,{p:{g:x["passed"] for g,x in v.items()}
                                        for p,v in reader["views"].items()})
            self.assertEqual(result["limits"]["full"]["all"]["ceiling"],14)
            self.assertEqual(result["limits"]["full"]["pair"]["missing"],["glaze","raceflag"])
            for reader in result["readers"].values():
                self.assertEqual(reader["views"]["full"]["all"]["passed"],[])
                self.assertEqual(reader["vs_returned"]["valid_first"]["pair"]["n"],14)
                self.assertEqual(reader["compared_to_first_qwen"]["response"],0)
