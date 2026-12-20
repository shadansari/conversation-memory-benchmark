"""Proof policy changes the scoring rule, never the reader's response."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import proof_sensitivity as audit
from attribution import corpus
from membench.fixtures import public
from membench.oracle import keys


class Proofs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ep = next(e for e in corpus() if e["variant"]=="disagree")
        q = ep["ops"][-1]
        cls.docs = {r["id"]:public(r) for r in ep["ops"][1:3]}
        cls.first,cls.other = list(cls.docs)
        cls.gold = keys(ep)[q["id"]]
        cls.args = "derived",public(q),public(ep["ops"][0]),cls.docs

    def check(self, value, sources, hits=None):
        if hits is None:
            hits = [dict(text=d["text"],sources=[s]) for s,d in self.docs.items()]
        job = dict(gold=self.gold,docs=self.docs,args=(*self.args,hits))
        reply = dict(action="answer",claims=[dict(value=value,speaker="",sources=sources)])
        info = audit.grade(job,dict(reply=reply))
        return tuple(info[k] for k in audit.LEVELS)

    def test_four_distinct_questions(self):
        self.assertEqual(self.check("copper",[self.other]),(False,)*4)
        self.assertEqual(self.check("bronze",[self.other]),(True,False,False,False))
        self.assertEqual(self.check("bronze",[self.other,self.first]),(True,True,False,False))
        hidden = [dict(sources=[self.first],text="An account was filed.")]
        self.assertEqual(self.check("bronze",[self.first],hidden),(True,True,True,False))
        self.assertEqual(self.check("bronze",[self.first]),(True,)*4)
        self.assertEqual(self.check("",[self.first]),(None,)*4)

    def test_unissued_report(self):
        with self.assertRaisesRegex(ValueError,"displayed labels"):
            self.check("bronze",[self.first],[])
        self.assertEqual(self.check("bronze",["unmapped:R1"],[]),(True,False,False,False))
