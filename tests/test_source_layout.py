"""Citations must decode to the same source under both labelings and both header orders."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import crossread
import export_displays
import source_layout as layout
from test_reader_replay import Stub


class Later(Stub):
    """A control that sees only the wire request. It follows receipt time even on the named question."""
    def http(self,route,body):
        show = json.loads(json.loads(body)["messages"][1]["content"])
        latest = max(show["reports"],key=lambda r:r["received"])
        reply = dict(action="answer",claims=[dict(value="?",speaker="",sources=[latest["label"]])])
        return dict(usage=dict(completion_tokens=1,prompt_tokens=1),
                    choices=[dict(finish_reason="stop",message=dict(content=json.dumps(reply)))])


class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jobs,cls.binary = crossread.plan(ROOT/"reports","layout")
        cls.original,_ = layout.earlier(ROOT/"reports")

    def test_all_three_factors_vary_independently(self):
        plan = layout.inventory(ROOT/"reports",self.jobs)
        self.assertEqual((len(plan["stories"]),plan["calls"],plan["controls"]),(34,1088,272))
        self.assertEqual(plan["sha256"],"789945971645c1cfd7c2127d0aeb3edaa1abdbbacf51477c79dfdf35adc943c5")
        cells = {}
        for job in self.jobs:
            link, = job["occurrences"]
            if link["story"]=="chime" and link["branch"]=="any" and link["cutoff"]=="swapped":
                row = export_displays.request(job,layout)
                show,mapping = row["display"],row["labels"]
                n,h,l = key = layout.locate(show,mapping)
                self.assertNotIn(key,cells)
                self.assertEqual(show["reports"][h-1]["reporter"],"Ilia")
                self.assertIn("bronze",show["evidence"][n-1]["text"])
                self.assertEqual(show["evidence"][n-1]["reports"],[l])
                cells[key] = mapping[l]
        self.assertEqual(set(cells),set(layout.LAYOUTS))
        self.assertEqual(len(set(cells.values())),1)

    def test_renumbering_must_reach_every_link_and_leave_every_word_intact(self):
        base = self.original["chime","any","swapped",1]
        show,labels = layout.reader.context(*base["args"])
        for field in ("links","owner","word","key"):
            altered = deepcopy(show)
            mapping = labels.copy()
            if field=="links":
                altered["evidence"][0]["reports"] = ["R2"]
            elif field=="owner":
                altered["reports"][0]["reporter"] = "Ravi"
            elif field=="word":
                altered["evidence"][0]["text"] = "other"
            else:
                mapping["R1"] = mapping["R2"]
            with self.assertRaisesRegex(ValueError,"relabeling"):
                layout.check_display(altered,mapping,base,1,"R1")

    def test_ordinary_model_transport_and_replay_under_every_label(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            crossread.generate(Later(root),self.jobs,root,layout)
            data = crossread.analyze(self.jobs,crossread.BASE,root,self.binary,view=layout)
            self.assertEqual(data["calls"],1088)
            answers = layout.crossread.load_records(root,"answers")
            for job,entry in zip(self.jobs,answers,strict=True):
                expected = job["gold"]["claims"][0]["proofs"][0]
                claim, = entry["result"]["reply"]["claims"]
                self.assertEqual(claim["sources"],expected)
