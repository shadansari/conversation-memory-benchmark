"""Moving the requested word to rank one and answering can go in different directions."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"integrations"))
import goal_rank as goals
import goal_values


class GoalRankingTests(unittest.TestCase):
    @staticmethod
    def view(rank=2, token="a", notes=("tea","soup","tea")):
        return dict(notes=list(notes),headers=["A","B"],label=True,question="same question",
                    rank=rank,source="Z",token=token)

    def test_rank_and_answer_changes_are_crossed(self):
        a = self.view()
        b = self.view(rank=1,token="b",notes=("soup","tea","tea"))
        c = self.view(rank=None,token="c",notes=("tea",))
        records = {
            "first":goals.compare(a,b,True,False),
            "second":goals.compare(b,a,False,True),
            "third":goals.compare(a,c,True,None),
            "fourth":goals.compare(b,b,True,True),
        }
        result = goals.table(records,dict(n=4,before=3,after=2,gains=["second"],losses=["first"],
                                         unknown=["third"]))
        self.assertEqual(result["matrix"]["promoted"]["loss"],["first"])
        self.assertEqual(result["matrix"]["displaced"]["gain"],["second"])
        self.assertEqual(result["matrix"]["absent"]["ungraded"],["third"])
        self.assertEqual(result["matrix"]["kept"]["pass"],["fourth"])
        self.assertEqual([x["presentation"] for x in records.values()],
                         ["order","order","content","unchanged"])
        with self.assertRaises(ValueError):
            goals.compare(a,a,True,False)

    def test_multisets_and_headers_are_checked(self):
        a=self.view()
        b=self.view(token="b",notes=("tea","soup","soup"))
        self.assertEqual(goals.compare(a,b,False,False)["presentation"],"content")
        c=dict(a,headers=["A"],token="c")
        self.assertEqual(goals.compare(a,c,False,False)["presentation"],"content")
        with self.assertRaises(ValueError):
            goals.compare(a,dict(c,question="other question"),False,False)

    def test_citation_only_ignores_value_but_keeps_the_single_source_contract(self):
        self.assertIsNone(goal_values.citation_only(dict(cited=None),{},"A"))
        def select(*sources):
            claim = dict(speaker="unrelated",value="not the right word",sources=list(sources))
            answer = dict(reply=dict(action="answer",claims=[claim]))
            return goal_values.citation_only(dict(cited=False),answer,"A")
        self.assertTrue(select("A"))
        self.assertFalse(select("B"))
        self.assertFalse(select("A","B"))
        self.assertFalse(select())

    def test_rank_needs_link_and_full_word_within_five(self):
        j=dict(token="x",gold=dict(claims=[dict(value="salt",proofs=[["A"]])]),args=())
        items=[dict(text="salt",reports=["R2"]),dict(text="salted",reports=["R1"]),
               dict(text="sea salt",reports=["R1"])]
        payload=dict(reports=["R1","R2"],evidence=items,question="When?")
        with patch.object(goals,"context",return_value=(payload,{"R1":"A","R2":"B"})):
            self.assertEqual(goals.evidence(j,3)["rank"],3)
            with self.assertRaises(ValueError):
                goals.evidence(j,1)
            items.pop()
            self.assertIsNone(goals.evidence(j,6)["rank"])
            self.assertTrue(goals.evidence(j,None)["label"])
            with self.assertRaises(ValueError):
                goals.evidence(j,3)
