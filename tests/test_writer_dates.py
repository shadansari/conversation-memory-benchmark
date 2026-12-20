"""Separate a message's date from the event it describes."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "integrations"))
import writer_dates as audit


class DateTests(unittest.TestCase):
    def test_end_before_first_receipt_with_intact_history(self):
        docs = [dict(at="2031-08-15T14:00:00Z", facts=[dict(event="2031-08-04")]),
                dict(at="2031-08-17T14:00:00Z", facts=[dict(event="2031-08-11")])]
        before = audit.iso("2031-08-17T00:00:00Z")
        first = dict(valid_at="2031-08-04T00:00:00Z", invalid_at=None, text="bronze", sources=["1"],
                     unit="a", unmapped=0, kind="statement")
        new = dict(first, invalid_at="2031-08-11T00:00:00Z")
        result = audit.interval(first, new, docs, before)
        self.assertTrue(result["events"] and result["before_both"] and result["same_except_end"])
        self.assertFalse(audit.interval(None, new, docs, before)["same_except_end"])
        self.assertFalse(audit.interval(first, dict(new, text="copper"), docs, before)["same_except_end"])
        self.assertFalse(audit.interval(first, dict(new, sources=["2"]), docs, before)["same_except_end"])
        later = audit.interval(first, dict(new, invalid_at=docs[1]["at"]), docs, before)
        self.assertTrue(later["same_except_end"])
        self.assertFalse(later["events"] or later["before_both"])

    def test_aggregation_preserves_missing_and_unsupported(self):
        def entry(pair):
            return {("flag", branch): dict(initial_late=value is not None, loss_late=value is True)
                    for branch, value in zip(audit.PEERS, pair, strict=True)}
        a, b = entry([True, False]), entry([False, True])
        table = audit.shifts(a, b, {"flag", "missing"}, True)
        self.assertEqual(table["excluded"], ["missing"])
        self.assertEqual(table["margins"], [1, 0, 0, 1])
        self.assertEqual((table["stories"], table["questions"]), (1, 2))
        self.assertEqual(table["to_other"], ["flag"])
        self.assertEqual(audit.shifts(b, a, {"flag"}, True)["to_same"], ["flag"])
        c = entry([None, True])
        self.assertEqual(audit.shifts(a, c, {"flag"}, True)["n"], 0)
        self.assertEqual(audit.shifts(a, c, {"flag"}, False)["n"], 1)
