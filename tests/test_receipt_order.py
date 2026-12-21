"""The correct source changes with the date only for the question about anyone's report."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import crossread
import receipt_order as audit
import show_order
from test_reader_replay import Stub


class OrderTests(unittest.TestCase):
    def test_display_and_reference_invariants(self):
        for phase,calls,n,expected in (
            ("study",624,34,"1a02ff6c9872476c75afab0b0937747ff185d042e914632dc2ceebd7d4b6f0dd"),
            ("wording",636,29,"f17ea38aec5caa37449ec4110521e8e848ba54df45667852d96d4fe8e29053e7")):
            jobs,_ = crossread.plan(ROOT/"reports","receipt-"+phase)
            plan = audit.inventory(jobs,phase)
            self.assertEqual((plan["presentations"],plan["calls"],plan["sha256"]),(864,calls,expected))
            self.assertEqual(len(plan["two_notes"]),n)
            index = {(o["story"],o["branch"],o["cutoff"],o["policy"]):j for j in jobs for o in j["occurrences"]}
            self.assertEqual(len(index),864)
            for q,correct in (("any",("tile","slate")),("first",("slate","slate")),("peer",("tile","tile"))):
                for t,word in zip(audit.DATES,correct,strict=True):
                    for p in audit.ORDERS:
                        job = index["roof",q,t,p]
                        self.assertEqual(job["gold"]["claims"][0]["value"],word)
                        payload,links = audit.context(*job["args"])
                        self.assertEqual([r["reporter"] for r in payload["reports"]],["Arin","Ada"])
                        label = "R1" if word=="slate" else "R2"
                        self.assertEqual(job["gold"]["claims"][0]["proofs"],[[links[label]]])
            changed = deepcopy(index["roof","any","swapped","reverse"])
            changed["gold"]["claims"][0]["value"]="tile"
            with self.assertRaisesRegex(ValueError,"Reference"):
                audit.check_header(changed,"roof","any","swapped",audit.verify_primary.design())

    def test_choice_patterns_and_missing_answers(self):
        plans = {"a":["R1","R2"],"b":["R2","R1"],"c":["R1","R2"],"d":["R2","R1"]}
        plan = dict(scheduled=sorted(plans),two_notes=plans)
        cells = {}
        for s,sequence in zip(plans,("2121","1122","1122","21-?"),strict=True):
            for q in audit.QUESTIONS:
                for i,(p,t) in enumerate(audit.FOUR):
                    src = sequence[i] if q=="any" else audit.wanted(q,t)[-1]
                    correct = None if src=="?" else src==audit.wanted(q,t)[-1]
                    cells[s,q,t,p] = dict(choice=src,citation=correct)
                    if p=="returned":
                        cells[s,q,t,"valid_first"]=cells[s,q,t,p]
        choices = audit.patterns(cells,plan)
        self.assertEqual(choices["any"]["groups"]["order_only"],["b","c"])
        self.assertEqual(choices["any"]["groups"]["incomplete"],["d"])
        self.assertEqual(choices["any"]["two_notes"]["first_displayed"],["c"])
        self.assertEqual(choices["any"]["two_notes"]["last_displayed"],["b"])
        counted = audit.counts(cells,plan,"citation")
        self.assertEqual(counted["all"]["four"]["passed"],["a"])
        self.assertEqual(counted["names"]["four"]["passed"],sorted(plans))
        self.assertEqual(counted["any"]["by_dates"]["swapped"]["orders"]["reverse"]["unresolved"],["d"])
        self.assertEqual(counted["any"]["by_dates"]["recorded"]["vs_returned"]["reverse"]["gains"],["b","c"])

    def test_roof_display(self):
        jobs,_ = crossread.plan(ROOT/"reports","receipt-study")
        frames = show_order.frame_data(jobs)
        self.assertEqual(len(frames),18)
        for (q,t,p),frame in frames.items():
            self.assertEqual(frame["days"]["R1"],"August 15" if t=="recorded" else "August 17")
            self.assertEqual(frame["source"],audit.wanted(q,t))
            self.assertIn("slate",frame["evidence"][0 if p=="returned" else -1]["text"])
            item = dict(value="<test>",proof="&",correct=None,call=0,count=0,unresolved=48,source_count=0,four=0,four_source=0)
            frame["results"] = dict(qwen=item,ministral=item)
        html = show_order.render(frames).decode()
        self.assertIn("default-src 'none'",html)
        self.assertNotIn("<test>",html)
        self.assertEqual(html.count("&lt;test&gt;"),36)
        self.assertEqual(html.count("<div data-frame="),18)
        self.assertEqual(html.count("<table data-table="),6)

    def test_recorded_answer_and_source_counts(self):
        frames = show_order.example(ROOT/"reports")
        for model,source,exact,joint in (("qwen",[47,40,23,44],[41,34,20,38],(15,13)),
                                         ("ministral",[47,39,43,42],[36,31,36,36],(33,27))):
            cells = [frames["any",t,p]["results"][model] for t in ("recorded","swapped")
                     for p in ("returned","reverse")]
            self.assertEqual([v["count"] for v in cells],exact)
            self.assertEqual([v["source_count"] for v in cells],source)
            self.assertEqual({(v["four_source"],v["four"]) for v in cells},{joint})

    def test_prior_requests_match_fresh_stub_with_failures(self):
        jobs,binary = crossread.plan(ROOT/"reports","receipt-study")
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            crossread.generate(Stub(root),jobs,root)
            data = crossread.analyze(jobs,crossread.BASE,root,binary)
            old = json.loads((ROOT/"reports/readers-goal-study/comparison.json").read_bytes())
            previous = old["readers"]["qwen"]["grades"]
            answers = audit.load_records(root,"answers")
            cells,checks = audit.responses(jobs,data,answers,previous)
            self.assertEqual((checks["n"],checks["distinct"]),(288,213))
            self.assertEqual(len(cells),864)
            self.assertEqual(sum(x["exact"] for x in cells.values()),0)
            self.assertTrue(all(x["choice"]=="-" for x in cells.values()))
            self.assertTrue(checks["answer"])
            answers[0]["result"]["shown"].reverse()
            with self.assertRaisesRegex(ValueError,"response"):
                audit.responses(jobs,data,answers,previous)
