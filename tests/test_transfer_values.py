"""Source choice, value expansion and missing situations remain distinct."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"integrations"))
import transfer_values as audit
from membench.fixtures import public
from membench.oracle import keys


class AnswerAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = [ep for ep in audit.transfer.corpus() if ep["name"] == "chime"]
        cls.versions = {ep["variant"]:ep for ep in cls.plan}
        cls.choices = audit.options(cls.plan)["chime"]

    def fixture(self, branch="disagree", t="late"):
        ep = self.versions[branch]
        gold = next(g for op,g in keys(ep).items() if ep["groups"].get(op) == t)
        docs = {x["id"]:public(x) for x in ep["ops"][1:3]}
        return ep, dict(gold=gold,docs=docs)

    def classify(self, value, branch="disagree", t="late", indices=(1,), cited=False, speaker=""):
        ep, job = self.fixture(branch,t)
        sources = [ep["ops"][n]["id"] for n in indices]
        reply = dict(action="answer",claims=[dict(value=value,sources=sources,speaker=speaker)])
        return audit.classify(ep,self.choices,dict(cited=cited,call=71),dict(reply=reply),job)

    def test_grades_require_the_right_report_and_speaker(self):
        self.assertEqual(self.classify("bronze",cited=True)["reason"],"exact")
        item = self.classify("a bronze")
        self.assertTrue(item["article"] and item["term"])
        self.assertEqual((item["reason"],item["call"]),("article",71))
        self.assertEqual(self.classify("bronze chime")["reason"],"term")
        self.assertEqual(self.classify("bronze chime",speaker="Ravi")["reason"],"further")
        for indices in [(),(1,2)]:
            self.assertEqual(self.classify("bronze chime",indices=indices)["reason"],"further")
        self.assertEqual(self.classify("bronze",indices=(2,))["reason"],"wrong_report")
        self.assertFalse(self.classify("bronze",indices=(2,))["other_value"])

    def test_agree_does_not_invent_an_alternative_for_a_wrong_citation(self):
        self.assertEqual(self.classify("bronze chime","agree",t="early")["reason"],"term")
        self.assertEqual(self.classify("bronze or copper","agree",t="early")["reason"],"further")
        item = self.classify("copper","agree",t="early",indices=(2,))
        self.assertEqual(item["reason"],"wrong_report")
        self.assertFalse(item["other_value"])

    def test_correction_changes_the_target_only_after_the_cutoff(self):
        self.assertEqual(self.classify("copper chime","correction",indices=(2,))["reason"],"term")
        for kind,t,index,value in [("own_other","late",2,"copper"), ("correction","early",2,"copper"),
                                   ("correction","late",1,"bronze")]:
            item = self.classify("the "+value,kind,t,indices=(index,))
            self.assertEqual((item["reason"],item["other_value"]),("wrong_report",True))
            self.assertEqual(item["detail"]["other"],self.versions[kind]["ops"][index]["id"])

    def test_date_screen_requires_link_word_day_without_the_other_choice(self):
        ep,job = self.fixture("own_other")
        a,b = job["docs"]
        def hit(source,text):
            return dict(sources=[source],text=text)
        args = ("derived",public(ep["ops"][-1]),public(ep["ops"][0]),job["docs"],[
            hit(b,"Ilia bronze August 4"), hit(a,"bronze August 4"),
            hit(a,"Ilia August 4 bronze or copper"), hit(a,"Ilia August 4 bronze and August 11"),
            hit(b,"Ilia August 11 copper"), hit(a,"Ilia August 14 bronze"),
            hit(a,"ILIA August   4, BRONZE")])
        result = audit.positions(ep,args)
        self.assertEqual(result,dict(first=dict(plain=[2,7],named=[7]),second=dict(plain=[5],named=[5])))

    def test_ungraded_reply_is_distinct_from_uncollected_read(self):
        ep, job = self.fixture()
        item = audit.classify(ep,self.choices,dict(cited=None,call=11),{},job)
        rows = {("chime","disagree","late","returned"):item,
                ("chime","correction","late","returned"):self.classify(
                    "copper","correction",indices=(2,),cited=True)}
        summary,_ = audit.summarize(rows,"returned",audit.reader_matrix.groups(self.plan))
        self.assertEqual(summary["deadlines"]["late"]["ungraded"],1)
        self.assertEqual(summary["audit"][0]["call"],11)
        self.assertEqual(summary["groups"]["term"]["pair"]["unresolved"],["chime"])
        self.assertEqual(summary["groups"]["term"]["late"]["missing"],["chime"])
