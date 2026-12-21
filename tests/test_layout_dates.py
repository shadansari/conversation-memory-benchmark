"""Re-pair actual displays by their content, independently of layout names or date assignments."""
from collections import Counter,defaultdict
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
from export_displays import capture
import layout_dates
from verify_displays import grade


class LayoutDateTests(unittest.TestCase):
    def test_pair_requests_with_dates_hidden(self):
        records,_ = capture(ROOT/"reports","layout")
        groups = defaultdict(list)
        for record in records.values():
            item = record["display"]
            a,b = item["reports"]
            self.assertNotEqual(a["received"],b["received"])
            later = max((a,b),key=lambda x:x["received"])
            question = item["question"]
            task = "any" if "from any contributor," in question else "named"
            if task=="named":
                who = "from "+later["reporter"]+","
                self.assertIn(who,question)
                question = question.replace(who,"from * ,")
            hidden = dict(item,question=question,reports=[dict(h,received=None) for h in (a,b)])
            signature = json.dumps([hidden,record["labels"]],sort_keys=True)
            groups[task,signature].append(record)
        self.assertEqual(len(groups),544)
        data = json.loads((ROOT/"reports/readers-layout/comparison.json").read_bytes())
        for model,reader in data["readers"].items():
            outcomes = defaultdict(list)
            for (task,_),pair in groups.items():
                left,right = pair
                top,bottom = [n["reports"][0] for n in left["display"]["evidence"]]
                h = [a["label"] for a in left["display"]["reports"]].index(bottom)+1
                story = left["uses"][0]["story"]
                self.assertEqual(story,right["uses"][0]["story"])
                self.assertEqual([a["received"] for a in left["display"]["reports"]],
                                 [a["received"] for a in reversed(right["display"]["reports"])])
                picks,scores = [],[]
                for item in pair:
                    headers = item["display"]["reports"]
                    later = max(headers,key=lambda a:a["received"])
                    mapping = {v:k for k,v in item["labels"].items()}
                    key = (item["labels"][later["label"]],item["target"]["answer_key"],later["reporter"])
                    reply = item["readers"][model]["result"]
                    scores.append(grade(reply,key))
                    claim = reply["reply"]["claims"]
                    picks.append(mapping.get(claim[0]["sources"][0]) if claim else None)
                self.assertTrue(all("ungraded" not in r for r in scores))
                if None in picks:
                    result = "invalid"
                elif picks[0]==picks[1]:
                    result = "last" if picks[0]==bottom else "first"
                else:
                    result = "later" if all("citation_only" in s for s in scores) else "earlier"
                outcomes[task,f"{bottom}-{h}",story].append((result,all("cited" in s for s in scores)))
            stats = layout_dates.summarize(reader["rows"],data["plan"]["stories"])
            self.assertEqual(len(outcomes),272)
            for goal,cells in stats.items():
                for layout,row in cells.items():
                    totals = Counter()
                    for story in data["plan"]["stories"]:
                        values = outcomes[goal,layout,story]
                        self.assertEqual(len(values),2)
                        results,exact = zip(*values)
                        totals.update(results)
                        totals["exact"] += sum(exact)
                        totals["four_exact"] += all(exact)
                        totals["four"] += results==("later","later")
                        totals["fixed_last"] += results==("last","last")
                    self.assertEqual(totals,Counter(row))

    def test_ungraded_and_wrong_swaps(self):
        missing = dict(status="incomplete",citation=None,exact=None,choice=None)
        a = dict(status="scored",citation=False,exact=False,choice="R2")
        b = dict(a,choice="R1")
        self.assertEqual(layout_dates.pair(a,b,"R1","R2"),"earlier")
        self.assertEqual(layout_dates.pair(a,missing,"R1","R2"),"open")
        self.assertEqual(layout_dates.pair(a,dict(b,choice="?"),"R1","R2"),"invalid")
        with self.assertRaisesRegex(ValueError,"wrong date"):
            layout_dates.pair(a,a,"R1","R2")
