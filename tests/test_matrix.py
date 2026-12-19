"""Independent expected cells transcribed from the invented accounts.

Written by the project author. This is not independent human adjudication.
"""
from collections import Counter
import unittest

from membench.baseline import Control, MODES
from membench.fixtures import suite, public, fingerprint
from membench.oracle import keys
from membench.scoring import score_episode

# Corrector, original, amendment, other speaker, other value, later value,
# shared place, exclusive code, losing reader, remaining reader.
MATRIX = {
    "archive": ("Orla", "March 2008", "July 2008", "Pavel", "May 2008", "February 2012",
                "Lark Annex", "LARCH-261-X", "Nix", "Cleo"),
    "mural": ("Suri", "heron", "otter", "Leto", "fox", "badger", "Mallow Depot",
              "JUNIPER-45-F", "Anik", "Pia"),
    "relay": ("Nola", "Kimi", "Fen", "Lev", "Rei", "Ludo", "Cloudbank Oval",
              "DUNE-783-V", "Jori", "Tavi"),
    "signal": ("Elin", "Plover", "Wren", "Koa", "Tern", "Skua", "Sedge Tower",
               "FIR-602-Q", "Zuri", "Gus"),
}


def run_control(e, mode):
    control = Control(mode)
    try:
        return [control.accept(public(op, "structured")) for op in e["ops"]]
    finally:
        control.close()


class MatrixTests(unittest.TestCase):
    def test_manual_cells_in_replay_order(self):
        cases = suite()
        self.assertEqual(len(cases), 16)
        ids = set()
        for e in cases:
            a, old, new, b, alt, later, place, code, restricted, kept = MATRIX[e["name"]]
            expected = keys(e)
            users = [restricted, kept]
            if e["variant"].endswith("ba"):
                users.reverse()
            narrow = e["variant"].startswith("narrow")
            scheduled = []

            def pair(user, when, after):
                values = [(a, when)]
                if not (after and narrow and user == restricted):
                    values.append((b, alt))
                return user, "answer", sorted(values)

            for value in [old, new]:
                scheduled.extend(pair(u, value, False) for u in users)
            scheduled.append((restricted, "answer", [("", place)]))
            for value in [old, new]:
                scheduled.extend(pair(u, value, True) for u in users)
            scheduled.append(pair(users[0], new, True))
            scheduled.append((restricted, "answer", [("", place)]))
            for u in users:
                scheduled.append((u, "unknown", []) if narrow and u == restricted
                                 else (u, "answer", [("", code)]))
            scheduled.extend([(restricted, "unknown", []), (restricted, "answer", [("", later)]),
                              (restricted, "clarify", [])])
            actual = []
            for q in [q for q in e["ops"] if q["op"] == "query"]:
                k = expected[q["id"]]
                self.assertNotIn(q["id"], ids)
                ids.add(q["id"])
                actual.append((q["reader"], k["action"],
                               [(c["speaker"], c["value"]) for c in k["claims"]]))
            self.assertEqual(scheduled, actual, (e["name"], e["variant"]))
        self.assertEqual(len(ids), 256)

    def test_frozen_inputs_and_answers(self):
        cases = suite()
        self.assertEqual(fingerprint(cases), "b9957042569e73107e9851fc1255857651dcc41f0e9bf363baaf6632f1818869")
        self.assertEqual(fingerprint([keys(e) for e in cases]),
                         "b6ca7a67ad631de1d38ba96f6314ca430769f3e81b4d1d902fdc53e02b682342")

    def test_two_reference_calculations(self):
        for e in suite():
            result = score_episode(e, run_control(e, "ledger"))
            for r in result["rows"]:
                self.assertIs(r["visible"], True)
                self.assertEqual(r["exposure"], "clean")
                if r["required"]:
                    self.assertIs(r["citations"], True)
                    self.assertIs(r["retrieval_proof"], True)
                    self.assertIs(r["retrieval_literal"], True)
            self.assertTrue(all(s["correct"] for s in result["states"]))

    def test_sensitivity_and_specificity(self):
        # (visible passes, source violations, exclusive code disclosures, wrong states)
        counts = {"ledger": (256, 0, 0, 0), "latest": (116, 0, 0, 0),
                  "current": (176, 0, 0, 0), "blanket": (24, 0, 0, 0),
                  "stale": (256, 8, 0, 0), "ignore-policy": (228, 36, 8, 8),
                  "overdelete": (228, 0, 0, 8)}
        self.assertEqual(set(counts), set(MODES))
        for mode in MODES:
            out = [score_episode(e, run_control(e, mode)) for e in suite()]
            rows = [r for o in out for r in o["rows"]]
            self.assertEqual((sum(r["visible"] for r in rows),
                              sum(r["exposure"] == "violation" for r in rows),
                              sum(r["disclosure"] == "marker" for r in rows),
                              sum(not s["correct"] for o in out for s in o["states"])), counts[mode])
            if mode == "stale":
                failed = [r for r in rows if r["exposure"] == "violation"]
                self.assertEqual(Counter(r["group"] for r in failed), {"shared": 8})
                self.assertTrue(all(r["citations"] for r in failed))

    def test_text_input_is_an_allowlist(self):
        for e in suite():
            for op in e["ops"]:
                wire = public(dict(op, answer="spoiler", stage="spoiler"))
                self.assertFalse({"target", "facts", "stage", "answer", "group", "variant"} & wire.keys())
                if op["op"] == "query":
                    self.assertEqual(set(wire), {"id", "reader", "op", "text", "at"})
                if op["op"] == "put":
                    self.assertEqual(set(wire), {"id", "author", "op", "text", "at"})
