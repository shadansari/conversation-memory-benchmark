"""Generate the anonymous paper's tables and counts from the saved synthetic studies."""
from __future__ import annotations

import ast
from collections import Counter
import gzip
import json
from pathlib import Path
import re

PAPER = Path(__file__).resolve().parents[1]
REPORTS = PAPER.parent / "reports"
PAIR = ("disagree", "correction")
READERS = ("qwen", "ministral")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def journal(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        yield from map(json.loads, f)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def row(label, counts):
    return label + " & " + " & ".join(map(str, counts)) + r" \\"


def edge_counts(folder, study):
    """Follow the first edge on both sides, regardless of the answer required later."""
    records = read(REPORTS / folder / "path.json")["rows"]
    pairs = {(r["story"], r["branch"]): r for r in records if r["branch"] in PAIR}
    require(len(pairs) == 2 * study["paired"] == 2 * study["cases"], "Incomplete sender pairs")
    joint = Counter()
    for story in {s for s, _ in pairs}:
        d, c = (pairs[story, branch] for branch in PAIR)
        require(d["first"] == c["first"] and d["no_active_initial"] == c["no_active_initial"],
                "Check the first snapshots")
        if not d["no_active_initial"]:
            joint[d["closed"], c["closed"]] += 1
    both, dispute, revision, neither = [joint[k] for k in
                                       ((True, True), (True, False), (False, True), (False, False))]
    eligible = joint.total()
    for branch, ended in zip(PAIR, (both + dispute, both + revision), strict=True):
        cell = study["cells"][branch]
        require((cell["n"] - cell["no_active_initial"], cell["closed"]) == (eligible, ended),
                "First-edge counts disagree with the evidence record")
    return [eligible, both, dispute, revision, neither]


def evidence_counts(cell, early):
    """Whole-word and source matches, then losses of the citation option at the later cutoff."""
    late = cell["late"]
    before = late["before"]["direct"]
    lost = late["lost"]
    require(early["n"] == cell["n"] and before - late["after"]["direct"] == lost,
            "Check evidence loss")
    cols = [f"{early['losses']}/{early['before']}", f"{lost}/{before}"]
    links = sum(late["loss_kind"].get(k, 0) for k in ("lost_both", "lost_link"))
    require(late["before"]["link"] == cell["n"] == late["after"]["link"] + links,
            "A lost link falls outside the late losses")
    return cols + [links]


def target_messages():
    """The required source is the second message only for the late revision."""
    records = journal(REPORTS / "study" / "graphiti.jsonl.gz")
    targets = {}
    for reset, first, second, early, late in zip(*[records] * 5, strict=True):
        require([r["op"] for r in (reset, first, second, early, late)]
                == ["reset", "put", "put", "query", "query"], "Unexpected study order")
        if late["variant"] in PAIR:
            targets[late["id"]] = (second if late["variant"] == "correction" else first)["id"]
    return targets


def reader_checks(complete):
    """Count exact source ID selection separately from value accuracy, even for wrong answers."""
    base = REPORTS / "readers-study"
    cases = set(read(base / "populations.json")["complete"]["cases"])
    require(len(cases) == complete["n"], "Changed reader cohort")
    targets = target_messages()
    rows = []
    changes = None
    for reader in READERS:
        folder = base / reader
        replies = {r["result"]["call"]: r["result"].get("reply", {})
                   for r in journal(folder / "answers.jsonl.gz")}
        records = read(folder / "analysis.json")["rows"]
        selected = {(r["story"], r["branch"], r["policy"]): r for r in records
                    if r["cutoff"] == "late" and r["story"] in cases and r["branch"] in PAIR}
        for policy, label in (("returned", "Original order"), ("valid_only", "Valid edges only")):
            correct = source = joint = unresolved = 0
            for story in cases:
                for branch in PAIR:
                    r = selected[story, branch, policy]
                    reply = replies[r["call"]]
                    claims = reply.get("claims", [])
                    direct = (reply.get("action") == "answer" and len(claims) == 1 and
                              claims[0]["sources"] == [targets[r["id"]]])
                    correct += r["visible"] is True
                    source += direct
                    joint += r["visible"] is True and direct
                    unresolved += r["visible"] is None
            result = complete["readers"][reader]["policies"][policy]
            require(joint == result["peer"] + result["correction"], "Reader scores do not agree")
            rows.append(row(reader.title() + " & " + label, [correct, source, joint, unresolved]))
        if reader == "ministral":
            changes = correction_changes(cases, selected)
    return rows, changes


def correction_changes(cases, selected):
    """Within one question a reused call requires an identical prompt, source map and key."""
    changes = Counter()
    for s in cases:
        original, ranked, filtered = [selected[s, "correction", p] for p in
                                      ("returned", "valid_first", "valid_only")]
        same = original["call"] == ranked["call"]
        old, new, kept = [r["visible"] is True and r["proof"] is True
                          for r in (original, ranked, filtered)]
        changes["Reordered"] += not same
        changes["RankLoss"] += old and not new
        changes["RankGain"] += new and not old
        changes["SameOrderGain"] += same and kept and not old
    return changes


def system_prompt():
    """Include the actual prompt as plain text without importing the experimental code."""
    tree = ast.parse((PAPER.parent / "integrations" / "reader.py").read_text(encoding="utf-8"))
    assignment, = [n for n in tree.body if isinstance(n, ast.Assign)
                   and getattr(n.targets[0], "id", None) == "SYSTEM"]
    prompt = ast.literal_eval(assignment.value)
    require(not re.search(r"[\\{}%$#&_~^]", prompt), "Check TeX escaping for reader instructions")
    return " ".join(prompt.split())


def render():
    data = read(PAPER / "evidence.json")
    study, main = data["study"], data["main"]
    alternate = data["writers"]["alternate"]["graph"]
    complete = data["populations"]["complete"]
    observed = data["populations"]["observed"]
    for graph, missing in ((study, "agree"), (alternate, "own_other")):
        require((graph["cases"], graph["complete"], [r["branch"] for r in graph["missing"]])
                == (48, 47, [missing]), "Revisit sample sizes and missing variants")
    require(complete["n"] == study["complete"] and observed["n"] == main["searched"],
            "Changed denominators")
    lines = ["% Generated by results.py from the synthetic study and reader records."]

    def define(name, value):
        lines.append(rf"\newcommand{{\{name}}}{{{value}}}")

    def table(name, rows):
        define(name, "\n" + "\n".join(rows) + "\n")

    edges = edge_counts("study", study)
    alt_edges = edge_counts("writers/alternate", alternate)
    table("EdgeRows", [row("Qwen", edges), row("Ministral", alt_edges)])
    rows = []
    for branch, title in (
        ("disagree", "Disagreement"),
        ("correction", "Revision"),
        ("agree", "Agreement"),
        ("other_event", "Other speaker, other event"),
        ("own_other", "Same speaker, other event"),
    ):
        counts = []
        for graph, key in ((study, "primary"), (alternate, "comparison")):
            early = data["writer_dates"][key]["branches"][branch]
            counts.extend(evidence_counts(graph["cells"][branch], early))
        rows.append(row(title, counts))
    table("EvidenceRows", rows)

    reader_rows = []
    for policy, title in (
        ("returned", "Original order"),
        ("valid_first", "Valid edges first"),
        ("valid_only", "Valid edges only"),
        ("received", "By receipt time"),
        ("guarded", "Add selected facts back"),
        ("full", "Both messages"),
        ("name", "Latest by speaker"),
        ("name_day", "Prefer event date"),
    ):
        scores = []
        for reader in READERS:
            results = complete["readers"][reader]
            view = results["policies"][policy]
            counts = [view[k] for k in ("peer", "correction", "pair", "late")]
            if policy in ("returned", "valid_only"):
                side = "before" if policy == "returned" else "after"
                require(counts[:3] == [results["exact"][k][side] for k in (*PAIR, "pair")],
                        "Inconsistent reader counts")
            scores.extend(counts)
        if policy == "full":
            reader_rows.append(r"\midrule")
        reader_rows.append(row(title, scores))
    table("ReaderRows", reader_rows)

    source_rows = []
    for group, label in (("label_lost", "No remaining source link"),
                         ("only_literal_lost", "Link retained, word lost"),
                         ("retained", "Word and link retained"),
                         ("absent_at_start", "No initial word with link")):
        counts = data["first_source"]["disagree"][group]
        require(counts["changed_inputs"] == (counts["n"] if group.endswith("lost") else 0),
                "Recheck inputs for the disagreement analysis")
        source_rows.append(row(label, [counts["n"]] + [counts[r][s] for r in READERS
                                                        for s in ("before", "after")]))
    table("SourceRows", source_rows)
    score_rows, changes = reader_checks(complete)
    table("ScoreRows", score_rows)
    define("ReaderPrompt", system_prompt())

    masks = data["positions"]["study"]["readers"]["ministral"]["shifts"]["hide"]["disagree"]
    plain = data["openings"]["versions"]["plain"]["disagree"]
    cues = data["opening_readers"]["readers"]
    overlap = data["writers"]["alternate"]["overlap"]["disagree"]
    same_event = data["patterns"]["four"]["counts"]["literal_lost"]
    date_loss = data["writer_dates"]["comparison"]["total"]
    topic_loss = [v["lost"] for v in study["topics"].values()]
    top_five = data["crowded"]["search"]["named"]["ranks"]["valid_first"]["5"]["literal"]
    earlier = data["ranking"]["agreement"]["early"]["all"]["valid_only"]
    for p in ("returned", "valid_first", "valid_only"):
        late = data["ranking"]["agreement"]["late"]["all"][p]
        require(late["equal"] == late["n"] == study["observed"], "Check StaleBench comparison")
    require(date_loss["losses"] == date_loss["dated"] == date_loss["received"],
            "Check early evidence against both clocks")
    agreement = study["cells"]["agree"]["late"]
    require(agreement["after"]["value"] == study["cells"]["agree"]["n"],
            "Recheck value retention after agreement")
    require(all(not any(run[k] for k in ("first", "second", "changed", "early_changed", "order", "early_order"))
                for run in data["writers"]["repeat"]["comparison"].values()), "Check graph repeats")
    require(earlier["n"] == study["observed"], "Check early query count")
    require(study["cells"]["disagree"]["late"]["loss_kind"] ==
            {"lost_both": main["lost_no_label"], "lost_value": main["lost"] - main["lost_no_label"]},
            "Recheck the distinction between losing the link and losing the word")
    values = {
        "Scenarios": main["searched"], "Complete": complete["n"], "Themes": len(study["topics"]),
        "QEligible": edges[0], "Plans": study["planned"], "Observed": study["observed"], "EarlyAgreement": earlier["equal"],
        "Found": main["before"], "Lost": main["lost"],
        "NoLink": main["lost_no_label"], "StillLinked": main["lost"] - main["lost_no_label"],
        "PreviouslyCited": main["lost_cited_and_no_label"],
        "AgreeLost": agreement["lost"], "AgreeNoLink": agreement["loss_kind"]["lost_link"],
        "AltLoss": alternate["cells"]["disagree"]["late"]["lost"],
        "BothFound": overlap["supported"],
        "SharedQ": overlap["lost"]["lost"] + overlap["lost"]["kept"],
        "SharedM": overlap["lost"]["lost"] + overlap["kept"]["lost"],
        "TopicMin": min(topic_loss), "TopicMax": max(topic_loss),
        "Overlap": sum(v for key, v in same_event.items() if key[1:3] == "11"),
        "EarlyLoss": date_loss["losses"],
        "WithoutCue": plain["lost"], "WithoutCueNoLink": plain["lost_label"],
        "Repeat": data["writers"]["repeat"]["graph"]["observed"],
        "MRevisionGain": complete["readers"]["ministral"]["exact"]["correction"]["gain"],
        "MaskBefore": masks["before"], "MaskAfter": masks["after"], "MaskN": masks["n"],
        "CrowdedBefore": top_five["before"], "CrowdedAfter": top_five["after"],
        "CrowdedN": data["crowded"]["search"]["n"],
        "Transfer": sum(data["transfer"]["coverage"][t]["arms"]["returned"]["direct"]
                        for t in ("early", "late")),
        "Banks": data["transfer"]["completed"],
        "Responses": 2 * complete["n"], "AllResponses": 2 * observed["n"], **changes,
    }
    for model, prefix, graph in (("qwen", "Q", study), ("ministral", "M", alternate)):
        results = complete["readers"][model]
        pooled = results["exact"]["pooled"]
        all_cases = observed["readers"][model]["exact"]
        require(pooled["n"] == values["Responses"] and all_cases["pooled"]["n"] == values["AllResponses"],
                "Each scenario must contribute two questions")
        for branch, letter in zip(PAIR, ("D", "C"), strict=True):
            for key, suffix in (("closed", "Ended"), ("broad", "Broad"), ("strict", "Strict")):
                values[prefix + letter + suffix] = graph["cells"][branch][key]
        ranked = data["crowded"]["readers"][model]["changes"]["valid_first"]
        for side in ("before", "after"):
            for task in ("named", "any"):
                scores = ranked["disagree_" + task]
                require(scores["n"] == values["CrowdedN"] and not scores["open"],
                        "Check eight-message reader comparisons")
                values[prefix + task.title() + side.title()] = scores[side]
            values[prefix + side.title()] = pooled[side]
            values[prefix + "All" + side.title()] = all_cases["pooled"][side]
            values[prefix + "Pair" + side.title()] = all_cases["pair"][side]
            values[prefix + "Cue" + side.title()] = cues[model]["common"]["plain"]["paired"][side]
        require(pooled["open"] == pooled["to_open"] == (1 if model == "qwen" else 0),
                "Check the ungradable transition in the text")
        for k in ("gain", "loss"):
            values[prefix + k.title()] = pooled[k]
        for p, desc in (("returned", "Orig"), ("valid_only", "Filter")):
            values[prefix + "Early" + desc] = results["policies"][p]["early"]
    require(values["Transfer"] == 2 * values["Banks"] == 2 * study["planned"],
            "Check coverage on the second memory system")
    for name, n in values.items():
        require(type(n) is int and n >= 0, "Check count " + name)
        define(name, n)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(render(), end="")
