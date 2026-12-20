"""The five-hit extension varies speaker, incident and search question independently."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import crowded_cases as design
from membench.fixtures import public, fingerprint
from membench.oracle import keys


class ExtendedCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schedule = design.corpus()

    def test_count_and_rotation(self):
        plan = self.schedule
        self.assertEqual(fingerprint(plan),"7a5c365c614833e2bd00ede86026f87a799be1fabc163f2b7087c5344521b18e")
        self.assertEqual(Counter(e["earlier"] for e in plan),{i:16 for i in range(1,5)})
        self.assertEqual(Counter(e["groups"][e["ops"][9]["id"]] for e in plan),{"named":32,"any":32})
        for i in range(4):
            self.assertEqual(Counter(e["variant"] for e in plan[i::4]),{b:4 for b in design.BRANCHES})
        self.assertEqual(len({q["id"] for e in plan for q in e["ops"][9:]}),128)

    def test_public_and_private_boundaries(self):
        for ep in self.schedule:
            ops=ep["ops"]
            self.assertTrue(all("target" not in public(op) and "facts" not in public(op) for op in ops))
            self.assertEqual(len({r["author"] for r in ops[1:9]}),3)
            who = ops[ep["earlier"]]["author"]
            by_goal = {ep["groups"][q["id"]]:q for q in ops[9:]}
            self.assertEqual(by_goal["named"]["text"].replace("from "+who+" ","from any contributor "),
                             by_goal["any"]["text"])
            gold = keys(ep)
            for goal,q in by_goal.items():
                second = ep["variant"] == "correction" or (ep["variant"]=="disagree" and goal=="any")
                record = ops[ep["changed" if second else "earlier"]]
                self.assertEqual(gold[q["id"]]["claims"][0]["proofs"],[[record["id"]]])

    def test_tampered_incident(self):
        group = deepcopy(self.schedule[0])
        a,b = group["incidents"]
        op = group["ops"][group["changed"]]
        op["text"] = op["text"].replace(a,b)
        with self.assertRaisesRegex(ValueError,"Eligible report"):
            design.validate(group)
