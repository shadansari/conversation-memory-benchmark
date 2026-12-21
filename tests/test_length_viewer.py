"""Follow all displayed citations back to messages in the synthetic eight-report histories."""
from pathlib import Path
import json
import unittest

from test_pair_review import Page
import show_length


class LengthViewerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]/"reports"
        cls.page = Page()
        cls.page.feed(show_length.render(cls.root).decode("utf-8"))
        cls.cases = json.loads(cls.page.data)["cases"]

    def test_only_the_two_collected_settings_and_actual_pass_sets(self):
        self.assertTrue({"short","long","limit","replies","correct","evidence","messages"} <= self.page.ids)
        self.assertEqual(len(self.cases),16)
        steps = {"5": ("crowded", ("returned","valid_first","valid_only")),
                 "10": ("depth", ("returned","all_first","all_only"))}
        routes = ["returned","valid_first","valid_only"]
        count = 0
        for limit,(study,policies) in steps.items():
            path = self.root/("readers-"+study)/"comparison.json"
            saved = json.loads(path.read_text("utf-8"))["readers"]
            for case in self.cases:
                self.assertEqual(len(case["messages"]),8)
                for goal in ("named","any"):
                    query = case["queries"][goal]
                    for route,policy in zip(routes,policies):
                        replies = query["answers"][route]
                        self.assertEqual(set(replies),set(steps))
                        allowed = {query["notes"][i-1]["message"] for i in query["orders"][route][:int(limit)]}
                        for model in ("qwen","ministral"):
                            reply = replies[limit][model]
                            views = saved[model]["views"]
                            key = "disagree_"+goal
                            passes = (views[policy][key] if limit=="5" else views[key][policy])["passed"]
                            self.assertEqual(reply["count"],len(passes))
                            self.assertEqual(reply["cited"],case["name"] in passes)
                            self.assertTrue(all(s is None or s in allowed
                                                for c in reply["claims"] for s in c["sources"]))
                            count += 1
        self.assertEqual(count,384)

    def test_relay_switch_and_exact_wording(self):
        case = next(c for c in self.cases if c["name"]=="lanes")
        otis,jori = 2,6
        self.assertEqual([case["messages"][n-1]["author"] for n in [otis,jori]],["Otis","Jori"])
        for goal in ("named","any"):
            replies = case["queries"][goal]["answers"]["valid_first"]
            for reader in ("qwen","ministral"):
                response = replies["10"][reader]
                self.assertEqual(response["claims"][0]["sources"],[otis])
                self.assertEqual(response["cited"],goal=="named")
                short = replies["5"][reader]
                if goal=="any":
                    self.assertEqual(short["claims"][0]["sources"],[jori])
                    self.assertEqual(short["claims"][0]["value"],"four" if reader=="qwen" else "fourth")
                    self.assertEqual(short["cited"],reader=="qwen")
                else:
                    self.assertNotIn(otis,short["claims"][0]["sources"])
                    self.assertFalse(short["cited"])
