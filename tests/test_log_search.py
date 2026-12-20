"""Raw-message retrieval controls have no access to evaluation labels."""
import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import log_search as log


class LogSearchTest(unittest.TestCase):
    def test_weight_example(self):
        # Both texts have length three. Red occurs in one document, twice there.
        values = log.scores(["RED blue red", "green blue green"], "red RED?")
        self.assertAlmostEqual(values[0], math.log(2) * (2.2 * 2)/(2 + 1.2), places=11)
        self.assertEqual(values[1], 0)
        self.assertEqual(log.terms("MiNa's 2nd-Place!"), ["mina","s","2nd","place"])
        self.assertEqual(log.scores(["x y","x"],"unmatched"), [0.0,0.0])

    def test_public_only_and_exact_names(self):
        ep = log.corpus()[0]
        with self.assertRaisesRegex(ValueError, "public messages"):
            log.rank(ep["ops"][1:9], "Anything?")
        messages = [log.public(op) for op in ep["ops"][1:9]]
        sample = [dict(m,author=a,text="draw a dog") for m,a in zip(messages,("Li","Liv","Li","Liv"))]
        results = log.rank(list(reversed(sample)), "From LI?")
        self.assertEqual(results["recent_author"], [sample[2]["id"], sample[0]["id"]])
        self.assertEqual(results["bm25_author"], results["recent_author"])
        self.assertEqual(results["recent"], [r["id"] for r in reversed(sample)])
        self.assertEqual(log.rank(sample,"From any contributor?")["bm25"], results["recent"])
        with self.assertRaisesRegex(ValueError, "Ambiguous contributor"):
            log.rank(sample,"Li and Liv?")
        with self.assertRaisesRegex(ValueError, "receipt order"):
            log.rank(sample + sample[:1],"Which?")

    def test_complete_schedule(self):
        out = log.build()
        self.assertEqual(out, json.loads(log.RESULT.read_text("utf-8")))
        self.assertEqual(len(out["rows"]), 64)
        for row in out["rows"]:
            for p in ("recent","bm25"):
                self.assertEqual(row["any"]["order"][p],row["any"]["order"][p+"_author"])
                selected = row["named"]["order"][p+"_author"]
                self.assertIn(len(selected),(3,4))
                self.assertEqual(selected,[s for s in row["named"]["order"][p] if s in selected])
                for goal in log.GOALS:
                    ids = row[goal]["order"][p]
                    self.assertEqual(len(set(ids)), 8)
                    self.assertEqual(row[goal]["ranks"][p],ids.index(row[goal]["source"])+1)
        results = out["results"]
        self.assertEqual(len(results["bm25"]["all_eight"]["passed"]["5"]), 16)
        self.assertEqual(len(results["bm25"]["disagreement_both"]["passed"]["1"]), 0)
        self.assertEqual(len(results["bm25_author"]["disagreement_both"]["passed"]["1"]), 6)
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            log.summary(out["rows"][:-1])
