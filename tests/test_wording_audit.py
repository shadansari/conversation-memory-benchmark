"""Independent controls for runs with a repeated first message and paired answer switches."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import wording_audit as audit


def journal(version):
    packets, calls = [], []
    for b in audit.CORE:
        op = dict(id="early", text="The circle is blue")
        ep = dict(name="circle", variant=b, ops=[{}, op])
        hit = dict(text="Blue" if version else "The circle is blue", kind="test",
                   sources=["early"], valid_at=None, invalid_at=None, unmapped=0)
        record = dict(calls=[len(calls), len(calls)+1], id=op["id"], snapshot=[hit])
        calls.append(dict(phase=f"graphiti/circle/{b}/early/put", id=len(calls)+1,
                          input_sha256="same", output_sha256=str(version)))
        packets.append((ep, [{}, record]))
    return ([], {}, packets, calls)


def scores(cases, switch, ungraded):
    data = {}
    for s in cases:
        for b in audit.CORE:
            for p in ("returned", "valid_only"):
                stripped = p == "valid_only"
                passed = (b == "correction") == stripped if s in switch else True
                if s in ungraded and b == "correction" and stripped:
                    passed = None
                data[s, b, p] = dict(strict=passed, label=not (s in switch and b == "disagree" and stripped))
    return audit.paired(data, cases)


class WordingAuditTests(unittest.TestCase):
    def test_repeated_job_not_two_distinct_requests(self):
        with (patch.object(audit.wording, "plan", return_value={}),
              patch.object(audit.evidence_path, "load", side_effect=[journal(0), journal(1)])):
            result = audit.initial(Path())
        self.assertEqual((result["outputs_changed"], result["states_changed"]), (2, 2))
        self.assertEqual((result["distinct_requests"], result["distinct_changed"]), (1, 1))
        self.assertEqual(result["affected"], ["circle"])

    def test_reject_mismatched_receipts(self):
        _, _, packets, calls = journal(0)
        with self.assertRaisesRegex(ValueError, "call range"):
            audit.first_write(*packets[0], calls[::-1])
        other = journal(0)
        other[2][0][0]["ops"][1]["text"] = "Changed the initial report"
        with (patch.object(audit.wording, "plan", return_value={}),
              patch.object(audit.evidence_path, "load", side_effect=[journal(0), other]),
              self.assertRaisesRegex(ValueError, "message changed")):
            audit.initial(Path())

    def test_exchanges_with_an_open_correction(self):
        cases = set("abcde")
        a = scores(cases, set("abc"), set())
        b = scores(cases, set("acd"), {"c"})
        self.assertEqual(a["exchange"], list("abc"))
        self.assertEqual(b["branches"]["disagree"]["losses"], list("acd"))
        self.assertEqual(b["exchange"], list("ad"))
        self.assertEqual(b["pooled"]["n"], 10)
        self.assertEqual(b["pooled"]["scoreable"], 9)
        self.assertEqual(audit.compare_exchanges(a, b, cases),
                         dict(n=5, both=["a"], original_only=["b"], revised_only=["d"],
                              neither=["e"], incomplete=["c"], blocked_both=["a"]))
        with self.assertRaisesRegex(ValueError, "pool"):
            audit.compare_exchanges(a, b, set("abcd"))
