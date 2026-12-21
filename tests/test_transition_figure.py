"""Test the offline figure without launching a browser or accessing model files."""
from collections import Counter
from pathlib import Path
from html.parser import HTMLParser
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"integrations"))
import transition_figure as figure


class FigureParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links = set(), []
        self.capture = False
        self.payload = ""

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if "id" in props:
            if props["id"] in self.ids:
                raise ValueError("Duplicate element ID")
            self.ids.add(props["id"])
        self.links.extend(props[k] for k in ("href","src") if k in props)
        if tag == "script":
            self.capture = props.get("id") == "dataset"

    def handle_data(self, data):
        if self.capture:
            self.payload += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.capture = False


class Changes(unittest.TestCase):
    def test_roundtrip(self):
        message = "synthetic </script><script> ' & < >"
        data = {"study":{"items":[message]}}
        page = figure.render(data).decode("utf-8")
        self.assertNotIn(message,page)
        self.assertIn("default-src 'none'",page)
        parser = FigureParser()
        parser.feed(page)
        self.assertEqual(json.loads(parser.payload),data)
        self.assertTrue({"dataset","filter","scope","tiles","phase","model","rule","detail","weight","mixture","mixreset"} <= parser.ids)
        self.assertEqual(parser.links,["paired.html"])

    def test_unavailable_sources(self):
        messages = [{"id":"first"},{"id":"last"}]
        reply = dict(shown=["last"],call=3,reply={"action":"clarify","claims":[]})
        for grades in (dict(exact=True),dict(exact=False,article=True)):
            with self.assertRaisesRegex(ValueError,"Impossible"):
                figure.extract(reply,messages,1,grades,grades["exact"])
        record = figure.extract(reply,messages,1,dict(exact=False),False)
        self.assertFalse(record["label"])
        with self.assertRaisesRegex(ValueError,"Unknown display"):
            figure.extract(dict(reply,shown=["other"]),messages,1,dict(exact=False),False)
        for studies in ([],["study","study"],["wording"]):
            with self.assertRaisesRegex(ValueError,"original study"):
                figure.html(Path("."),studies)

    def test_count_each_question_once(self):
        parser = FigureParser()
        parser.feed((figure.HERE.parent/"reports/transitions.html").read_text("utf-8"))
        original = json.loads(parser.payload)["study"]
        self.assertEqual(len({row["id"] for row in original["items"]}),48)
        self.assertEqual(original["ties"]["complete"]["ministral"]["exact"],"19/37")
        self.assertEqual(original["ties"]["observed"]["ministral"]["exact"],"1/2")
        full = set(original["complete"])
        self.assertEqual({row["id"] for row in original["items"]}-full,{"weather"})
        self.assertEqual(original["complete_totals"]["ministral"]["exact"]["returned"],49)
        self.assertEqual(original["complete_totals"]["ministral"]["exact"]["valid_only"],50)
        for model in figure.MODELS:
            for rule in figure.LEVELS:
                counts = Counter()
                for row in original["items"]:
                    scores = [tuple(cell["grades"][rule] for cell in row["result"][b][model])
                              for b in figure.BRANCHES]
                    for first,second in scores:
                        counts["returned"] += first is True
                        counts["valid_only"] += second is True
                        counts["unknown"] += None in (first,second)
                        counts["gain"] += first is False and second is True
                        counts["loss"] += first is True and second is False
                    counts["swaps"] += scores==[(True,False),(False,True)]
                expected = original["totals"][model][rule]
                self.assertEqual(dict(counts),{k:expected[k] for k in counts})
                if rule=="exact" and model=="ministral":
                    self.assertEqual((counts["returned"],counts["valid_only"],counts["swaps"]),(50,50,11))
                    self.assertEqual(counts["gain"]+counts["loss"],40)
