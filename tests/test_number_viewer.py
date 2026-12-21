"""Decode every displayed pair by speaker and compare it with the recorded requests."""
from pathlib import Path
import json
import unittest

from test_pair_review import Page
from export_displays import capture
import show_numbers


class NumberViewerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]/"reports"
        cls.page = Page()
        cls.page.feed(show_numbers.render(cls.root).decode("utf-8"))
        cls.data = json.loads(cls.page.data)
        cls.calls,cls.rows = capture(cls.root,"layout")

    def test_every_numbering_and_speaker(self):
        self.assertFalse(self.page.external)
        self.assertTrue({"story","question","named","dates","notes","headers","versions","target",
                         "summary","record","system","reset","count","actual"}<=self.page.ids)
        self.assertEqual((len(self.calls),len(self.rows)),(1088,2176))
        covered = set()
        for name,s in self.data["cases"].items():
            for key,frame in s["frames"].items():
                later,note,header,one = map(int,key[-4:])
                a,b = s["people"]
                people = [a,b]
                self.assertNotIn(frame["call"],covered)
                covered.add(frame["call"])
                call = self.calls[frame["call"]]
                use, = call["uses"]
                self.assertEqual((use["story"],use["branch"],use["cutoff"]),
                                 (name,key[:-4],"recorded" if later else "swapped"))
                display = call["display"]
                self.assertEqual(display["question"],s["questions"][key[:-3]])
                self.assertEqual([r["reporter"] for r in display["reports"]],
                                 [people[header]["name"],people[1-header]["name"]])
                labels = {}
                for row in display["reports"]:
                    i = 0 if row["reporter"]==a["name"] else 1
                    self.assertEqual(row["received"],self.data["dates"][int(i==later)])
                    self.assertEqual(row["label"],"R1" if one==i else "R2")
                    labels[i] = row["label"]
                self.assertEqual(display["evidence"],[dict(text=people[i]["note"],reports=[labels[i]])
                                                       for i in (note,1-note)])
                self.assertEqual((call["target"]["answer_key"],call["target"]["label"]),
                                 (people[later]["word"],labels[later]))
        self.assertEqual(covered,set(self.calls))

    def test_full_replies_including_unrecognized_source_and_clarifications(self):
        grades = {(r["call"],r["reader"]):r for r in self.rows}
        invalid = clarify = 0
        for story in self.data["cases"].values():
            for f in story["frames"].values():
                call = self.calls[f["call"]]
                for m,reply in f["replies"].items():
                    r = grades.pop((f["call"],m))
                    self.assertEqual((reply["source"],reply["exact"]),(r["citation_only"],r["cited"]))
                    raw = call["readers"][m]["result"]["reply"]
                    if reply["value"] is None:
                        clarify += 1
                        self.assertEqual(raw,dict(action="clarify",claims=[]))
                        self.assertIsNone(reply["label"])
                        continue
                    if reply["label"]=="?":
                        invalid += 1
                        link = "unmapped:"+reply["invalid"]
                    else:
                        link = call["labels"][reply["label"]]
                    self.assertEqual(raw,dict(action="answer",claims=[dict(
                        value=reply["value"],speaker=reply["speaker"],sources=[link])]))
        self.assertEqual((len(grades),invalid,clarify),(0,1,2))

    def test_chime_both_sides(self):
        frames = self.data["cases"]["chime"]["frames"]
        for goal,left in (("any","copper"),("named","bronze")):
            for m in ("qwen","ministral"):
                pair = [frames[goal+key]["replies"][m] for key in ("0010","0011")]
                self.assertEqual([r["value"] for r in pair],[left,"bronze"])
                self.assertEqual([r["exact"] for r in pair],[goal=="named",True])
                self.assertEqual([r["label"] for r in pair],["R1" if goal=="named" else "R2","R2"])
