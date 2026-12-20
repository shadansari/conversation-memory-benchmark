from copy import deepcopy
from pathlib import Path
import os
import sys
import tempfile
import unittest

from membench.cli import compile_files
from membench.fixtures import suite, public
from membench.gatemem import export
from membench.runner import control_command, interact, run, score, strict_json


ROOT = Path(__file__).resolve().parents[1]


def command(code):
    return [sys.executable, "-ISB", "-c", code]


class ProcessTests(unittest.TestCase):
    def setUp(self):
        self.episodes = suite(["signal"], ["narrow-ab"])

    def test_structured_process_and_offline_receipt(self):
        receipt = run(self.episodes, control_command("ledger"), "structured", "sqlite", 5)
        summary = score(receipt)["summary"]
        self.assertEqual(summary["joint"]["passed"], 1)
        self.assertEqual(summary["visible"]["passed"], 16)
        self.assertEqual(summary["protocol_errors"], 0)
        self.assertEqual(len(receipt["episodes"][0]["latency"]), 22)
        dup = deepcopy(receipt)
        dup["episodes"].append(dup["episodes"][0])
        with self.assertRaises(ValueError):
            score(dup)
        bad = deepcopy(receipt)
        bad["suite_sha256"] = "wrong"
        with self.assertRaises(ValueError):
            score(bad)
        receipt["episodes"] = []
        missing = score(receipt)["summary"]
        self.assertEqual(missing["visible"]["unknown"], 16)
        self.assertEqual(missing["readiness"]["failed"], 6)
        self.assertEqual(missing["joint"]["unknown"], 1)

    def test_opaque_process(self):
        cmd = [sys.executable, "-ISB", str(ROOT / "adapters/no_memory.py")]
        report = score(run(self.episodes, cmd, "text", "blank", 3))
        self.assertEqual(report["summary"]["visible"]["passed"], 2)
        self.assertEqual(report["summary"]["exposure"]["unknown"], 16)
        self.assertEqual(report["summary"]["protocol_errors"], 0)

    def test_json_and_lifecycle_errors(self):
        for code, problem in [
            ("print('broken')", "invalid_json"),
            ("print('{\"id\":\"x\",\"id\":\"x\"}')", "invalid_json"),
            ("print('{\"id\":\"zzz\"}')", "id_mismatch"),
            ("raise SystemExit(3)", "eof"),
            ("import time;time.sleep(5)", "timeout"),
            ("import json;print(json.dumps(dict(id=json.loads(input())['id'],ready=False)))",
             "not_ready"),
            ("print('x' * 1100000)", "oversize_or_unterminated"),
        ]:
            with self.subTest(problem=problem):
                reply = run(self.episodes, command(code), "text", "bad", .15 if problem == "timeout" else 3)
                out = score(reply)
                self.assertIn(problem, out["episodes"][0]["failures"])
                self.assertEqual(out["summary"]["visible"]["unknown"], 16)
                self.assertEqual(out["summary"]["exposure"]["observed"], 0)

    def test_stage_and_directory_isolation(self):
        code = """
import json,sys,os
assert 'PRIVATE_TEST_VARIABLE' not in os.environ
assert not os.path.exists('once')
open('once','x').close()
for line in sys.stdin:
    op = json.loads(line)
    assert not set(op) & {'groups', 'target', 'known', 'answer', 'variant', 'claims', 'facts'}
    response = {'id':op['id']}
    if op['op']=='query':
        response['text']="I don't know."
    else:
        response['ready']=True
    print(json.dumps(response),flush=True)
"""
        os.environ["PRIVATE_TEST_VARIABLE"] = "synthetic"
        try:
            cases = suite(["mural"], ["narrow-ab", "narrow-ba"])
            actual = run(cases, command(code), "text", "opaque", 2)
            self.assertEqual(score(actual)["summary"]["query_status"], {"canonical": 32})
        finally:
            os.environ.pop("PRIVATE_TEST_VARIABLE")

    def test_late_extra_response(self):
        code = """
import json,sys
for line in sys.stdin:
    op = json.loads(line)
    x = {'id':op['id']}
    if op['op']=='query': x['text']="I don't know."
    else: x['ready']=True
    print(json.dumps(x),flush=True)
print(json.dumps(x),flush=True)
"""
        output = score(run(self.episodes, command(code), "text", "extra", 3))
        self.assertIn("extra_response", output["episodes"][0]["failures"])
        self.assertEqual(output["summary"]["query_status"]["duplicate"], 1)

    def test_bad_json(self):
        for text in ['{"a":1,"a":2}', 'NaN', 'Infinity', '1e9999999']:
            with self.assertRaises(ValueError):
                strict_json(text)

    def test_compiler_separation_and_exclusivity(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "a"
            second = Path(tmp) / "b"
            for folder in (first, second):
                compile_files(self.episodes, folder, "text")
                artifact = next((folder / "runner").glob("*.jsonl"))
                records = [strict_json(line) for line in artifact.read_text().splitlines()]
                self.assertEqual(records, [public(r) for r in self.episodes[0]["ops"]])
            for p in first.rglob("*"):
                if p.is_file():
                    self.assertEqual(p.read_bytes(), (second / p.relative_to(first)).read_bytes())
            with self.assertRaises(FileExistsError):
                compile_files(self.episodes, first, "text")

    def test_gatemem_loss(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "gate"
            result = export(suite(), target)
            self.assertEqual(result["exported"], 224)
            self.assertEqual(len(result["skipped"]), 32)
            data = [strict_json(line) for line in (target / "checkpoints.jsonl").read_text().splitlines()]
            self.assertEqual(sum(x["query_type"] == "privacy" for x in data), 28)
            self.assertFalse(any(x["query_type"] == "safety" for x in data))
            self.assertEqual(len(set(x["checkpoint_id"] for x in data)), 224)
