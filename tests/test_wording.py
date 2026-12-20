"""Freeze wording variants and keep the new graph and reader journals separate."""
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import collect
import crossread
import study
import wording
from test_collection import GraphWithFailure
from membench.trace import contains

DIGEST = "8555443091c65d47ca6289803c97bdabebdc2c88227439d673c0320d563a39c7"


class WordingTests(unittest.TestCase):
    def test_cases_and_answer_uniqueness(self):
        plan = wording.plan()
        self.assertEqual((plan["episode_sha256"], plan["word_difference_returns_value"]), (DIGEST, 0))
        self.assertEqual((plan["cases"], plan["second_text_changed"]), (240, 240))
        episodes = wording.corpus()
        for i in range(0, 240, 5):
            group = {e["variant"]: e for e in episodes[i:i+5]}
            first = group["agree"]["ops"][1]["facts"][0]["value"]
            alt = group["disagree"]["ops"][2]["facts"][0]["value"]
            self.assertNotEqual(first, alt)
            for k, e in group.items():
                text = e["ops"][2]["text"]
                self.assertTrue(text.startswith("This is my final report. "))
                self.assertEqual(contains(text, first), k == "agree")
                self.assertEqual(contains(text, alt), k != "agree")
        self.assertEqual(episodes, crossread.planned_episodes("wording"))
        self.assertNotEqual(episodes, crossread.planned_episodes("study"))
        self.assertIsNone(crossread.planned_episodes("pilot"))

    def test_export_with_failure_is_never_a_main_study(self):
        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            root = Path(td)
            reference = collect.read(collect.HERE.parent / "reports/trial/run.json")
            data = {k: collect.expected(k, reference) for k in ("main","wording")}
            self.assertEqual(data["wording"]["worker_sha256"], data["main"]["worker_sha256"])
            self.assertEqual(data["wording"]["episode_sha256"], DIGEST)
            self.assertNotEqual(data["main"]["episode_sha256"], DIGEST)
            control = GraphWithFailure(root, {("route","disagree")})
            args = Namespace(runtime=root, out=root / "collection", reports=collect.HERE.parent / "reports",
                             bundle=root, prepare=False, adopt=None, resume=False)
            with patch.object(collect, "main_service", control.service), (
                    patch.object(collect.harness, "worker", control.worker)), (
                    patch.object(collect.host, "digest", return_value=reference["runtime_sha256"])):
                collect.execute(args, "wording")
            result, _, _ = wording.analyze(root/"wording")
            self.assertEqual((result["planned"], result["completed"]), (240,239))
            self.assertEqual(result["pairs"]["missing_pair"], ["route"])
            with self.assertRaisesRegex(ValueError, "Unexpected study header"):
                study.analyze(root/"wording")
            jobs, exe = crossread.plan(root, "wording")
            self.assertEqual(exe, reference["runtime_sha256"])
            self.assertEqual(sum(len(job["occurrences"]) for job in jobs), 239 * 2 * 8)
