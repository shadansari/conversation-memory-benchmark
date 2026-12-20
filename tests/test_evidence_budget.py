"""Check the two-target bound against exhaustive selection on tiny fictional rankings."""
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "integrations"))
import evidence_budget as budget


class CoverageTests(unittest.TestCase):
    def test_optimal_and_actual_prefixes(self):
        # Bits mark which of two reports the hit covers. A fourth mask covers neither.
        for masks in product(range(4), repeat=4):
            a, b = ([j for j, mask in enumerate(masks, 1) if mask & bit] for bit in (1, 2))
            actual = budget.cover_sets(a, b)
            best = prefix = None
            for k in range(1, 5):
                if best is None and any(self.covers(c) for c in combinations(masks, k)):
                    best = k
                if prefix is None and self.covers(masks[:k]):
                    prefix = k
            self.assertEqual((actual["minimum"], actual["prefix"]), (best, prefix), masks)

    @staticmethod
    def covers(masks):
        return all(any(m & bit for m in masks) for bit in (1, 2))

    def test_last_common_hit_lost_while_both_individual_targets_remain(self):
        raw = budget.cover_sets([1, 7], [3, 7])
        both = budget.cover_sets([1], [3])
        one = budget.cover_sets([1], [])
        self.assertEqual(budget.category(raw, raw, 1), "order")
        self.assertEqual(budget.category(raw, both, 1), "removed")
        self.assertEqual(budget.category(raw, both, 2), "order")
        self.assertEqual(budget.category(raw, both, 5), "both")
        self.assertEqual(budget.category(both, one, 1), "budget")
        self.assertEqual(budget.category(both, one, 5), "removed")
        self.assertEqual(budget.category(one, one, 5), "absent")

    def test_exchange_and_label_only_cover(self):
        reports = [dict(id=k, facts=[dict(value=v)]) for k, v in [("a", "tulip"), ("b", "fern")]]
        hits = [dict(invalid_at="2031-08-17", text="One tulip.", sources=["a"]),
                dict(invalid_at=None, text="One fern.", sources=["b"]),
                dict(invalid_at=None, text="A flower and a fern.", sources=["a", "b"])]
        row = dict(story="greenhouse", **budget.inspect(hits, reports))
        self.assertEqual(budget.summarize([row], "literal")["two_needed"], ["greenhouse"])
        self.assertEqual(budget.summarize([row], "label")["one_would_suffice"], ["greenhouse"])
        self.assertEqual(row["label"]["returned"]["shared"], 3)
        self.assertEqual(row["literal"]["valid_only"]["named"], None)
        self.assertEqual(row["label"]["valid_only"]["named"], 2)
        self.assertEqual(row["literal"]["valid_first"]["prefix"], 3)

    def test_empty_search_is_observed(self):
        reports = [dict(id=k, facts=[dict(value=k)]) for k in ("birch", "cedar")]
        row = dict(story="trees", **budget.inspect([], reports))
        for screen in budget.SCREENS:
            counts = budget.summarize([row], screen)
            self.assertEqual(counts["available"], 1)
            self.assertEqual(counts["ranks"]["returned"]["5"]["absent"], 1)
            self.assertEqual(counts["exchange"], [])
