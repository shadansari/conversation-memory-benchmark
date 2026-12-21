"""Test the isolated check without handing it a grade table or a request-to-answer assignment."""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import quick_archive as pack
import quick_check as check


class StandaloneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.folder = Path(cls.tmp.name)/"memory-check"
        with zipfile.ZipFile(BytesIO(pack.generate(ROOT/"reports"))) as z:
            z.extractall(cls.tmp.name)
        cls.records,cls.cases,cls.stories,cls.complete,cls.absent = check.recount(cls.folder)

    def test_counts_from_raw_journals_and_public_operations(self):
        paths = {p.name for p in self.folder.iterdir()}
        self.assertEqual(paths,{"README.md","LICENSE","DATA-LICENSE.md","SHA256SUMS","check.py","requests.json",
                                "public.json","run.json","graphiti.jsonl.gz","qwen-calls.jsonl.gz","qwen-answers.jsonl.gz",
                                "ministral-calls.jsonl.gz","ministral-answers.jsonl.gz"})
        s = check.summarize(self.records,self.stories,self.complete,self.absent)
        self.assertEqual(s["failed"],[("weather","agree")])
        d = s["evidence"]["disagree"]
        self.assertEqual([d[k] for k in ("start","kept","lost","blocked")],[46,22,24,20])
        self.assertEqual(s["groups"]["complete"]["ministral"]["both"],[13,14])
        self.assertEqual(s["groups"]["complete"]["qwen"]["both"],[38,20])
        self.assertIsNone(self.records["roof","disagree","filtered"]["qwen"]["correct"])
        self.assertEqual(sum(len(r[m]["calls"])==2 for r in self.records.values() for m in check.MODELS),12)

    def test_changed_text_and_sender_must_change_the_recovered_answer(self):
        ops = deepcopy(self.cases["chime","disagree"]["operations"])
        self.assertEqual(check.parse(ops),("disagree",("bronze",ops[1]["id"])))
        ops[2]["author"] = ops[1]["author"]
        self.assertEqual(check.parse(ops),("correction",("copper",ops[2]["id"])))
        ops[2]["text"] = ops[2]["text"].replace("copper","silver")
        self.assertEqual(check.parse(ops)[1][0],"silver")
        ops[2]["text"] = ops[2]["text"].replace("chime","bell")
        with self.assertRaises(ValueError):
            check.parse(ops)

    def test_disagreeing_repeated_replies_or_a_changed_source_map_stop_the_check(self):
        row = next(r for r in self.records.values() if len(r["qwen"]["calls"])==2)
        manifest = json.loads((self.folder/"requests.json").read_bytes())
        idx = check.reader_index(self.folder,"qwen")
        def lookup(labels):
            return check.find(idx,manifest["models"]["qwen"],manifest["template"],row["display"],labels)
        duplicate = lookup(row["labels"])
        with self.assertRaisesRegex(ValueError,"Missing request"):
            lookup({"different":"R1"})
        matches, = [v for v in idx.values() if [x["call"] for x in v]==duplicate["calls"]]
        matches[1]["reply"] = dict(action="unknown",claims=[],changed=True)
        with self.assertRaisesRegex(ValueError,"different replies"):
            lookup(row["labels"])
