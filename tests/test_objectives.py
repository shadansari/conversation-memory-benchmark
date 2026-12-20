"""Eligibility pairs use the same input except for one phrase. Only synthetic histories."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "integrations"))
import attribution
import crossread
import objectives as goals
import wording


class Goals(unittest.TestCase):
    def test_text_and_eligibility(self):
        before, after = [], []
        for corpus, records in ((attribution.corpus(),before),(wording.corpus(),after)):
            for ep in corpus:
                if ep["variant"] != "disagree":
                    continue
                group = goals.questions(ep)
                self.assertEqual(group["any"][1],group["peer"][1])
                names = (ep["ops"][1]["author"],"any contributor",ep["ops"][2]["author"])
                texts = set()
                for arm, slot, idx in zip(goals.TARGETS,names,(1,2,2),strict=True):
                    public, key = group[arm]
                    self.assertNotIn("target",public)
                    self.assertIn("from "+slot+", select",public["text"])
                    texts.add(public["text"].replace("from "+slot+", select","from *, select"))
                    self.assertEqual(key["claims"][0]["proofs"],[[ep["ops"][idx]["id"]]])
                self.assertEqual(len(texts),1)
                records.append((ep["name"],group))
        self.assertEqual(len(before),48)
        self.assertEqual(before,after)

    def test_cannot_apply_to_self_or_other_day(self):
        episodes = attribution.corpus()
        for e in episodes[:5]:
            if e["variant"] != "disagree":
                with self.assertRaises(ValueError):
                    goals.questions(e)
        ep = deepcopy(next(e for e in episodes if e["variant"] == "disagree"))
        ep["ops"][2]["facts"][0]["event"] = "2031-08-11"
        with self.assertRaisesRegex(ValueError,"independent"):
            goals.questions(ep)

    def test_actual_evidence_and_budget(self):
        jobs,_ = crossread.plan(ROOT / "reports","goal-study")
        data = goals.inventory(jobs,"study")
        self.assertEqual([data[k] for k in ("questions","calls","occurrences","missing")],[144,429,576,[]])
        for p,first in zip(goals.VIEWS,(46,46,22,48),strict=True):
            rows = [r for r in data["rows"] if r["policy"] == p]
            self.assertEqual(len(rows),144)
            self.assertEqual(sum(r["literal"] and r["target"] == "first" for r in rows),first)
            self.assertEqual(sum(r["literal"] and r["target"] == "any" for r in rows),48)
            self.assertLessEqual(max(r["depth"] for r in rows),5)

    def test_overlap_and_open_grades(self):
        cases = ["lost","open","recover"]
        cells = {}
        for s in cases:
            for p in goals.VIEWS:
                for a in goals.TARGETS:
                    available = not (s == "lost" and a == "first" and p == "valid_only")
                    ok = available
                    if s == "lost" and a == "any":
                        ok = p != "returned"
                    if s == "open" and p == "valid_only" and a == "any":
                        ok = None
                    if s == "recover" and p == "returned":
                        ok = False
                    cells[s,a,p] = dict(visible=ok,proof=ok,cited=ok,available=available,literal=available,
                                        token=(s,a,p),response=ok)
        out = goals.evaluate(cells,cases)
        changes = out["vs_returned"]["valid_only"]
        self.assertEqual(changes["switches"],dict(newer_only=["lost"], first_only=[],
            both_improve=["recover"],both_regress=[],unknown=["open"]))
        self.assertEqual(changes["groups"]["first"]["label_blocked_losses"],["lost"])
        self.assertEqual(changes["groups"]["pair"]["matrix"]["pass"]["unresolved"],1)
        self.assertEqual(out["views"]["valid_only"]["groups"]["all"]["unresolved"],["open"])
        self.assertEqual(out["views"]["returned"]["any_to_peer"]["gains"],["lost"])
