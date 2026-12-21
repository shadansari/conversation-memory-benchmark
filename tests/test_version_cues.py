"""Only the two introductory sentences should change in the public operations."""
from collections import Counter
from copy import deepcopy
from itertools import permutations,product
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import collect
import version_cues as cues
from test_writer_check import make_records
from membench.fixtures import canonical,fingerprint,public


def mock_graphs(dest):
    episodes = cues.corpus()
    calls = make_records(dest,episodes)
    ledger = dict(version=1,planned=len(episodes),sessions=[1]*len(episodes),failures=[],
                  completed=len(episodes),original_calls=len(calls),
                  accepted=fingerprint([[ep["name"],ep["variant"]] for ep in episodes]))
    spec = dict(cues.design(episodes),collection=ledger,runtime_sha256="test")
    (dest/"run.json").write_text(canonical(spec))
    return cues.analyze(dest)


class VersionTests(unittest.TestCase):
    def test_balanced_order_and_exact_inputs(self):
        episodes = collect.cases("cues")
        self.assertEqual(fingerprint(episodes),"e5477e139defe3efb9754f2b6eee40fdba9732a521b0e6b870f33376995b0d03")
        positions,following = Counter(),Counter()
        original = {(ep["name"],ep["variant"]):ep for ep in cues.attribution.corpus()}
        for i in range(0,384,8):
            items = episodes[i:i+8]
            order = [(e["name"].split(".")[1],e["variant"]) for e in items]
            self.assertEqual(set(order),set(cues.CONDITIONS))
            positions.update(enumerate(order))
            following.update(zip(order,order[1:]))
            for e in items:
                s,v = e["name"].split(".")
                key = s,e["variant"]
                previous = deepcopy(original[key])
                for k in (1,2):
                    if v in ("plain",("final" if k==1 else "initial")):
                        previous["ops"][k]["text"] = previous["ops"][k]["text"].split(". ",1)[1]
                self.assertEqual(list(map(public,e["ops"])),list(map(public,previous["ops"])))
                self.assertEqual(cues.keys(e),cues.keys(original[key]))
        self.assertEqual(positions,Counter({k:6 for k in product(range(8),cues.CONDITIONS)}))
        self.assertEqual(following,Counter({k:6 for k in permutations(cues.CONDITIONS,2)}))
        altered = deepcopy(episodes[0])
        altered["ops"][2]["author"] = "someone else"
        with self.assertRaisesRegex(ValueError,"besides"):
            cues.check(original["chime",altered["variant"]],altered)

    def test_worker_only_replay(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder)
            data,packets,calls = mock_graphs(dest)
            self.assertEqual((len(calls),len(packets),data["completed"]),(768,384,384))
            for row in data["summary"].values():
                self.assertEqual(row["stories"],48)
                self.assertEqual(row["paired"],48)
                self.assertEqual(row["branches"]["disagree"]["late"]["direct"],dict(before=48,lost=48))
                self.assertEqual(row["branches"]["correction"]["late"]["direct"],dict(before=48,lost=0))
            cues.journal.bundle(dest,dest/"packed",data,replay=cues.analyze)
            cues.journal.verify(dest/"packed",data)
