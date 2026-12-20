"""Round-trip the real synthetic pilot into the standalone evidence viewer."""
from html.parser import HTMLParser
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import pair_review as review


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.external = []
        self.ids = set()
        self.data = ""
        self.capture = False

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if "src" in props or "href" in props:
            self.external.append(tag)
        if "id" in props:
            if props["id"] in self.ids:
                raise ValueError("Repeated element ID")
            self.ids.add(props["id"])
        if tag == "script":
            self.capture = props.get("id") == "dataset"

    def handle_data(self, data):
        if self.capture:
            self.data += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.capture = False


class ViewerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = review.dataset(review.HERE.parent/"reports", ["pilot"])

    def test_context_and_scores_survive_escaping(self):
        message = "synthetic </script><script> & <"
        html = review.render(dict(self.payload, test=message)).decode("utf-8")
        self.assertNotIn(message, html)
        self.assertIn("default-src 'none'", html)
        page = Page()
        page.feed(html)
        self.assertFalse(page.external)
        self.assertTrue({"phase","policy","model","totals","search","columns","early","late"} <= page.ids)
        self.assertEqual(json.loads(page.data),dict(self.payload, test=message))

    def test_look_up_each_pilot_presentation(self):
        group = self.payload["phases"]["pilot"]
        self.assertEqual((len(group["items"]),len(group["library"])),(4,95))
        count = 0
        joint = {model: [] for model in ("qwen","ministral")}
        for story in group["items"]:
            for branch in story["variants"].values():
                for t,q in branch["questions"].items():
                    self.assertEqual(set(q["policies"]), set(self.payload["policies"]))
                    for p, route in q["policies"].items():
                        request = group["library"][str(route["call"])]
                        self.assertEqual(request["payload"]["question"], story["questions"][t])
                        if route["literal"]:
                            self.assertIn(q["source"],request["labels"].values())
                        if p == "returned":
                            self.assertEqual([h["unit"] for h in q["hits"]],route["order"])
                        if p == "valid_only":
                            self.assertEqual([h["unit"] for h in q["hits"] if h["valid"]],route["order"])
                        count += len(request["replies"])
            for model,passed in joint.items():
                calls = [story["variants"][b]["questions"]["late"]["policies"]["valid_only"]["call"]
                         for b in ("disagree","correction")]
                if all(group["library"][str(n)]["replies"][model]["cited"] for n in calls):
                    passed.append(story["name"])
        self.assertEqual(count,16*2*8*2)
        self.assertEqual(joint,{"qwen":["walk"],"ministral":["walk"]})

    def test_citation_limits_follow_the_displayed_labels(self):
        phase = self.payload["phases"]["pilot"]
        path = review.HERE.parent/"reports/readers-pilot/limits.json"
        limits = json.loads(path.read_text("utf-8"))
        for p in self.payload["policies"]:
            blocked = []
            for item in phase["items"]:
                pair = [item["variants"][k]["questions"]["late"] for k in ("disagree","correction")]
                if any(q["source"] not in phase["library"][str(q["policies"][p]["call"])]["labels"].values()
                       for q in pair):
                    blocked.append(item["name"])
            self.assertEqual(sorted(blocked),limits["policies"][p]["pair"]["no_label"])

    def test_require_writers_to_use_the_main_study(self):
        with self.assertRaisesRegex(ValueError, "Writer controls"):
            review.dataset(Path("."),["pilot"],True)
        with self.assertRaisesRegex(ValueError, "unique studies"):
            review.dataset(Path("."),["pilot","pilot"])
