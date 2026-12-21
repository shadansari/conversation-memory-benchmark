"""Only an intact claim can provide a correct answer among multiple reported values."""
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import answer_sets as answers


class ClaimTests(unittest.TestCase):
    def test_never_join_a_value_in_one_claim_with_a_source_in_another(self):
        jobs,_=answers.crossread.plan(ROOT/"reports","crowded")
        job, = [j for j in jobs if any((x["story"],x["branch"],x["cutoff"],x["policy"])==
                                        ("glaze","disagree","any","full") for x in j["occurrences"])]
        src=job["gold"]["claims"][0]["proofs"][0][0]
        wrong=next(v for v in job["headers"] if v!=src)
        goal=dict(sources=[src],speaker="Milo",value="green")
        other=dict(sources=[wrong],speaker="Gus",value="amber")
        def found(*claims):
            return answers.member(job,dict(action="answer",claims=list(claims)))
        self.assertTrue(found(goal))
        self.assertTrue(found(other,goal))
        self.assertFalse(found(other))
        self.assertFalse(found(dict(goal,sources=[wrong]),dict(other,sources=[src])))
        self.assertFalse(found(dict(goal,sources=[src,wrong]),other))
        self.assertFalse(found(dict(goal,speaker="Gus"),other))

    def test_only_graded_replies_can_gain_credit(self):
        row=dict(cited=None,citation_only=None,visible=None,status="blank_value",call=3)
        item=answers.grade(row,{},None)
        self.assertTrue(all(item[k] is None for k in (*answers.TESTS,"multiple")))
        with self.assertRaisesRegex(ValueError,"Ungraded"):
            answers.grade(dict(row,citation_only=True),{},None)

    def test_available_report_does_not_mean_single_answer_selected(self):
        data=answers.build(ROOT/"reports","crowded")
        any_ten=data["qwen"]["views"]["ten"]["any"]
        self.assertEqual((len(any_ten["added"]),len(any_ten["multiple"])),(16,16))
        self.assertEqual(any_ten["passed"]["cited"],[])
        for name,swap in (("qwen",4),("ministral",3)):
            shift=data[name]["changes"]["returned_to_valid_first"]["cited"]
            self.assertEqual(len(shift["switches"]),swap)
            self.assertEqual(shift["any"]["scoreable"],16)
            self.assertEqual(shift["named"]["scoreable"],16)
