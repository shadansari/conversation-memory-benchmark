"""Disagreement substitutions, explicit speakers and value sensitivity."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import action_changes as actions
import value_sensitivity as sensitivity
from membench.fixtures import public
from membench.oracle import keys
from attribution import corpus


class ChangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        examples = corpus()
        cls.sample = next(e for e in examples if e["variant"]=="disagree" and e["name"]=="chime")
        cls.one,cls.two = cls.sample["ops"][1:3]

    def test_values_are_nested_and_article_removal_is_narrow(self):
        mark = sensitivity.values
        self.assertTrue(all(mark("  SUN  ","sun","moon").values()))
        for suggestion in ("  AN   icicle","the icicle","an icicle"):
            self.assertEqual(mark(suggestion,"icicle","mirror"),dict(exact=False,article=True,term=True))
        self.assertFalse(mark("a the sun","sun","moon")["article"])
        self.assertFalse(mark("a sun.","sun","moon")["article"])
        self.assertFalse(mark("sunny","sun","moon")["term"])
        self.assertFalse(mark("sun not moon","sun","moon")["term"])
        self.assertTrue(mark("no sun","sun","moon")["term"])  # intentionally permissive
        self.assertTrue(mark("Fig jam","fig","plum")["term"])

    def test_other_failures_are_never_relaxed(self):
        a,b = self.one,self.two
        job = dict(docs={m["id"]:public(m) for m in (a,b)},
                   gold=keys(self.sample)[self.sample["ops"][-1]["id"]])
        claim = dict(value="the bronze",sources=[a["id"]],speaker="")
        def evaluate(**changes):
            return sensitivity.grade(dict(call=5,cited=False),
                dict(reply=dict(action="answer",claims=[dict(claim,**changes)])), job,"copper")
        result,extra = evaluate()
        self.assertEqual(result,dict(exact=False,article=True,term=True))
        self.assertEqual(extra["added"],["article","term"])
        for changes in (dict(sources=[]),dict(sources=[b["id"]]),dict(sources=[a["id"],b["id"]]),
                        dict(speaker=b["author"]),dict(value="copper bronze")):
            result,extra = evaluate(**changes)
            self.assertIsNone(extra)
            self.assertFalse(any(result.values()))
        status,_ = sensitivity.grade(dict(cited=None),{},job,"copper")
        self.assertEqual(set(status.values()),{None})

    def test_speaker_and_citation_are_separate(self):
        a,b = self.one,self.two
        claim = dict(sources=[b["id"]],speaker="",value="COPPER")
        self.assertEqual(actions.fields(claim,a,b),dict(value="alternative",author="empty",
                         references="alternative_only"))
        self.assertEqual(actions.fields(dict(claim,speaker=a["author"]),a,b)["author"],"requested")
        self.assertEqual(actions.fields(dict(claim,speaker=b["author"]),a,b)["author"],"peer")
        own = dict(b,author=a["author"])
        self.assertEqual(actions.fields(dict(claim,speaker=a["author"]),own,a)["author"],"requested")
        for refs,label in (([],"neither"),(["unmapped:bad"],"neither"),([b["id"],"x"],"other"),
                           ([a["id"],b["id"]],"both")):
            self.assertEqual(actions.fields(dict(claim,sources=refs),a,b)["references"],label)
        for action,expected in [("unknown","unknown"),("clarify","clarify"),("answer","other")]:
            response = dict(call=1,shown=[],reply=dict(action=action,
                claims=[dict(claim,sources=[],value="unknown")] if action=="answer" else []))
            self.assertEqual(actions.describe(response,False,a,b)["kind"],expected)
            self.assertEqual(actions.describe(response,None,a,b)["kind"],"ungraded")
