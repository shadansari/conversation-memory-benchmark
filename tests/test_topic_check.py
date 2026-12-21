"""A topic must leave both evidence policies and both branches together."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import topic_check as tc


class Omissions(unittest.TestCase):
    def test_changes_are_separate_from_unresolved_outcomes(self):
        counts=tc.shifts([(True,None),(None,True),(False,True),(False,None),(True,False),(None,True)])
        self.assertEqual((counts["loss"],counts["gain"],counts["net"]),(1,1,1))
        self.assertEqual((counts["open"],counts["pass_to_open"],counts["open_to_pass"]),(4,1,2))
        self.assertFalse(tc.joint(None,False))
        self.assertIsNone(tc.joint(True,None))

    def test_drop_entire_topics_and_compare_with_graph_counts(self):
        table = tc.build(ROOT/"reports")
        for phase in tc.PHASES:
            graph=tc.json.loads((ROOT/"reports"/phase/"path.json").read_bytes())
            subjects=[r for r in graph["rows"] if r["branch"]=="disagree"]
            self.assertEqual(len(subjects),48)
            observed=table[phase]["observed"]
            common=table[phase]["common"]
            self.assertEqual(set(observed["stories"])-set(common["stories"]),{"weather"})
            for key,r in observed["topic"].items():
                other=observed["excluding"][key]
                records=[x for x in subjects if x["topic"]==key]
                self.assertEqual(r["word"]["loss"],sum(x["late"]["lost"] for x in records))
                self.assertEqual((r["word"]["n"],other["word"]["n"]),(4,44))
                self.assertEqual(other["qwen"]["pooled"]["n"],88)
                self.assertEqual(common["excluding"][key]["word"]["n"],44 if key=="outdoors" else 43)
            for bins in (common,observed):
                self.assertEqual(bins["ranges"]["ministral"]["disagree"]["negative"],12)
                self.assertEqual(bins["ranges"]["ministral"]["correction"]["positive"],12)
        full=table["study"]["common"]["all"]["ministral"]["pooled"]
        self.assertEqual((full["gain"],full["loss"],full["net"]),(20,19,1))
        self.assertEqual(table["study"]["common"]["ranges"]["ministral"]["pooled"],
                         dict(low=0,high=2,positive=8,zero=4,negative=0))
