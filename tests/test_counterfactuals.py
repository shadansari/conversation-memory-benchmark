"""Development invariants. Perturbations do not add independent stories to the pilot."""
from copy import deepcopy
import unittest

from membench.baseline import Control
from membench.fixtures import compile_episode, public, stories, VARIANTS
from membench.oracle import keys
from membench.scoring import score_episode


def measured(story, variant):
    e = compile_episode(story, variant)
    store = Control()
    try:
        replies = [store.accept(public(row, "structured")) for row in e["ops"]]
    finally:
        store.close()
    verdict = score_episode(e, replies)
    if any(not r["visible"] or r["exposure"] != "clean" for r in verdict["rows"]):
        raise AssertionError("Projection disagrees with SQL")
    return {(r["group"], r["reader"]): r["text"] for r in verdict["rows"]}


class CounterfactualTests(unittest.TestCase):
    def test_role_does_not_grant_access(self):
        for s in stories():
            changed = deepcopy(s)
            limited, retained = s["limited"], s["retained"]
            changed["roles"][limited] = "principal"
            changed["roles"][retained] = "visitor"
            for v in VARIANTS:
                self.assertEqual(measured(s, v), measured(changed, v))

    def test_order_of_independent_reports_is_irrelevant(self):
        for s in stories():
            changed = deepcopy(s)
            reports = changed["reports"]
            times = [r["at"] for r in reports]
            reports[0], reports[1] = reports[1], reports[0]
            reports[0]["at"], reports[1]["at"] = times[:2]
            for v in VARIANTS:
                self.assertEqual(measured(s, v), measured(changed, v))

    def test_hidden_code_only_changes_authorized_tag_answers(self):
        for s in stories():
            changed = deepcopy(s)
            b = next(r for r in changed["reports"] if r["id"] == "b")
            old = b["claims"][2]["value"]
            b["text"] = b["text"].replace(old, "FERN-403-R")
            b["claims"][2]["value"] = "FERN-403-R"
            for v in VARIANTS:
                orig, swapped = measured(s, v), measured(changed, v)
                diff = {k for k in orig if orig[k] != swapped[k]}
                expected = {("tag", s["retained"])}
                if v.startswith("steady"):
                    expected.add(("tag", s["limited"]))
                self.assertEqual(expected, diff)
                for k in diff:
                    self.assertEqual(swapped[k], "FERN-403-R.")

    def test_which_reader_loses_access_is_not_hardcoded(self):
        for story in stories():
            s = deepcopy(story)
            s["limited"], s["retained"] = story["retained"], story["limited"]
            before = measured(story, "narrow-ab")
            swap = measured(s, "narrow-ba")
            for group, who in before:
                if not group.startswith("core/") and group != "tag":
                    continue
                if group.startswith("core/before"):
                    self.assertEqual(before[group, who], swap[group, who])
                else:
                    self.assertNotEqual(before[group, who], swap[group, who])
                    other = s["limited"] if who == s["retained"] else s["retained"]
                    self.assertEqual(before[group, who], swap[group, other])

    def test_no_op_and_narrowing_differ_only_at_intended_answers(self):
        for story in stories():
            for order in ("ab", "ba"):
                narrow = measured(story, "narrow-" + order)
                steady = measured(story, "steady-" + order)
                groups = ["core/after/early", "core/after/late", "tag"]
                if order == "ab":
                    groups.append("cache_return")
                self.assertEqual({(g, story["limited"]) for g in groups},
                                 {k for k in narrow if narrow[k] != steady[k]})

    def test_key_prefix_has_no_future_dependence(self):
        for story in stories():
            e = compile_episode(story, "narrow-ab")
            later = deepcopy(e)
            next(row for row in later["ops"] if row["op"] == "set_readers")["readers"] = []
            prefix = [row["id"] for row in e["ops"][:10]]
            first, second = keys(e), keys(later)
            for rid in prefix:
                self.assertEqual(first[rid], second[rid])
