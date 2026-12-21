"""A failed graph and an interrupted prefix are outside the completed journals."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import inference_usage as usage


class UsageTests(unittest.TestCase):
    def test_incomplete_metadata_cannot_erase_an_attempt(self):
        failed = dict(collection=dict(planned=2,completed=1,original_calls=3,
                                      failures=[dict(calls=[dict(id=1)])]))
        self.assertEqual(usage.prefixes(failed,2),([dict(id=1)],[]))
        with self.assertRaisesRegex(ValueError,"Failure accounting"):
            usage.prefixes(failed,3)
        prefix = dict(sessions=[dict(session=1,recorded_calls=3)],
                      interruptions=[dict(session=1,unscored_calls=[dict(id=3)])])
        self.assertEqual(usage.prefixes(prefix,2),([],[dict(id=3)]))
        prefix["interruptions"][0]["unscored_calls"] = [dict(id=2)]
        with self.assertRaisesRegex(ValueError,"Unscored"):
            usage.prefixes(prefix,2)

    def test_transport_errors_and_output_limits(self):
        attempt = dict(seconds=1.251,finish="length",
                       usage=dict(prompt_tokens=33,completion_tokens=67,total_tokens=100))
        error = dict(error="Transport",seconds=0.0002)
        counts = usage.measure([attempt,error])
        self.assertEqual(counts,dict(attempts=2,input=33,output=67,errors=1,limited=1,
                                     missing_usage=1,ticks=12512))
        attempt["usage"]["total_tokens"] = 101
        with self.assertRaisesRegex(ValueError,"Inconsistent"):
            usage.measure([attempt])

    def test_three_manifests_cover_the_recorded_main_schedule(self):
        data = usage.build(ROOT/"reports")
        t = data["totals"]
        self.assertEqual(t["main"]["attempts"],2385+2*1461)
        self.assertEqual(t["main"]["ticks"],94434050)
        self.assertEqual(t["interrupted"]["missing_usage"],11)
        self.assertEqual(data["records"]["study"]["failed"]["attempts"],6)
        self.assertEqual(data["records"]["writers/alternate"]["failed"]["attempts"],9)
        self.assertGreater(t["presentations"],t["readers"]["attempts"])
