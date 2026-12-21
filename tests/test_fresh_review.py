"""Synthetic test inputs for authoring and human review. Never use as independent evidence."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_pair_review import Page
import fresh_review as review


SAMPLE = {
    "format": "fictional-accounts/1",
    "fictional": True,
    "author": "Vina",
    "peer": "Perrin",
    "start": "2035-09-14",
    "finish": "2035-09-21",
    "question": "What color did Vina last report for the pennant at the opening of the Skiff Hall exhibit?",
    "original": "Opening day at Skiff Hall, and I wrote down a white pennant over the exhibit.",
    "change": "My entry for the pennant above the exhibit when Skiff Hall opened is navy.",
    "agreement": "The pennant was white at the opening of the exhibit in Skiff Hall.",
    "other": "I saw a navy pennant over the closing ceremony at Skiff Hall."
}


class FreshReviewTests(unittest.TestCase):
    def test_every_sender_and_receipt_contrast(self):
        items = review.questions([SAMPLE])
        self.assertEqual(len(items),10)
        by_key = {}
        for item in items.values():
            link, = item["links"]
            by_key[link["branch"],link["through"]] = item["content"]
        for branch in review.VARIANTS:
            first,last = [by_key[branch,t] for t in ("start","finish")]
            self.assertEqual(first["asked_at"],"2035-09-22T12:00:00Z")
            self.assertEqual(first["question"],"Use reports received through 2035-09-14 (UTC). "+SAMPLE["question"])
            self.assertEqual(dict(first,question=first["question"].replace("09-14","09-21")),last)
            self.assertTrue(first["first_message"].endswith(SAMPLE["original"]))
        for left,right in (("disagree","correction"),("other_event","own_other")):
            peer = by_key[left,"finish"]
            own = by_key[right,"finish"]
            self.assertTrue(peer["second_message"].startswith("Perrin · "))
            self.assertEqual(dict(peer,second_message=peer["second_message"].replace("Perrin","Vina")),own)

    def test_structure_checks_and_overlapping_histories(self):
        for change in (dict(fictional=False),dict(grade=True),dict(start="2034-02-30"),
                       dict(finish=SAMPLE["start"]),dict(peer="vina"),dict(author="V"),
                       dict(agreement=SAMPLE["change"]),dict(original=""),dict(peer="F · S"),
                       dict(other="Two\nparagraphs"),dict(question="What did Vina and Perrin say?")):
            with self.subTest(failing_field=list(change)),self.assertRaises(ValueError):
                review.questions([dict(SAMPLE,**change)])
        for item in (SAMPLE,dict(SAMPLE,other="A related closing day account.")):
            with self.assertRaises(ValueError):
                review.questions([SAMPLE,item])
        self.assertEqual(len(review.questions([dict(SAMPLE,author="Nú",
            question=SAMPLE["question"].replace("Vina","Nú"))])),10)

    def test_no_key_index_or_author_file_in_review_pages(self):
        items = review.questions([dict(SAMPLE,agreement="Same detail. </script><script>")])
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)/"assignment"
            review.write_forms(items,folder)
            with self.assertRaises(FileExistsError):
                review.write_forms(items,folder)
            with self.assertRaises(ValueError):
                review.write_forms(items,review.HERE)
            saved = json.loads((folder/"organizer.json").read_text("utf-8"))
            orders = {}
            for reviewer in ("a","b"):
                raw = (folder/("interpret-"+reviewer+".html")).read_text("utf-8")
                self.assertNotIn("</script><script>",raw)
                page = Page()
                page.feed(raw)
                self.assertFalse(page.external)
                data = json.loads(page.data)
                self.assertTrue(data["collect_answer"])
                self.assertEqual(set(data["rows"][0]),{"item","first_message","second_message",
                                                     "question","asked_at","zone"})
                self.assertTrue(all(m["story"] not in raw for m in saved.values()))
                orders[reviewer] = [row["item"] for row in data["rows"]]
                self.assertEqual(set(orders[reviewer]),set(items))
            self.assertNotEqual(orders["a"],orders["b"])

    def test_comparison_checks_private_inputs_and_keeps_every_item_pending(self):
        items = review.questions([SAMPLE])
        def dummy(path,reviewer,**edits):
            data = review.assignment(items,reviewer)
            with path.open("w",encoding="utf-8-sig",newline="") as handle:
                writer = csv.DictWriter(handle,data["fields"])
                writer.writeheader()
                for i,content in enumerate(data["rows"]):
                    row = dict(content,required_source="first",wording="clear",notes="Dummy response.\nTest only.")
                    if i==0:
                        row.update(edits)
                    writer.writerow(row)
        with TemporaryDirectory() as tmp:
            paths = a,b = [Path(tmp)/f"{r}.csv" for r in ("a","b")]
            dummy(a,"a")
            dummy(b,"b",required_source="uncertain",wording="ambiguous")
            results = review.compare(items,paths)
            self.assertEqual(results["answers_to_read"],10)
            self.assertEqual(len(results["flagged_by_story"]),1)
            self.assertEqual(results["not_single_source"],results["wording_concern"])
            self.assertEqual(len(results["source_disagreement"]),1)
            self.assertNotIn("Dummy response",json.dumps(results))
            with self.assertRaises(ValueError):
                review.compare(items,[a,a])
            with self.assertRaises(ValueError):
                review.compare(items,[b,a])
            for edit in [dict(notes="  "),dict(question="Different?"),dict(wording="")]:
                dummy(b,"b",**edit)
                with self.assertRaises(ValueError):
                    review.compare(items,paths)
