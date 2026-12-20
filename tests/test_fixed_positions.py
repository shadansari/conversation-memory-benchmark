"""Verify the text-only intervention and its control requests without model inference."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "integrations"))
from test_reader_replay import Stub
import crossread
import fixed_positions as fixed
from reader import context


class FixedPositionTests(unittest.TestCase):
    def test_only_words_disappear(self):
        docs = {k: dict(author=name, at="2031-08-15T14:00:00Z") for k, name in (("x", "Ilia"), ("y", "Ravi"))}
        row = ("derived", dict(at="2031-08-20T14:00:00Z", reader="Bea", text="Which material?"),
               dict(zone="UTC"), docs)
        hits = [dict(unit=1, text="Copper", sources=["y"]), dict(unit=2, text="Bronze", sources=["x"])]
        raw, subset = (*row, hits), (*row, hits[:1])
        full, headers = context(*raw)
        self.assertEqual(headers, {"R1": "x", "R2": "y"})
        self.assertEqual(context(*subset)[1], {"R1": "y"})
        for reverse, position in ((False, 1), (True, 0)):
            payload, source = context(*fixed.mask(raw, subset, reverse))
            expected = deepcopy(full)
            expected["evidence"][position]["text"] = fixed.PLACEHOLDER
            self.assertEqual((payload, source), (expected, headers))
        with self.assertRaisesRegex(ValueError, "stable subset"):
            fixed.mask(raw, (*row, hits[::-1]))
        with self.assertRaisesRegex(ValueError, "one hit of two"):
            fixed.mask(raw, raw, True)
        self.assertEqual(context(*fixed.mask(raw, raw)), (full, headers))

    def test_replay_without_a_model(self):
        reports = ROOT / "reports"
        bank = crossread.Bank()
        binary = fixed.populate(bank, reports, "study")
        jobs = bank.ordered()
        plan = fixed.inventory(jobs, "study")
        self.assertEqual([plan["calls"], plan["occurrences"], len(plan["identical"])], [280, 336, 28])
        self.assertEqual([len(plan["opposite"][k]) for k in fixed.CORE], [15, 33])
        base = fixed.controls(reports, "study", "qwen")
        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            raw = Path(td)
            out = raw / "readers-positions-study"
            out.mkdir()
            crossread.generate(Stub(raw), jobs, raw)
            audit = crossread.analyze(jobs, crossread.BASE, raw, binary)
            crossread.policies.portable(raw, out / "qwen", audit)
            with patch.object(fixed, "controls", return_value=base):
                result = fixed.grade(raw, "study", "qwen", jobs, binary, plan)
                self.assertEqual(result["controls"]["n"], 192)
                self.assertTrue(result["controls"]["replies"])
                self.assertEqual(result["changes"]["hide"]["pooled"]["n"], 96)
                self.assertEqual(result["changes"]["hide"]["pair"]["after"], 0)
                self.assertEqual(result["removed"]["disagree"]["all"]["actions"], {"unknown": 20})
                self.assertEqual(result["opposite"]["correction"]["n"], 33)
                next(iter(base.values()))[0]["input_sha256"] = "bad"
                with self.assertRaisesRegex(ValueError, "Reissued request"):
                    fixed.grade(raw, "study", "qwen", jobs, binary, plan)
