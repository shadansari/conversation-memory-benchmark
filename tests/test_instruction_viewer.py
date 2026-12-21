"""Every displayed word, source number, grade and before/after count belongs to the right reply."""
from pathlib import Path
import json
import unittest

from test_pair_review import Page
import export_displays
import show_instruction


class InstructionViewerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]/"reports"
        cls.page = Page()
        html = show_instruction.render(cls.root).decode("utf-8")
        cls.page.feed(html)
        cls.data = json.loads(cls.page.data)

    def test_all_four_views_and_original_label_order(self):
        self.assertFalse(self.page.external)
        self.assertTrue({"story","view","terms","addition","author","results","expected","sources",
                         "given","actual","originals","headers","system","relay","reset"} <= self.page.ids)
        calls,rows = export_displays.capture(self.root,"single")
        self.assertEqual((len(calls),len(rows)),(242,512))
        for r in rows:
            case = self.data["cases"][r["story"]]["queries"][r["branch"]]
            view = case["views"][r["policy"]]
            answer = view["replies"][r["reader"]][r["cutoff"]]
            call = calls[r["call"]]
            rendered = call["display"]
            tail = " "+self.data["sentence"] if r["cutoff"]=="single" else ""
            self.assertEqual(case["question"]+tail, rendered["question"])
            self.assertEqual((case["word"],view["expected"]),(r["answer_key"],r["label"]))
            self.assertEqual((view["headers"],view["notes"]),(rendered["reports"],rendered["evidence"]))
            self.assertEqual((answer["call"],answer["correct"],answer["action"]),
                             (r["call"],r["cited"],r["response"]))
            raw = call["readers"][r["reader"]]["result"]["reply"]
            decoded = [dict(speaker=c["speaker"],value=c["value"],sources=[call["labels"][l] for l in c["labels"]])
                       for c in answer["claims"]]
            self.assertEqual(decoded,raw["claims"])

    def test_all_summaries_from_grades_and_mural_example(self):
        cases = self.data["cases"]
        self.assertEqual(len(cases),16)
        for goal in ("named","any"):
            for policy in ("returned","valid_first","ten","full"):
                for model in ("qwen","ministral"):
                    rows = [s["queries"][goal]["views"][policy]["replies"][model] for s in cases.values()]
                    pairs = [(r["original"]["correct"],r["single"]["correct"]) for r in rows]
                    totals = (sum(b for b,_ in pairs),sum(a for _,a in pairs),
                              pairs.count((False,True)),pairs.count((True,False)))
                    for result in rows:
                        self.assertEqual(tuple(result[k] for k in ("before","after","gains","losses")),totals)
        row = cases["mural"]["queries"]["any"]["views"]["ten"]["replies"]
        self.assertEqual([r["value"] for r in row["qwen"]["original"]["claims"]],["swan","fox","hare"])
        self.assertTrue(row["ministral"]["original"]["correct"])
        for reply in row.values():
            self.assertTrue(reply["single"]["earlier"])
            self.assertEqual(reply["single"]["claims"],[dict(value="fox",speaker="",labels=["R3"])])
