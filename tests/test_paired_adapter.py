"""Test the public paired adapter schedule, complete-case accounting and comparisons."""
from copy import deepcopy
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))
import paired_adapter as pa
from membench.baseline import Control


def ledger_receipt(item="chime", mode="ledger"):
    examples = pa.schedule(item)
    records = []
    for ep in examples:
        ledger = Control(mode)
        try:
            replies = [ledger.accept(pa.public(op, "structured")) for op in ep["ops"]]
        finally:
            ledger.close()
        records.append(dict(replies=replies, name=ep["name"], variant=ep["variant"], issues=[]))
    return dict(task=pa.TASK, protocol=pa.PROTOCOL, item=item, track="structured", name=mode,
                suite_sha256=pa.fingerprint(examples), wire_sha256=pa.fingerprint(pa.wire(examples, "structured")),
                schedule=[[e["name"],e["variant"]] for e in examples], episodes=records)


class MatchedProtocolTests(unittest.TestCase):
    def test_full_schedule_has_only_a_sender_change_and_no_hidden_metadata(self):
        examples = pa.schedule()
        self.assertEqual(len(examples), 240)
        wires = pa.wire(examples, "text")
        self.assertEqual(pa.fingerprint(wires),
                         "be690387ce9eb20c2d90abe20c813a508befd3ac5d540b1f2b01578d51043828")
        for i in range(0,240,5):
            group = {e["variant"]:w for e,w in zip(examples[i:i+5], wires[i:i+5], strict=True)}
            self.assertEqual(len({w[-1]["id"] for w in group.values()}), 1)
            disagree, correction = group["disagree"], group["correction"]
            same = deepcopy(disagree)
            same[2]["author"] = correction[2]["author"]
            self.assertNotEqual(disagree, correction)
            self.assertEqual(same, correction)
            for row in [op for ops in group.values() for op in ops]:
                self.assertFalse(set(row) & {"facts", "target", "branch", "variant", "groups", "family"})
        with self.assertRaisesRegex(ValueError, "Unknown situation"):
            pa.schedule("not-an-item")

    def test_controls_expose_deadline_shortcut(self):
        full, shortcut = ledger_receipt(None), ledger_receipt(None, "current")
        a, b = [pa.evaluate(r)["summary"] for r in (full, shortcut)]
        self.assertEqual((a["overall"]["cited"], b["overall"]["cited"]), (480, 432))
        self.assertEqual((a["issues"], b["issues"]), ([], []))
        diff = pa.compare(full, shortcut)["outcomes"]
        self.assertEqual([len(diff[label]["both"]) for label in ("pair","all_late","all_ten")], [48,48,0])
        self.assertEqual(len(diff["all_ten"]["lost"]), 48)
        self.assertEqual(len(pa.compare(shortcut, full)["outcomes"]["all_ten"]["gained"]), 48)

    def test_raw_missing_or_malformed_response_keeps_all_obligations(self):
        run = ledger_receipt()
        run["episodes"] = [e for e in run["episodes"] if e["variant"] != "disagree"]
        result = pa.evaluate(run)["summary"]
        self.assertEqual((result["logged"], result["planned"]), (4,5))
        self.assertEqual((result["overall"]["n"],result["overall"]["unresolved"]), (10,2))
        self.assertEqual(result["joint"]["pair"]["unresolved"], ["chime"])
        self.assertEqual(len(result["issues"]), 1)
        run = ledger_receipt()
        reply = next(r for r in run["episodes"] if r["variant"] == "correction")["replies"][-1]
        reply["claims"][0]["sources"] = []
        result = pa.evaluate(run)["summary"]
        self.assertEqual(result["overall"]["visible"], 10)
        self.assertEqual(result["overall"]["cited"], 9)
        self.assertEqual(result["joint"]["pair"]["failed"], ["chime"])
        reply["claims"] = []
        result = pa.evaluate(run)["summary"]
        self.assertEqual(result["joint"]["pair"]["unresolved"], ["chime"])
        self.assertEqual(len(result["issues"]), 1)

    def test_reject_mismatched_or_changed_schedules(self):
        run = ledger_receipt()
        with self.assertRaisesRegex(ValueError, "duplicated episode"):
            pa.evaluate(dict(run, episodes=run["episodes"] + run["episodes"][:1]))
        for change in [dict(schedule=run["schedule"][:-1]), dict(track="text"),
                       dict(suite_sha256="edited"), dict(wire_sha256="other")]:
            with self.assertRaisesRegex(ValueError, "planned schedule"):
                pa.evaluate(dict(run, **change))
        with self.assertRaisesRegex(ValueError, "Different tests"):
            pa.compare(run, ledger_receipt("route"))

    def test_export_separates_controller_material(self):
        with TemporaryDirectory() as td:
            folder = Path(td) / "packets"
            pa.export(pa.schedule("route"), "text", folder)
            self.assertEqual(len(list((folder / "runner").iterdir())), 5)
            index = pa.read(folder / "evaluator/index.json")
            self.assertEqual(index["design"]["questions"], 10)
            for file in index["episodes"]:
                rows = (folder / "runner" / file).read_text("utf-8").splitlines()
                self.assertEqual(len(rows), 5)
                self.assertFalse(any("target" in pa.strict_json(line) for line in rows))
            with self.assertRaises(FileExistsError):
                pa.export(pa.schedule("route"), "text", folder)

    def test_text_difference_uses_later_context_even_when_citing_only_timely_reports(self):
        diff = pa.template_difference
        episode = next(e for e in pa.schedule("chime") if e["variant"] == "correction")
        _, a, b, early, late = [pa.public(r) for r in episode["ops"]]
        before = diff.query([a,b], early["text"], "day")
        timely = diff.query([a,b], early["text"], "prefix")
        after = diff.query([a,b], late["text"], "prefix")
        self.assertEqual(before["claims"], [dict(value="bronze", speaker="", sources=[a["id"]])])
        self.assertEqual(len(before["trace"]["items"]), 2)
        self.assertEqual((timely["action"], len(timely["trace"]["items"])), ("unknown", 1))
        self.assertEqual(after["claims"], [dict(value="copper", speaker="", sources=[b["id"]])])
        self.assertIsNone(diff.changed_word([a,a],a))
        self.assertIsNone(diff.changed_word([a,dict(b,text=b["text"]+" Really.")],a))
        self.assertIsNone(diff.changed_word([a,dict(b,text=b["text"].replace("chime", "bell"))],a))

    def test_control_archive_verifies_inputs_as_well_as_pass_counts(self):
        with TemporaryDirectory() as td:
            folder = Path(td)
            one = ledger_receipt("chime")
            paths = [folder / (k+".json") for k in ("ledger", "current")]
            for path in paths:
                pa.save(path, one)
            with self.assertRaisesRegex(ValueError, "full controls"):
                pa.pack_controls(paths, folder / "case")
            self.assertFalse((folder / "case").exists())


def depth_oracle():
    """Use the private key strictly inside evaluator tests. External adapters receive text only."""
    examples = pa.schedule(task=pa.CROWDED)
    records = []
    for ep in examples:
        keys = pa.keys(ep)
        replies = []
        for row in ep["ops"]:
            if row["op"] == "query":
                claim, = keys[row["id"]]["claims"]
                replies.append(dict(id=row["id"],action="answer",claims=[
                    dict(value=claim["value"],speaker="",sources=claim["proofs"][0])]))
            else:
                replies.append(dict(id=row["id"],ready=True))
        records.append(dict(replies=replies, name=ep["name"], variant=ep["variant"], issues=[]))
    return dict(task=pa.CROWDED, protocol=pa.PROTOCOL, item=None, track="text", name="test-only",
                suite_sha256=pa.fingerprint(examples), wire_sha256=pa.fingerprint(pa.wire(examples,"text")),
                schedule=[[e["name"],e["variant"]] for e in examples], episodes=records)


class EightReportAdapterTests(unittest.TestCase):
    def test_public_streams_match_the_contrast(self):
        examples = pa.schedule(task=pa.CROWDED)
        self.assertEqual(len(examples), 64)
        design = pa.describe(examples,pa.CROWDED)
        self.assertEqual(design["questions"], 128)
        self.assertEqual(design["wire_sha256"],
            {"text":"a2362fa2c95b14e5dafeda731b83783793d1478a98a9853b7f858b149e7e82e6"})
        streams = pa.wire(examples,"text")
        for n in range(0,64,4):
            group = {ep["variant"]:s for ep,s in zip(examples[n:n+4],streams[n:n+4],strict=True)}
            self.assertEqual(len({pa.canonical(s[9:]) for s in group.values()}),1)
            j = examples[n]["changed"]
            for a,b in (("disagree","correction"), ("other_event","own_other")):
                x = deepcopy(group[a])
                self.assertNotEqual(x[j]["author"],group[b][j]["author"])
                x[j]["author"] = group[b][j]["author"]
                self.assertEqual(x,group[b])
        self.assertTrue(all(not {"target","facts","earlier","changed","incidents","variant"} & set(r)
                            for records in streams for r in records))

    def test_full_scores_and_unevaluated_transition(self):
        full = depth_oracle()
        good = pa.evaluate(full)["summary"]
        self.assertEqual((good["overall"]["cited"],good["issues"]), (128,[]))
        self.assertTrue(all(len(t["passed"])==16 for t in good["joint"].values()))
        partial = deepcopy(full)
        partial["episodes"] = [e for e in full["episodes"]
                               if (e["name"],e["variant"]) != ("raceflag","disagree")]
        stats = pa.evaluate(partial)["summary"]
        self.assertEqual((stats["overall"]["unresolved"],stats["overall"]["n"]),(2,128))
        changes = pa.compare(full,partial)["outcomes"]
        for label,cells in changes.items():
            self.assertEqual(cells["ungraded"],["raceflag"],label)
            self.assertEqual(cells["lost"],[])
            self.assertEqual(len(cells["both"]),15)
            self.assertEqual(sum(len(cells[k]) for k in ("both","gained","lost","neither","ungraded")),16)
        with self.assertRaisesRegex(ValueError, "Incompatible"):
            pa.evaluate(dict(full,track="structured"))
        with self.assertRaisesRegex(ValueError,"Different tests"):
            pa.compare(full,ledger_receipt())

    def test_no_structured_export(self):
        with TemporaryDirectory() as td:
            directory = Path(td)/"test"
            group = pa.schedule("lanes",pa.CROWDED)
            with self.assertRaisesRegex(ValueError,"track"):
                pa.export(group,"structured",directory,pa.CROWDED)
            self.assertFalse(directory.exists())
            pa.export(group,"text",directory,pa.CROWDED)
            index = pa.read(directory/"evaluator/index.json")
            self.assertEqual(index["design"]["task"],pa.CROWDED)
            self.assertEqual(len(index["episodes"]),4)
            for packet in (directory/"runner").iterdir():
                rows = [pa.strict_json(r) for r in packet.read_text().splitlines()]
                self.assertEqual(len(rows),11)
                self.assertTrue(all("target" not in r and "facts" not in r for r in rows))
