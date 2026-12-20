"""Regression checks for missingness, repeated prompts and joint grades."""
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import reader_audit as audit


class AuditTests(unittest.TestCase):
    def test_structural_violations(self):
        claim = dict(value="tin", sources=["a"], speaker="")
        def label(action, claims):
            return audit.format_status({"reply": dict(action=action, claims=claims)})
        self.assertEqual(label("answer", []), "empty_answer")
        self.assertEqual(label("unknown", [claim]), "unknown_with_claims")
        self.assertEqual(label("clarify", [claim]), "clarify_with_claims")
        self.assertEqual(label("answer", [dict(claim, value="  ")]), "blank_value")
        self.assertEqual(label("answer", [dict(claim, sources=["a", "a"])]), "duplicate_source")
        self.assertEqual(label("answer", [claim]), "scored")
        self.assertEqual(label("clarify", []), "scored")
        self.assertEqual(audit.format_status({"error": "limit"}), "unparseable")

    def test_all_outcome_pairs_and_bounds(self):
        table = audit.paired(product([False, True, None], repeat=2))
        self.assertEqual((table["n"], table["scoreable"], table["delta_range"]), (9, 4, [-3, 3]))
        self.assertTrue(all(v == 1 for column in table["matrix"].values() for v in column.values()))
        restored = audit.paired([(None, True)] * 10 + [(None, False)] * 2)
        self.assertEqual((restored["scoreable"], restored["delta"], restored["delta_range"]),
                         (0, 10, [-2, 10]))
        self.assertEqual(restored["matrix"]["miss"]["pass"], 0)

    def test_do_not_silently_lose_one_arm(self):
        row = dict(id="x", policy="a", visible=True)
        for rows in ([row], [row, row], [dict(row, policy="c")]):
            with self.assertRaises(ValueError):
                audit.matched_change(rows, ("a", "b"))

    def test_scheduled_pairs_and_five_branch_intersection(self):
        rows = []
        for s, b, p in product(["a", "b", "c"], audit.BRANCHES, audit.POLICIES):
            if (s, b) in {("a", "agree"), ("b", "correction")}:
                continue
            visible = None if (s, b, p) == ("c", "disagree", "valid_only") else True
            proof = False if (s, b, p) == ("a", "disagree", "returned") else visible
            rows.append(dict(story=s, branch=b, policy=p, cutoff="late", visible=visible, proof=proof))
        result = audit.group_late(rows, ["a", "b", "c", "d"], audit.BRANCHES)
        self.assertEqual((result["scheduled"], result["paired"], result["complete"]), (4, ["a", "c"], ["c"]))
        paired = result["policies"]["valid_only"]["core"]
        self.assertEqual((paired["pass_count"], paired["unresolved"]), (1, ["c"]))
        self.assertEqual(paired["vs_returned"]["matrix"]["miss"]["pass"], 1)
        self.assertEqual(paired["vs_returned"]["matrix"]["pass"]["unresolved"], 1)
        self.assertEqual(result["policies"]["returned"]["core_on_complete"]["pass_count"], 1)
        with self.assertRaises(ValueError):
            audit.group_late(rows + rows[:1], ["a", "b", "c"], audit.BRANCHES)

    def test_one_definite_miss_precludes_joint_pass(self):
        unresolved = dict(visible=None, proof=None)
        self.assertIs(audit.joint_grade([unresolved, dict(visible=True, proof=False)]), False)
        self.assertIsNone(audit.joint_grade([unresolved, dict(visible=True, proof=True)]))
        self.assertIs(audit.joint_grade([dict(visible=False, proof=True)]), False)
