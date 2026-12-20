"""Control requests must match original bytes even when their call order and reuse change."""
from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"integrations")]
from test_reader_replay import Stub
import crossread
import host
import stability as st


class ReaderStabilityTests(unittest.TestCase):
    def test_distinguish_responses_from_grade_changes(self):
        cases = dict(stay=(True,True),lose=(True,False),gain=(False,True),miss=(False,False),
                     flip=(True,False),missing=(True,True),open=(None,True))
        repeated = dict(cases,flip=(False,True),missing=(True,None))
        out = st.stability([cases,repeated,cases],set(cases))
        self.assertEqual(out,dict(retained=["stay"],loss=["lose"],gain=["gain"],miss=["miss"],
                                  inconsistent=["flip"],open=["missing","open"]))

    def test_repeat_calls_and_raw_mapping(self):
        reports = ROOT/"reports"
        plans,binary,report = st.schedule(reports)
        first,second = st.REPEATS
        self.assertNotEqual(report[first]["order"],report[second]["order"])
        for p in st.REPEATS:
            self.assertEqual([report[p][n] for n in ("original_calls","calls","inputs")],[164,192,164])
            self.assertTrue(all(len(j["occurrences"])==1 for j in plans[p]))
        # Verify the fixed request encoder with a stand-in transport. Never bundle these outputs.
        with TemporaryDirectory() as td,redirect_stdout(StringIO()):
            tmp = Path(td)
            model = "qwen"
            original,_=st.read(reports,"study",plans["study"],binary,model)
            runs={"study":original}
            for p in st.REPEATS:
                raw = tmp/p
                out = tmp/("readers-"+p)
                raw.mkdir()
                out.mkdir()
                with patch.object(host,"MODEL",crossread.MODELS[model]):
                    crossread.generate(Stub(raw),plans[p],raw)
                data = crossread.analyze(plans[p],crossread.MODELS[model],raw,binary)
                crossread.policies.portable(raw,out/model,data)
                runs[p],_=st.read(tmp,p,plans[p],binary,model)
            results=st.analyze(runs)
            self.assertEqual(results["n"],192)
            self.assertEqual(results["identical_views"][second]["n"],28)
            self.assertEqual(results["groups"]["pair"]["stable"]["loss"],[])
            self.assertGreater(results["different"]["parsed"],0)
            changed=deepcopy(runs)
            changed[second][next(iter(original))]["input"]="replaced"
            with self.assertRaisesRegex(ValueError,"changed the input"):
                st.analyze(changed)
