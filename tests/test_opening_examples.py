"""Check the story-level examples in the opening-sentence comparison from the raw searches."""
from datetime import datetime
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import cue_evidence
import verify_cues
from receipts import load_records

FOLDER = ROOT/"reports/cues"


class OpeningExampleTests(unittest.TestCase):
    def test_four_wordings_and_two_changes_in_initial_coverage(self):
        rows = verify_cues.recount(FOLDER,cue_evidence.public_messages())
        self.assertEqual(len(rows),384)
        def stories(v,field):
            return {s for s,t,b,r in rows if b=="disagree" and t==v and r[field]}
        names = verify_cues.CUES
        common = set.intersection(*(stories(v,"before") for v in names))
        lost = set.intersection(*(stories(v,"lost") for v in names))
        no_label = set.intersection(*(stories(v,"lost_label") for v in names))
        self.assertEqual((len(common),len(lost),len(no_label)),(46,19,16))
        self.assertTrue(no_label<=lost<=common)
        self.assertEqual([len(common&stories(v,"lost")) for v in names],[24,22,27,27])
        self.assertEqual(stories("plain","before")-common,{"drive","fossil"})
        self.assertTrue(stories("plain","lost")<=common)
        self.assertEqual(stories("both","lost")-stories("plain","lost"),{"handle","loaf"})
        self.assertEqual(stories("plain","lost")-stories("both","lost"),{"clock","float","loom","tea","vase"})
        for v in names:
            corrections = {s for s,t,b,r in rows if t==v and b=="correction" and r["lost"]}
            self.assertEqual(corrections,{"stamp"} if v in ("both","final") else set())

    def test_chime_and_stamp_end_times_with_both_senders(self):
        index = {(r["story"],r["variant"]):r for r in load_records(FOLDER,"graphiti")
                 if r["op"]=="query" and r["story"].split(".")[0] in ("chime","stamp")}
        public = list(cue_evidence.public_messages())
        schedule = verify_cues.messages(public)
        for v in verify_cues.CUES:
            for branch in ("disagree","correction"):
                row = index["chime."+v,branch]
                a,b,query,_,_,second = schedule["chime",v,branch]
                self.assertEqual(row["id"],query)
                hits = row["hits"]
                bronze, = [h for h in hits if verify_cues.contains(h["text"],"bronze")]
                copper, = [h for h in hits if verify_cues.contains(h["text"],"copper")]
                self.assertEqual((bronze["sources"],copper["sources"]),([a],[b]))
                self.assertEqual(datetime.fromisoformat(bronze["invalid_at"]),datetime.fromisoformat(second))
                self.assertEqual([h for h in hits if verify_cues.active(h)],[copper])
                first = bronze if branch=="disagree" or v in ("final","plain") else copper
                self.assertEqual(hits[0],first)
            stamp = index["stamp."+v,"correction"]
            a,b,query,_,_,second = schedule["stamp",v,"correction"]
            self.assertEqual(stamp["id"],query)
            for word,source in (("acorn",a),("anchor",b)):
                hit, = [h for h in stamp["hits"] if verify_cues.contains(h["text"],word)]
                self.assertEqual(hit["sources"],[source])
                expected = {"acorn":None,"anchor":15} if v in ("both","final") else {"acorn":17,"anchor":None}
                end = hit["invalid_at"]
                self.assertEqual(datetime.fromisoformat(end).day if end else None,expected[word])
