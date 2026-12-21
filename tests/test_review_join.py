"""Exercise the organizer calculation with artificial test inputs only."""
from copy import deepcopy
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import review_join as j


def inputs(keys,sets):
    # Round-trip a known mapping to test joins, never supply these labels for research.
    q = {k:dict(required_source=v["links"][0]["expected"],wording="clear") for k,v in keys.items()}
    e = {k:dict(meaning="world" if v["links"][0]["original_literal"] else "absent",
                first_source="yes" if v["links"][0]["original_literal"] else "no") for k,v in sets.items()}
    return (q,deepcopy(q)), (e,deepcopy(e))


class ReviewJoin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {s:j.assignment(ROOT/"reports",s) for s in j.DESIGNS}

    def test_complete_joins_and_no_double_counting(self):
        for scope,n,dup,loss,label in (("focus",48,24,24,20),("crowded",16,3,10,9)):
            with self.subTest(scope=scope):
                q,e,rows = self.data[scope]
                result = j.summarize(rows,j.DESIGNS[scope][3],*inputs(q,e))
                self.assertEqual(result["inventory"],dict(situations=n,identical=dup,sets=2*n-dup,
                    questions=len(q),lost_literal=loss,lost_label=label))
                self.assertEqual(result["inspect"],[])
                for x in result["conditions"].values():
                    self.assertEqual(x["loss_range"],[loss,loss])
                    self.assertEqual(len(x["overlap"]["both"]),loss)
                    self.assertEqual(x["resolved"],n)
                    self.assertEqual(sum(x["counts"].values()),n)

    def test_separate_named_from_whole_contrast_and_keep_the_question(self):
        for scope in self.data:
            q,e,rows = self.data[scope]
            policy = j.DESIGNS[scope][3]
            first,second = inputs(q,e)
            s = next(s for s,r in rows.items() if r["sets"]["returned"]["literal"]
                     and not r["sets"][policy]["literal"])
            cond = "latest" if scope=="crowded" else "correction"
            question = rows[s]["questions"][cond]["item"]
            first[1][question]["wording"] = "ambiguous"
            result = j.summarize(rows,policy,first,second)
            self.assertEqual(result["inspect"],[s])
            observed = result["conditions"]
            count = result["inventory"]["lost_literal"]
            self.assertEqual(observed["named"]["loss_range"],[count,count])
            self.assertEqual(observed["whole"]["loss_range"],[count-1,count])
            self.assertEqual(observed["whole"]["overlap"]["open_literal"],[s])

    def test_open_does_not_imply_a_possible_loss(self):
        keys,sets,rows = self.data["focus"]
        q,e = inputs(keys,sets)
        for x in e[0].values():
            x["meaning"] = "uncertain"
        result = j.summarize(rows,"valid_only",q,e)
        self.assertEqual(len(result["inspect"]),48)
        for item in result["conditions"].values():
            self.assertEqual(item["loss_range"],[0,24])
            self.assertEqual(item["counts"]["unresolved_other"],24)
            self.assertEqual(item["resolved"],0)
        # With no mapped link even an unsupported yes cannot make support possible.
        said_yes = {"item1":dict(first_source="yes",meaning="attributed")}
        a = j.support(dict(item="item1",label=False),(said_yes,said_yes))
        self.assertEqual(a,(None,{False},["yes without text or link"]))
        same = [dict(item="1")]*2
        self.assertEqual(j.transition(a,(None,{False,True},[]),[dict(item="1"),dict(item="2")],False),
                         "unresolved_other")
        self.assertEqual(j.transition((None,{False,True},[]),a,same,False),"unresolved_other")

    def test_linked_world_and_attribution_differ_on_meaning(self):
        x = {"id":dict(first_source="yes",meaning="world")}
        y = {"id":dict(first_source="yes",meaning="attributed")}
        z = {"id":dict(first_source="yes",meaning="absent")}
        item = dict(item="id",label=True)
        self.assertEqual(j.support(item,(x,y)),(True,{True},["meaning differs"]))
        self.assertIsNone(j.support(item,(x,z))[0])
        self.assertEqual(j.support(item,(z,z))[1],{False,True})

    def test_file_validation_and_free_text_exclusion(self):
        q,e,rows = self.data["focus"]
        left,right = inputs(q,e)
        with TemporaryDirectory() as td:
            pairs = {}
            for task,data,pair in (("key",q,left),("evidence",e,right)):
                paths = [Path(td)/(task+letter+".csv") for letter in "ab"]
                for k,path in enumerate(paths):
                    with path.open("x",encoding="utf-8-sig",newline="") as f:
                        writer = csv.DictWriter(f,fieldnames=j.study.fields(task))
                        writer.writeheader()
                        for code in sorted(data,reverse=bool(k)):
                            writer.writerow(dict(item=code,**data[code]["content"],**pair[k][code],
                                                 notes="private test note"))
                with self.assertRaisesRegex(ValueError,"independent"):
                    j.forms("focus",task,data,[paths[0]]*2)
                pairs[task] = j.forms("focus",task,data,paths)
                paths[1].write_text(paths[1].read_text().replace("item","changed",1))
                with self.assertRaisesRegex(ValueError,"column"):
                    j.forms("focus",task,data,paths)
            result = j.summarize(rows,"valid_only",pairs["key"],pairs["evidence"])
            self.assertNotIn("private test note",json.dumps(result))
