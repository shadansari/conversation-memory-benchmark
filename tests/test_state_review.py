"""Blind review fixtures are synthetic. No model or human scores are loaded into forms."""
import csv
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import state_review as sr
from two_reports import cases


def save_fixture_form(path, rows, task):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=sr.fields(task))
        writer.writeheader()
        writer.writerows(rows)


class StateReviewTests(unittest.TestCase):
    def test_question_inventory_has_no_outcomes_and_crosses_all_branches(self):
        data = sr.question_items(sr.corpus())
        self.assertEqual(len(data), 480)
        self.assertEqual(sum(row["links"][0]["expected"] == "second" for row in data.values()), 48)
        for row in data.values():
            self.assertEqual(set(row["content"]), set(sr.FIELDS["key"]))
            self.assertNotIn("revises", str(row["content"]))
            self.assertNotIn("expected", str(row["content"]))

    def test_review_preferences_recovered_and_assignment_protected(self):
        items = sr.question_items(cases()[:2])
        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            out = Path(td) / "trial"
            sr.export(out, "key", items)
            with self.assertRaises(FileExistsError):
                sr.export(out, "key", items)
            a, b = out / "a.csv", out / "b.csv"
            with self.assertRaisesRegex(ValueError, "Complete required_source"):
                sr.compare("key", (a, b), items)
            with self.assertRaisesRegex(ValueError, "independently"):
                sr.compare("key", (a, a), items)
            with a.open() as handle:
                rows = [dict(r, required_source="first", wording="clear") for r in csv.DictReader(handle)]
            save_fixture_form(a, rows, "key")
            second = [dict(rows[0], required_source="uncertain"), *rows[1:]]
            save_fixture_form(b, second[::-1], "key")
            stats = sr.compare("key", (a,b), items)
            self.assertEqual(stats["second"]["inspect"], [rows[0]["item"]])
            self.assertEqual(stats["agreement"]["required_source"]["agreements"], 3)
            self.assertIsNone(stats["agreement"]["wording"]["kappa"])
            # Even the same systematic changes on both completed forms must fail.
            for changed, message in [(rows[:-1], "Incomplete original"), (rows + rows[:1], "repeated"),
                                     ([dict(rows[0], question="replacement"), *rows[1:]], "Modified"),
                                     ([dict(rows[0], item="new"), *rows[1:]], "Unexpected")]:
                for path in a, b:
                    save_fixture_form(path, changed, "key")
                with self.assertRaisesRegex(ValueError, message):
                    sr.compare("key", (a,b), items)

    def test_evidence_is_collapsed_only_for_identical_text_and_links(self):
        ep = cases()[1]
        first, second = ep["ops"][1:3]
        hit = dict(text="Nela saw a cello", unit="u1", sources=[first["id"]], unmapped=0,
                   valid_at=first["at"], invalid_at=None)
        ended = dict(hit, invalid_at=second["at"])
        other = dict(hit, unit="u2", sources=[second["id"]], valid_at=second["at"])
        rows = [dict(id=q["id"]) for q in ep["ops"]]
        rows[1]["snapshot"] = [hit]
        rows[2]["snapshot"] = [ended, other]
        rows[-1]["hits"] = [other, ended]
        items = sr.evidence_items([("private_system", [(ep, rows)])])
        self.assertEqual(len(items), 3)
        linked = [row for row in items.values() if "first / Nela" in row["content"]["statements"]]
        self.assertEqual(len(linked), 2)
        seen = {v["view"] for v in items.values() for v in v["links"]}
        self.assertEqual(seen, {"initial", "initial_active", "second", "second_active", "returned",
                                "valid_only", "single_initial", "single_second"})
        for row in items.values():
            self.assertEqual(set(row["content"]), set(sr.FIELDS["evidence"]))
            for private in ["private_system", "disagree", "valid_only", "invalid_at", "u1", "u2"]:
                self.assertNotIn(private, str(row["content"]))
        rows[-1]["hits"] = []
        items = sr.evidence_items([("test", [(ep, rows)])])
        self.assertTrue(any(r["content"]["statements"] == "[no statements]" for r in items.values()))

    def test_inconsistent_evidence_pair_stays_pending(self):
        response = {"item": {"meaning":"absent", "first_source":"yes"}}
        self.assertEqual(sr.by_reviewer("evidence", response, {})["inspect"], ["item"])
        self.assertEqual(sr.blind.field("  =formula"), "'  =formula")
