"""Independently check that an exported display gives the same model request, rank and call."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import export_displays as ex


class DisplayTests(unittest.TestCase):
    def test_reconstruct_and_check_two_different_orders(self):
        records,rows = ex.capture(ROOT/"reports","goal-study")
        with TemporaryDirectory() as td:
            dest = Path(td)/"export"
            files = ex.export(dest,records,rows)
            with self.assertRaises(FileExistsError):
                ex.export(dest,records,rows)
            meta = json.loads((dest/"manifest.json").read_bytes())
            self.assertEqual(files,meta["files"])
            for name,details in files.items():
                self.assertEqual(details["sha256"],sha256((dest/name).read_bytes()).hexdigest())
            with (dest/"presentations.csv").open(newline="",encoding="utf-8") as f:
                exported = list(csv.DictReader(f))
            self.assertEqual(len(exported),1152)
            calls = [json.loads(raw) for raw in (dest/"calls.jsonl").read_bytes().splitlines()]
            self.assertEqual(len(calls),429)
            self.assertEqual(sum(len(r["uses"]) for r in calls),576)
            # Verify both wire payloads from the two exported files alone.
            pattern = meta["request_template"]
            for item in calls:
                self.assertNotIn("target",item["display"])
                for reply in item["readers"].values():
                    request = json.loads(json.dumps(pattern))
                    request["messages"][1]["content"] = json.dumps(item["display"],ensure_ascii=False)
                    request["model"] = reply["model"]
                    body = json.dumps(request,ensure_ascii=False).encode()
                    self.assertEqual(sha256(body).hexdigest(),reply["input_sha256"])
            check = [r for r in exported if r["story"]=="roof" and r["branch"]=="any"]
            for order,rank,label,word,passed in (("returned","2","R2","tile","1"),
                                                ("valid_first","1","R1","slate","0")):
                match = [r for r in check if r["policy"]==order]
                self.assertEqual(len(match),2)
                for r in match:
                    self.assertEqual((r["first_linked_word"],r["chosen"],r["value"],r["cited"]),
                                     (rank,label,word,passed))
                    self.assertEqual(calls[int(r["call"])-1]["labels"]["R2"],r["required_source"])
            calls[0]["display"]["question"] += " Changed."
            with self.assertRaisesRegex(ValueError,"differs"):
                ex.verify_request(pattern,calls[0])

    def test_unavailable_is_distinct_from_an_incorrect_or_ungraded_answer(self):
        records,rows = ex.capture(ROOT/"reports","study")
        with self.assertRaisesRegex(ValueError,"unique"):
            ex.inspect(records,rows,("weather","agree","late","returned"))
        gone = ex.inspect(records,rows,("chime","disagree","late","valid_only"))
        self.assertIsNone(gone["target"]["label"])
        self.assertTrue(all(x["cited"] is False for x in gone["scores"]))
        self.assertTrue(all(x["cited"] is None and x["citation_only"] is None
                            for x in rows if x["status"]!="scored"))
        self.assertEqual(sum(r["status"]!="scored" for r in rows),5)
        self.assertEqual(len(rows),239*2*8*2)
