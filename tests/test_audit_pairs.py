"""Sensitivity to duplicates, rank cutoffs, source proof and visible sender identity."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import audit_pairs as a
from test_reader_replay import fake_primary
from unittest.mock import patch


class AuditTests(unittest.TestCase):
    def test_same_hit_and_all_required_claims(self):
        claims = [dict(value="peat", proofs=[["a"]]), dict(value="lime", proofs=[["b"],["c"]])]
        data = [dict(text="peat",sources=["a"]),dict(text="lime",sources=["w"]),
                dict(text="vivid",sources=["b"])]
        self.assertFalse(a.covered(claims, data))
        self.assertTrue(a.covered(claims, data + [dict(text="lime",sources=["c"])]))
        with self.assertRaisesRegex(ValueError, "answerable"):
            a.covered([],data)

    def test_key_free_selectors(self):
        items = a.attribution.corpus()
        table = a.identifiability(items)
        self.assertEqual(table["sender_only"], 48)
        self.assertEqual(table["day_only"], 48)
        self.assertEqual(table["rules"]["first"]["paired"], 0)
        self.assertEqual(table["rules"]["last"]["late"], dict(n=240, link=48, value=96))
        self.assertEqual(table["rules"]["name"]["all_late"], 0)
        self.assertEqual(table["rules"]["name_day"]["all_late"], 48)
        item = next(e for e in items if e["variant"] == "disagree")
        item["ops"][2]["text"] += " Actually, yes."
        with self.assertRaisesRegex(ValueError, "Uncontrolled fork"):
            a.identifiability(items)

    def test_collapse_matches_on_both_requests(self):
        with patch.object(a.contrasts, "audit", return_value=fake_primary()):
            job = a.contrasts.plan(None)[1][0]
        row = dict(kind=job["kind"], id=job["op"]["id"], group=job["group"], story="a", control=True,
                   filtered=True, verdict="both_pass", lost_direct_literals=[])
        tab = a.distinct([job,job], [row,row])["prefix/early"]
        self.assertEqual(tab["scheduled"]["n"],2)
        self.assertEqual(tab["distinct"]["n"],1)
        changed = dict(row, filtered=False, verdict="loss")
        with self.assertRaisesRegex(ValueError,"conflicting"):
            a.distinct([job,job], [row,changed])
        another = deepcopy(job)
        another["arms"]["filtered"] = ({},[])
        tab = a.distinct([job,another], [row,changed])["prefix/early"]
        self.assertEqual(tab["distinct"]["n"],2)
        self.assertEqual(tab["distinct"]["loss"],1)

    def test_depth_monotonic_and_bounded(self):
        _, _, engines = fake_primary()
        for _, records in engines["graphiti"]:
            for row in records:
                for hit in row.get("hits", []):
                    hit["unmapped"] = 0
        sample = a.depth_profile(engines["graphiti"], True, "development")
        for block in sample["by_arm"].values():
            for row in block.values():
                counts = [row["coverage"][str(k)] for k in a.DEPTHS]
                self.assertEqual(counts, sorted(counts))
                self.assertLessEqual(counts[-1], row["n"])
