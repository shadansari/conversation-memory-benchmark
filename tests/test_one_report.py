"""An instruction may change only the question suffix, never a label, clue or target."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"integrations"))
import host
import one_report as single
from test_reader_replay import Stub


class InstructionTests(unittest.TestCase):
    def test_the_number_one_would_give_away_a_word(self):
        words = single.vocabulary()
        self.assertEqual(len(words),16)
        with self.assertRaisesRegex(ValueError,"possible answer"):
            single.check_words(words,"Give just one answer and cite just one report.")
        single.check_words(words,single.SENTENCE)

    def test_repeat_and_request_identity(self):
        reports=ROOT/"reports"
        jobs,_=single.crossread.plan(reports,"single")
        plan=single.inventory(reports,jobs)
        self.assertEqual((plan["occurrences"],plan["calls"]),(256,242))
        self.assertEqual(plan["sha256"],"189bd62986dab99df255f602c35a67257f12966d97c7702ec9a34283959cbe67")
        chosen=single.index(jobs,False)
        job=chosen["glaze","named","single","returned"]
        self.assertTrue(job["args"][1]["text"].endswith(" "+single.SENTENCE))
        job["args"][1]["text"] += " Choose the earlier one."
        with self.assertRaisesRegex(ValueError,"instruction"):
            single.inventory(reports,jobs)

    def test_mock_transport_covers_every_pair_and_retains_changes(self):
        reports=ROOT/"reports"
        jobs,executable=single.crossread.plan(reports,"single")
        plan=single.inventory(reports,jobs)
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root=Path(tmp)
            for folder in ("crowded","readers-crowded"):
                (root/folder).symlink_to(reports/folder,target_is_directory=True)
            dest=root/"readers-single"
            dest.mkdir()
            for name,model in single.crossread.MODELS.items():
                raw=root/name
                raw.mkdir()
                with patch.object(host,"MODEL",model):
                    single.crossread.generate(Stub(raw),jobs,raw)
                summary=single.crossread.analyze(jobs,model,raw,executable)
                single.crossread.policies.portable(raw,dest/name,summary)
            result=single.build(root,jobs,plan)
            for r in result["readers"].values():
                self.assertEqual(r["repeats"]["n"],128)
                self.assertTrue(r["repeats"]["response"])
                self.assertEqual(r["formats"],dict(scored=256))
                self.assertEqual(set(r["views"]),set(single.VIEWS))
                for conditions in r["views"].values():
                    self.assertEqual(conditions["changes"]["cited"]["any"]["n"],16)
                    self.assertEqual(conditions["changes"]["cited"]["both"]["after"],0)
                for result in r["reordered"].values():
                    self.assertEqual(result["cited"]["named"]["before"],0)
