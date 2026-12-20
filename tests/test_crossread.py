"""Exercise both encoders, matching, request reuse and replay with no model or network."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import attribution as at
import crossread as cr
import host
from test_reader_replay import Stub
from membench.fixtures import iso, public
from membench.oracle import keys


def jobs_for_one_item():
    bank = cr.Bank()
    for ep in at.corpus()[:5]:
        docs = {r["id"]: public(r) for r in ep["ops"] if r["op"] == "put"}
        hits = [dict(text=r["text"], sources=[rid], valid_at=r["at"],
                     invalid_at=None, unmapped=0) for rid, r in docs.items()]
        for q in ep["ops"][3:]:
            choices = at.choices(public(q), public(ep["ops"][0]), docs, hits, iso(q["target"]["before"]))
            for policy, args in choices.items():
                bank.add(args, docs, keys(ep)[q["id"]], "matched", ep["name"], ep["variant"],
                         ep["groups"][q["id"]], q["id"], policy)
    return bank.ordered()


class CrossReadTests(unittest.TestCase):
    def test_authenticated_replay(self):
        jobs = jobs_for_one_item()
        self.assertLess(len(jobs), 80)
        self.assertEqual(sum(len(j["occurrences"]) for j in jobs), 80)
        for name in cr.MODELS.values():
            with TemporaryDirectory() as td, redirect_stdout(StringIO()), patch.object(host, "MODEL", name):
                root = Path(td)
                model = Stub(root)
                cr.generate(model, jobs, root)
                stats = cr.analyze(jobs, name, root, "test")
                self.assertEqual(stats["calls"], len(jobs))
                self.assertEqual(stats["occurrences"], 80)
                self.assertEqual(set(stats["sections"]["matched"]["joint"]), set(at.POLICIES))
                for row in stats["sections"]["matched"]["joint"].values():
                    self.assertEqual((row["passed"], row["n"], row["vs_returned"]["neither"]), (0, 1, 1))
                cr.policies.portable(root, root / "bundle", stats)
                cr.policies.verify(root / "bundle", cr.analyze(jobs, name, root / "bundle", "test"))
                other = cr.ALT if name == cr.BASE else cr.BASE
                with self.assertRaisesRegex(ValueError, "Input changed"):
                    cr.analyze(jobs, other, root, "test")
                result = root / "bundle" / "answers.jsonl.gz"
                result.write_bytes(result.read_bytes() + b"x")
                with self.assertRaisesRegex(ValueError, "receipt changed"):
                    cr.policies.verify(root / "bundle", stats)

    def test_answer_key_and_reporter_keep_jobs_separate(self):
        j = jobs_for_one_item()[0]
        bank = cr.Bank()
        def insert(gold, docs):
            bank.add(j["args"], docs, gold, "test", "story", "a", "early", "id", "policy")
        insert(j["gold"], j["docs"])
        insert(j["gold"], j["docs"])
        insert(dict(j["gold"], reason="other"), j["docs"])
        insert(j["gold"], {k: dict(v, author="Different") for k, v in j["docs"].items()})
        self.assertEqual(len(bank.ordered()), 3)

    def test_gain_and_loss_include_unresolved(self):
        rows = []
        for story in ("one", "two", "three", "four"):
            for branch in at.BRANCHES:
                for policy in at.POLICIES:
                    ok = story == "one" or (policy, story) in {("returned","two"), ("full","three")}
                    value = None if story == "four" else ok
                    rows.append(dict(policy=policy, story=story, branch=branch, cutoff="late", visible=value,
                                     proof=value, answerable=True))
        joint = cr.matched(rows)["joint"]
        self.assertEqual(joint["full"]["vs_returned"],
                         dict(both=1, gained=["three"], lost=["two"], neither=1))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            cr.matched(rows + rows[:1])
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            cr.matched(rows[:-1])
