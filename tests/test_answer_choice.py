"""Catch use of display-local labels or a value without its own citation."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import answer_choice as choice


class AnswerChoiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        jobs,_ = choice.crossread.plan(ROOT/"reports","single")
        index = choice.one_report.index(jobs,False)
        cls.latest, cls.prior = (index["lanes",g,"single","ten"] for g in ("any","named"))
        cls.earlier_id, = cls.prior["gold"]["claims"][0]["proofs"][0]
        cls.latest_id, = cls.latest["gold"]["claims"][0]["proofs"][0]

    def test_an_earlier_answer_needs_its_own_author_and_report(self):
        def check(*claims):
            item = dict(reply=dict(action="answer",claims=claims and list(claims)))
            return choice.classify(item,dict(status="scored",cited=False),self.latest,self.prior)
        correct = dict(sources=[self.earlier_id],speaker="Otis",value="two")
        self.assertEqual(check(correct),"earlier")
        self.assertEqual(check(dict(correct,sources=[self.latest_id])),"other")
        self.assertEqual(check(dict(correct,speaker="Jori")),"other")
        self.assertEqual(check(correct,dict(sources=[self.latest_id],speaker="Jori",value="four")),"multiple")
        self.assertEqual(choice.classify({},dict(status="failure",cited=None),self.latest,self.prior),"ungraded")

    def test_every_diagnostic_partition_retains_the_original_success_sets(self):
        result = choice.build(ROOT/"reports")
        base = choice.strict_json((ROOT/"reports/readers-single/comparison.json").read_text("utf-8"))
        for reader,views in result.items():
            for p,versions in views.items():
                for v,groups in versions.items():
                    counts = base["readers"][reader]["views"][p]["counts"][v]["any"]
                    for k,ref in [("latest","cited"),("multiple","multiple"),("ungraded","ungraded")]:
                        self.assertEqual(groups[k],counts[ref])
        for reader in result:
            self.assertEqual(len(result[reader]["ten"]["single"]["earlier"]),9)
