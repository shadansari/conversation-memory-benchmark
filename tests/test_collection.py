"""Recovery tests use invented files and a simulated transport, never a model server."""
from argparse import Namespace
from contextlib import contextmanager, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import collect
import attempts
import attribution
import crossread
import study
import writer_check
from test_reader_replay import Stub
from membench.fixtures import canonical


class GraphWithFailure:
    """Emit one synthetic edge per message, with chosen failed writes."""
    def __init__(self, root, broken, at=2):
        self.model = Stub(root)
        self.broken = broken
        self.at = at
        self.worker_opens = 0

    @contextmanager
    def service(self, *_):
        yield self.model, {"model": crossread.BASE}

    @contextmanager
    def worker(self, *_):
        self.worker_opens += 1
        yield self.send

    def send(self, op):
        if "target" in op or "facts" in op:
            raise ValueError("Leaked labels")
        r = dict(id=op["id"])
        if op["op"] == "reset":
            self.sources, self.hits = [], []
            return dict(r,ready=True)
        if op["op"] == "put":
            self.model.complete({"messages": [], "max_tokens": 32})
            item = tuple(self.model.phase.split("/")[1:3])
            if item in self.broken and len(self.sources)+1 == self.at:
                raise RuntimeError("Worker failed (JSONDecodeError). Inspect graphiti.log")
            self.sources.append(op["id"])
            if self.hits:
                self.hits[0]["invalid_at"] = op["at"]
            self.hits.append(dict(unit=str(len(self.hits)), kind="test", text=op["author"] + " " + op["text"],
                                  valid_at=op["at"], invalid_at=None, expired_at=None,
                                  sources=[op["id"]], unmapped=0))
            return dict(r,snapshot=self.hits)
        return dict(r,scope=self.sources,hits=self.hits)


class CollectionTests(unittest.TestCase):
    def test_exhausted_write_and_complete_denominators(self):
        episodes = attribution.corpus()
        spec = dict(study.design(episodes), runtime_sha256="stub")
        missing = {(episodes[1]["name"], "agree"), (episodes[5]["name"], "disagree")}
        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            root = Path(td)
            (root/"episodes").mkdir()
            control = GraphWithFailure(root, missing)
            args = Namespace(runtime=root)
            with patch.object(collect, "main_service", control.service), (
                    patch.object(collect.harness, "worker", control.worker)), (
                    patch.object(collect.host, "digest", return_value="stub")):
                collect.collect(args,"main",root,spec,episodes,0,1)
            self.assertEqual(control.worker_opens,14)
            self.assertEqual(collect.prefix(root,episodes),(240,1))
            collect.export(root,root/"study","main",episodes,spec,None)
            output,packets,calls = study.analyze(root/"study")
            self.assertEqual((output["completed"], output["planned"]), (238,240))
            self.assertEqual(output["pairs"]["complete"],46)
            self.assertEqual(output["pairs"]["paired"],47)
            self.assertEqual(output["pairs"]["strict"].get("both"),47)
            self.assertEqual(output["pairs"]["strict_complete"].get("both"),46)
            self.assertEqual(output["branches"]["disagree"]["late"]["loss_bounds"], [47,48])
            self.assertEqual(len(calls),238*6)
            self.assertEqual(output["inputs"]["collection"]["original_calls"],238*6+4)
            joblist, runtime = crossread.plan(root,"study")
            model_dir = root/"reader"
            model_dir.mkdir()
            crossread.generate(Stub(model_dir),joblist,model_dir)
            readings = crossread.analyze(joblist,crossread.BASE,model_dir,runtime,episodes)
            summary = readings["sections"]["matched"]
            self.assertEqual(len(summary["complete"]),46)
            self.assertEqual(len(summary["paired"]),47)
            self.assertEqual(len(summary["missing_presentations"]),4)
            self.assertEqual(readings["occurrences"],238*16)
            self.assertEqual(summary["joint"]["valid_only"]["n"],48)
            self.assertEqual(summary["joint"]["valid_only"]["complete_n"],46)
            ledger = deepcopy(output["inputs"])
            ledger["collection"]["failures"][0]["branch"] = "not_a_branch"
            with self.assertRaisesRegex(ValueError,"Wrong failed graph"):
                attempts.observed(ledger,episodes,calls)
            ledger = deepcopy(output["inputs"])
            ledger["collection"]["failures"].pop()
            with self.assertRaisesRegex(ValueError,"Unaccounted attempts"):
                attempts.observed(ledger,episodes,calls)
            sample = [writer_check.diagnostics(e,r) for e,r in packets]
            cross = writer_check.compare(sample,sample[:-1],episodes)
            self.assertEqual(sum(x["n"] for x in cross.values()),237)
            self.assertEqual(sum(len(x["missing_primary"]) for x in cross.values()),2)
            self.assertEqual(sum(len(x["missing_second"]) for x in cross.values()),3)

    def test_split_and_adopt_refuses_answered_partial_episode(self):
        episodes = attribution.corpus()[:4]
        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            work = Path(td)
            initial, new = work/"first",work/"new"
            initial.mkdir()
            (new/"episodes").mkdir(parents=True)
            failed = episodes[2]
            (initial/failed["family"]).mkdir()
            (initial/failed["family"]/"graphiti.log").write_text("JSONDecodeError")
            (initial/"run.json").write_text(canonical({"model":"same"}))
            fake = GraphWithFailure(initial,{(failed["name"],failed["variant"])}, at=1)
            with self.assertRaisesRegex(RuntimeError,"JSONDecodeError"):
                for e in episodes:
                    collect.harness.walk(Namespace(out=initial,smoke=False),"graphiti",e,fake.model,fake.send)
            collect.adopt(initial,new,{"model":"same"},episodes,"JSONDecodeError")
            self.assertEqual(collect.prefix(new,episodes),(3,1))
            failed_ops, trace, why, session = collect.retrieve(failed,2,collect.unit(new,2))
            self.assertEqual((len(failed_ops),len(trace),why,session),(1,1,"JSONDecodeError",1))
            with self.assertRaisesRegex(ValueError,"outside the recorded model write"):
                attempts.check_failure(failed,failed_ops,[dict(trace[0],phase="other")],why)
            with self.assertRaisesRegex(ValueError,"Unrecognized"):
                attempts.check_failure(failed,failed_ops,trace,"PermissionError")
            with self.assertRaisesRegex(ValueError,"Partial attempt has answers"):
                attempts.split_initial(episodes,collect.load_records(initial,"graphiti")[:4],fake.model.calls,why)

    def test_writer_only_validation(self):
        episodes = writer_check.schedule("repeat")
        spec = dict(writer_check.design("repeat"),runtime_sha256="stub")
        missing = {(episodes[1]["name"],"correction")}
        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            root = Path(td)
            (root/"episodes").mkdir()
            args = Namespace(runtime=root,alt_dir=root)
            service = GraphWithFailure(root,missing)
            with patch.object(writer_check,"launch",service.service), (
                    patch.object(collect.harness,"worker",service.worker)), (
                    patch.object(collect.host,"digest",return_value="stub")):
                collect.collect(args,"repeat",root,spec,episodes,0,1)
            packets = [(e,collect.retrieve(e,i,collect.unit(root,i))[0]) for i,e in enumerate(episodes)
                       if (e["name"],e["variant"]) not in missing]
            comparison = [writer_check.diagnostics(e,r) for e,r in packets]
            collect.export(root,root/"target","repeat",episodes,spec,comparison)
            trial,_,_ = writer_check.analyze(root/"target")
            self.assertEqual(trial["planned"],24)
            self.assertEqual(trial["completed"],23)
            self.assertEqual(trial["summary"]["paired"],11)
            self.assertEqual(len(trial["failed"]),1)
