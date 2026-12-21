"""Same questions after two opening changes, with absent displays and ungraded replies kept separate."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import cue_evidence
import cue_read
from verify_cues import messages


class ReadCueTests(unittest.TestCase):
    def test_joint_grade_with_a_missing_graph_and_a_malformed_reply(self):
        stories = ["x","y","z","w"]
        cells = dict.fromkeys(product(stories,cue_read.BRANCHES,cue_read.VERSIONS,cue_read.POLICIES),True)
        cells["x","disagree","plain","valid_only"] = False
        cells["y","correction","plain","valid_only"] = None
        cells["w","disagree","plain","valid_only"] = False
        cells["w","correction","plain","valid_only"] = None
        for p in cue_read.POLICIES:
            del cells["z","correction","plain",p]
        r = cue_read.scores(cells,stories)
        self.assertEqual(r["both"]["paired"]["valid_only"]["n"],4)
        pair = r["plain"]["paired"]
        self.assertEqual(pair["valid_only"]["missing"],["z"])
        self.assertEqual(pair["valid_only"]["unresolved"],["y"])
        self.assertEqual(pair["change"]["losses"],["w","x"])
        self.assertEqual(pair["change"]["scoreable"],2)
        self.assertEqual(r["plain"]["disagree"]["valid_only"]["observed"],4)
        del cells["x","disagree","plain","returned"]
        with self.assertRaisesRegex(ValueError,"one policy"):
            cue_read.scores(cells,stories)

    def test_validation_from_words_and_senders_without_the_key(self):
        rows = list(cue_evidence.public_messages())
        self.assertEqual(len(rows),384)
        original = messages(rows)
        for s in {r["story"] for r in rows}:
            for b in cue_read.BRANCHES:
                self.assertEqual(original[s,"both",b],original[s,"plain",b])
            self.assertNotEqual(original[s,"both","disagree"][3],original[s,"both","correction"][3])
        changed = deepcopy(rows)
        changed[0]["first"]["text"] += " But I am uncertain."
        with self.assertRaisesRegex(ValueError,"beyond the openings"):
            messages(changed)
