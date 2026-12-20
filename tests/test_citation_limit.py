"""Exercise missing, incompatible, unavailable and scoreable paired inputs."""
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "integrations"))
import citation_limit


class BoundTests(unittest.TestCase):
    def test_visible_proof_and_missing_are_distinct(self):
        cases = {
            s: [("disagree","late"), ("correction","late")]
            for s in ("ok", "unavailable", "label", "value", "absent")
        }
        prompts = {}
        for s in cases:
            for i,(branch,t) in enumerate(cases[s]):
                if s == "unavailable" and i:
                    continue
                key = s,branch,t,"arm"
                prompts[key] = dict(request=s, value="A", label="R1")
                if i:
                    if s == "label":
                        prompts[key]["label"] = "R2"
                    if s == "absent":
                        prompts[key]["label"] = None
                    if s == "value":
                        prompts[key]["value"] = "B"
        cells = {k:dict(visible=True, cited=False) for k in prompts}
        result = citation_limit.group(prompts,{"stub":cells},cases,"arm")
        self.assertEqual((result["scheduled"],result["observed"],result["ceiling"],result["visible_ceiling"]),
                         (5,4,1,3))
        self.assertEqual(result["missing"],["unavailable"])
        self.assertEqual(result["no_label"],["absent"])
        self.assertEqual(result["incompatible"],["label","value"])
        self.assertEqual(result["incompatible_value"],["value"])
        self.assertEqual(result["readers"]["stub"]["visible_exception"],["value"])
        self.assertEqual(result["possible"],["ok"])
        for r in cells.values():
            r["cited"] = True
        with self.assertRaisesRegex(ValueError, "label"):
            citation_limit.group(prompts,{"stub":cells},cases,"arm")

    def test_input_key_excludes_hidden_map(self):
        entries = [dict(request="X", value="A", label="R1"),
                   dict(request="X", value="A", label="R2")]
        self.assertTrue(citation_limit.collision(entries, True))
        self.assertFalse(citation_limit.collision(entries, False))
        entries[1]["request"] = "Y"
        self.assertFalse(citation_limit.collision(entries, True))

    def test_hidden_id_cannot_be_cited(self):
        # Same visible reporter, same time and same text. The hidden ID alone changes.
        docs = {s:dict(id=s, author="Una", at="2031-08-16T12:00:00Z", text="A") for s in ("first", "second")}
        gold = dict(action="answer", reason="answer", claims=[dict(speaker="",value="A",proofs=[["first"]])],
                    allowed=list(docs), blocked=[], eligible=["first"], late=[], canaries=[], protected=[])
        jobs = []
        for s in docs:
            args = ("full", dict(at="2031-08-20T14:00:00Z",reader="Bex",text="Which?"),
                    dict(zone="UTC"), {s:docs[s]}, [])
            signature = citation_limit.crossread.request_hash(args, citation_limit.crossread.BASE)
            jobs.append(dict(args=args, headers=[s], digest=signature, docs=docs, gold=gold,
                             occurrences=[dict(section="matched", policy="p", story="story",
                                               branch=s, cutoff="late")]))
        a, b = map(citation_limit.target,jobs)
        self.assertEqual(a["request"],b["request"])
        self.assertEqual((a["label"],b["label"]),("R1",None))
        class Guess:
            calls = [None]

            def complete(self, request):
                response = dict(action="answer", claims=[dict(speaker="", value="A", sources=["first"])])
                return dict(choices=[dict(message=dict(content=json.dumps(response)),finish_reason="stop")])

        attempt = citation_limit.crossread.answer(Guess(),*jobs[1]["args"])
        result = citation_limit.assess(attempt["reply"],gold,docs)
        self.assertIs(result["visible"], True)
        self.assertIs(result["citations"], False)
        jobs[1]["occurrences"][0]["story"] = "different"
        with self.assertRaisesRegex(ValueError, "across situations"):
            citation_limit.index(jobs,"matched")

    def test_pilot_ceiling_and_observed_answers(self):
        data = citation_limit.build(ROOT/"reports","pilot")
        self.assertEqual(data["policies"]["returned"]["pair"]["ceiling"],4)
        case = data["policies"]["valid_only"]["pair"]
        self.assertEqual(case["possible"],["walk"])
        self.assertEqual(case["visible_ceiling"],4)
        row = data["filtering"]["disagree"]["late"]
        self.assertEqual(set(row["removed_and_lost"]),{"quilt","recital","regatta"})
        for model, changes in row["readers"].items():
            self.assertEqual(set(changes["blocked_regression"]),set(case["no_label"]))
            self.assertEqual(case["readers"][model]["passed"],1)
