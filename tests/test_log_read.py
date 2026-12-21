"""Exercise raw-message selection with public strings, labels and simulated replies only."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import crossread
import host
import log_read
import paired_adapter
import verify_crowded
from test_reader_replay import Stub
import test_crowded


def setup(root):
    (root/"trial").mkdir()
    (root/"trial"/"analysis.json").write_text(json.dumps(dict(inputs=dict(runtime_sha256="stub"))))
    (root/"log-search.json").write_bytes((ROOT/"reports"/"log-search.json").read_bytes())


class LogReaders(unittest.TestCase):
    def test_which_sources_are_actually_displayed(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            setup(root)
            jobs,binary = crossread.plan(root,"log")
            self.assertEqual(binary,"stub")
            plan = log_read.plan_digest(jobs)
            self.assertEqual(plan["presentations"],384)
            self.assertEqual(plan["requests"],382)
            self.assertEqual(plan["plan_sha256"],"2b15f65cde1acc4c048bced47ad22161aaa1a3ae2387d385d4d3d9b5ba7b4865")
            for job in jobs:
                rendered,labels = log_read.context(*job["args"])
                self.assertEqual(list(labels.values()), job["headers"])
                times = [r["received"] for r in rendered["reports"]]
                self.assertEqual(times,sorted(times))
                self.assertEqual([r["text"] for r in rendered["evidence"]],
                                 [job["docs"][k]["text"] for k in job["headers"]])
                for use in job["occurrences"]:
                    self.assertEqual(len(times),8 if use["policy"]=="full" else 5)
                    if use["policy"]=="recent":
                        self.assertEqual(job["headers"],list(job["docs"])[-5:])
                    else:
                        self.assertIn(job["gold"]["claims"][0]["proofs"][0][0],job["headers"])
            (root/"log-search.json").write_text("{}")
            with self.assertRaisesRegex(ValueError,"record changed"):
                crossread.plan(root,"log")

    def test_do_not_drop_a_log_when_the_graph_fails(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            setup(root)
            test_crowded.simulate(root,{("raceflag","disagree")})
            test_crowded.read(root)
            jobs,binary = crossread.plan(root,"log")
            (root/"readers-log").mkdir()
            for name,model in crossread.MODELS.items():
                raw = root/("log-"+name)
                raw.mkdir()
                with patch.object(host,"MODEL",model):
                    crossread.generate(Stub(raw),jobs,raw)
                stats = crossread.analyze(jobs,model,raw,binary)
                crossread.policies.portable(raw,root/"readers-log"/name,stats)
            data = log_read.build(root)
            self.assertEqual(data["limits"]["recent"]["goals"]["ceiling"],4)
            self.assertEqual(data["limits"]["bm25"]["all"]["ceiling"],16)
            public = paired_adapter.schedule(task=paired_adapter.CROWDED)
            paired_adapter.export(public,"text",root/"export",paired_adapter.CROWDED)
            schedule = verify_crowded.public_schedule(root/"export"/"runner")
            selected,_ = verify_crowded.log_inputs(schedule)
            for model,reader in data["readers"].items():
                actual = verify_crowded.answers(schedule,selected,root/"readers-log"/model)
                self.assertEqual(actual,{p:{g:x[p]["passed"] for g,x in reader["views"].items()}
                                         for p in log_read.VIEWS})
                self.assertEqual(reader["graphs"]["repeat"],
                    {"n":126,"withheld":2,"response":0,"proof":0,"visible":0})
                comparison = reader["graphs"]["to_bm25"]["returned"]["goals"]
                self.assertEqual(comparison["right_only"],["raceflag"])
                self.assertEqual(comparison["n"],15)
                self.assertEqual(reader["changes"]["goals"]["recent_to_bm25"]["n"],16)
                self.assertEqual(reader["views"]["goals"]["bm25"]["passed"],[])
