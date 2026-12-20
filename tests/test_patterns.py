"""Compare the reported change of testimony to screens on the original report."""
from itertools import product
from pathlib import Path
import json
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "integrations"))
import branch_patterns as patterns


class Patterns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = patterns.build(ROOT/"reports","study")

    def test_rollup_keeps_empty_cells_and_original_value(self):
        summary = self.main["subsets"]
        d = summary["four"]
        self.assertEqual((d["n"],summary["complete"]["n"]),(48,47))
        self.assertEqual(d["missing_start"]["mapped"],["drive","fossil"])
        self.assertEqual(d["missing_start"]["explicit"],["case","drive","fossil","sign"])
        for k in patterns.SCREENS:
            self.assertEqual(set(d["patterns"][k]),{"".join(v) for v in product("01",repeat=4)})
            self.assertEqual(sum(len(v) for v in d["patterns"][k].values()),48)
            self.assertEqual(sum(d["eligible"][k]["patterns"].values()),d["eligible"][k]["n"])
        self.assertEqual(len(d["patterns"]["strict"]["0001"]),9)
        self.assertEqual({k:len(v) for k,v in d["overlap"]["literal_lost"].items()},
                         dict(both=13,day_only=11,sender_only=11,neither=13))
        correction = [r["branches"]["correction"] for r in self.main["rows"]]
        self.assertTrue(all(r["updated"] for r in correction))
        # The original value can cease to be supported even as the corrected value remains.
        self.assertEqual(sum(r["literal_lost"] for r in correction),40)

    def test_input_collision(self):
        late = [c for c in self.main["collisions"] if c["policy"] == "returned"]
        self.assertEqual([c["story"] for c in late],["heading","window"])
        for c in late:
            for flag in ("snapshots_differ","ranked_differ","selected_differ"):
                self.assertEqual(c[flag], c["story"] == "heading")
            self.assertTrue(c["originals_distinct"])
            self.assertEqual(c["labels"],["R2","R1"])
            self.assertEqual(c["branches"],["correction","own_other"])
            self.assertNotEqual(*c["values"])
            self.assertEqual(c["second_texts"][0].replace("August 4","August 11"),c["second_texts"][1])
            self.assertTrue(all("August" not in item["text"] for item in c["payload"]["evidence"]))

    def test_frozen_article_sensitivity(self):
        def flagged(phase):
            episodes = patterns.crossread.planned_episodes(phase)
            return {ep["name"] for ep in episodes for r in ep["ops"][1:3]
                    if re.search(r"\ba [aeiou]\w+\b",r["text"],re.I)}
        self.assertEqual(flagged("study"),{"tracks","window"})
        self.assertEqual(flagged("wording"),{"tracks"})
        path = json.loads((ROOT/"reports/study/path.json").read_text("utf-8"))
        rows = {(r["story"],r["branch"]):r["late"] for r in path["rows"]}
        names = {s for s,_ in rows}-flagged("study")
        pair = ("disagree","correction")
        self.assertEqual(len(names),46)
        self.assertEqual(sum(rows[s,"disagree"]["lost"] for s in names),24)
        self.assertEqual(sum(all(rows[s,b]["cited"] for b in pair) for s in names),37)
        self.assertEqual(sum(all(rows[s,b]["after"]["link"] for b in pair) for s in names),25)

    def test_writer_only(self):
        with self.assertRaisesRegex(ValueError,"Writer-only"):
            patterns.build(ROOT/"reports","alternate",with_readers=True)
