"""Build the manuscript's compact numerical tables from verified synthetic journals."""
from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPORTS = ROOT / "reports"
sys.path[:0] = [str(ROOT), str(ROOT / "integrations"), str(HERE)]
import paired_tables as paired
import followup
import extensions
from receipts import require, load_records
from membench.runner import strict_json

SOURCES = {}


def read(name):
    raw = (REPORTS / name).read_bytes()
    SOURCES[name] = sha256(raw).hexdigest()
    return strict_json(raw.decode("utf-8"))


def format_primary():
    trial = read("trial/analysis.json")
    precision = read("precision.json")
    controls = read("controls.json")
    proof = precision["pooled_prompts"]
    require(trial["reader_calls"] == proof["scheduled"] and not trial["partial"], "Incomplete trial")
    auth = {k: {f: row[f]["passed"] for f in ("visible","citations")} |
            {"violations": row["exposure"]["violations"]} for k,row in controls.items()}
    table = {}
    for k, view in trial["paths"].items():
        summary = view["overall"]
        extra = precision["systems"][k]
        timing = extra["core_errors"]
        table[k] = dict(visible=summary["visible"], proof=summary["citations"], core=summary["core"],
                        early=timing["early"]["visible"], late=timing["late"]["visible"],
                        both=summary["cutoff_pairs"]["passed"], joint=summary["joint"]["passed"],
                        literal=summary["prompt_literal"]["passed"], old=timing["late"]["superseded"],
                        both_values=timing["late"]["old_and_new"],
                        proof_extra=extra["sufficient_with_extras"], proof_late=extra["with_extra_late"])
        require(summary["core"]["passed"] == timing["early"]["visible"] + timing["late"]["visible"],
                "Inconsistent primary time breakdown")
    return dict(paths=table, calls=trial["calls"], raw=proof, controls=auth,
                equal_originals=precision["shared_with_all_reports"])


def contrasts():
    analysis = read("contrasts/analysis.json")
    audit = read("audit-pairs.json")
    totals = {}
    for name, cells in audit["pairs"].items():
        tables = {k: cells[k] for k in ("scheduled","distinct")}
        sensitivity = [v["filtered"]-v["passed"] for v in cells["excluding_story"].values()]
        tables["sensitivity"] = [min(sensitivity), max(sensitivity)]
        for group in ("scheduled","distinct"):
            a = cells[group]
            require(a["passed"] == a["both_pass"] + a["loss"] and
                    a["filtered"] == a["both_pass"] + a["gain"] and
                    a["n"] == a["both_pass"] + a["both_fail"] + a["gain"] + a["loss"],
                    "Pair totals need explicit handling for unresolved cases")
        totals[name] = tables
    depth = {}
    for k,v in audit["rank"].items():
        for name,row in v["by_arm"].items():
            depth[k + "/" + name] = {cut: [row[cut]["coverage"][str(n)] for n in (1,2,3,5,10)]
                                     for cut in ("early","late")}
    return dict(pairs=totals, budgets=depth, rules=audit["rules"], by_story=analysis["groups"]["validity"]["story"],
                clocks={k:v["overall"] for k,v in analysis["clocks"]["groups"].items()},
                language=analysis["language"]["stages"], selected=analysis["language"]["early"])


def feasibility():
    answers = read("recheck/analysis.json")
    policies = read("recheck/policies/analysis.json")
    audit = read("audit-pairs.json")["feasibility"]
    first = answers["first_snapshots"]
    rows = [r for r in policies["rows"] if r["cutoff"] == "late"]
    require(len(rows) == 16 and all(v == 1 for v in first.values()), "Check initial equivalence")
    recap = {}
    for condition, stats in answers["conditions"].items():
        late = stats["late"]
        table = dict(strict=stats["strict"], before=late["before_filter"], after=late["after_filter"],
                     originals=late["original_citations"])
        cols = policies["conditions"][condition]["late"]
        for key, row in cols.items():
            table[key] = row["proofs"]
            require(row["proofs"] == row["passes"] and row["unknown_pairs"] == 0,
                    "Separate visible answers and citations")
        recap[condition] = table
    case = {}
    for row in rows:
        if row["story"] == "recital" and row["condition"] in ("disagree", "correction"):
            case[row["condition"]] = dict(id=row["id"], required=row["reference"],
                answers={k: dict(text=v["text"], passed=v["visible"], proof=v["citations"])
                         for k,v in row["scores"].items()})
    for branch, expected in {"disagree": ("cello",True,False), "correction": ("harp",False,True)}.items():
        v = case[branch]
        require((v["required"], v["answers"]["returned"]["passed"], v["answers"]["valid_only"]["passed"])
                == expected, "Recital example changed")
    require(case["disagree"]["answers"]["returned"]["text"] == "Nela reported cello." and
            case["disagree"]["answers"]["valid_only"]["text"] == "harp." and
            case["correction"]["answers"]["returned"]["text"] == "Nela reported cello. Nela reported harp." and
            case["correction"]["answers"]["valid_only"]["text"] == "Nela reported harp.",
            "Recital answers need a new figure")
    late = [v for v in audit["late"] if v["branch"] == "correction"]
    original_ok = {branch: {row["name"] for row in answers["rows"] if row["condition"] == branch
                              and row["questions"]["late"]["original_visible"] is True
                              and row["questions"]["late"]["original_citations"] is True}
                   for branch in ("disagree","correction")}
    original_both = sorted(original_ok["disagree"] & original_ok["correction"])
    journal = [r for r in load_records(REPORTS / "recheck", "graphiti")
               if r["story"] == "recital" and r["variant"] == "disagree"]
    edge, = journal[1]["snapshot"]
    later, = [r for r in journal[2]["snapshot"] if r["unit"] == edge["unit"]]
    require(edge["invalid_at"] is None and later["text"] == edge["text"]
            and later["sources"] == edge["sources"] and journal[-1]["hits"][0] == later,
            "Displayed relationship did not persist as recorded")
    return dict(calls=answers["calls"], policy_calls=policies["calls"], first=first, totals=recap,
                joint={k:len(v["both"]) for k,v in audit["joint"].items()} | {"originals":len(original_both)},
                example=dict(text=edge["text"], source=edge["sources"][0], start=edge["valid_at"], end=later["invalid_at"]),
                counterexamples={k:v["both"] for k,v in audit["joint"].items()},
                recital=case, all_receipts=answers["overall"],
                both_values=sum(r["old_and_new"] for r in late),
                exact_phrase_in_hits=sum(r["correction_phrase_in_hits"] for r in late),
                top_one={k:v["top_one_support"] for k,v in policies["conditions"]["correction"]["late"].items()})


def reader_checks():
    result = {}
    for reader, audit in read("readers-pilot/audit.json").items():
        sections = audit["sections"]
        model = read("readers-pilot/" + reader + "/analysis.json")
        require(model["calls"] == audit["distinct_calls"] == 471 and
                model["occurrences"] == audit["presentations"] == 2056, "Pilot schedule changed")
        ordinary = [sections[s]["vs_ordinary_qwen"] for s in ("development", "feasibility")]
        if reader == "qwen":
            require(all(not (r["replies_changed"] or r["verdicts_changed"] or r["proofs_changed"])
                        for r in ordinary), "Inspect Qwen drift")
        probe = model["sections"]["feasibility"]
        joint = {k: v["passed"] for k,v in probe["joint"].items()}
        require(probe["joint"]["valid_only"]["cases"] == ["walk"], "Check unique joint case")
        for branch, a, b in [("disagree", 4, 1), ("correction", 0, 4)]:
            late = probe["by_branch"][branch]["late"]
            require([late[k]["proofs"] for k in ("returned","valid_only")] == [a,b],
                    "Pilot discrepancy between readers")
        pairs = {}
        for k in ("clock", "restore", "prefix"):
            pairs[k] = sections[k]["paired"]
        pairs.update(sections["validity"]["by_deadline"])
        ungraded = {r["call"] for r in model["rows"] if r["section"] == "validity"
                    and r["visible"] is None}
        for p in pairs.values():
            matrix = p["matrix"]
            require(sum(sum(row.values()) for row in matrix.values()) == p["n"] and
                    sum(matrix["pass"].values()) == p["before"] and
                    sum(row["pass"] for row in matrix.values()) == p["after"], "Incomplete matrix")
        result[reader] = dict(pairs=pairs, distinct_ungraded=len(ungraded), joint=joint,
                              formats=audit["call_format"], calls=model["calls"], occurrences=model["occurrences"],
                              malformed_text=sections["restore"]["unresolved"]["masked"],
                              missing=sections["prefix"]["by_deadline"]["late_missing"])
    masked = result["ministral"]
    pair = {r["policy"]: r for r in read("readers-pilot/ministral/analysis.json")["rows"]
            if r["section"] == "restore" and r["id"].startswith("3ee04258ce32")}
    answers = load_records(REPORTS / "readers-pilot/ministral", "answers")
    for arm, value, grade in [("masked", "", None), ("restored", "May 2008", True)]:
        row = pair[arm]
        response = answers[row["call"]-1]["result"]["reply"]
        a,b = response["claims"]
        require(a["speaker"] == "Orla" and a["value"] == "March 2008" and b["speaker"] == "Pavel"
                and b["value"] == value and bool(b["sources"]) == bool(value) and row["visible"] is grade,
                "Displayed masked example changed")
    masked["example"] = {arm:r["call"] for arm, r in pair.items()}
    return result


def pilot_limits():
    data = read("readers-pilot/limits.json")
    checks = data["policies"]
    for name, expected in (("returned",4), ("valid_only",1), ("guarded",4)):
        row = checks[name]["pair"]
        require(row["observed"] == row["visible_ceiling"] == 4 and row["ceiling"] == expected,
                "Changed pilot ceiling")
    require(checks["valid_only"]["pair"]["possible"] == ["walk"] and
            set(data["filtering"]["disagree"]["late"]["removed_and_lost"]) == {"recital","regatta","quilt"},
            "Pilot article needs a revised example")
    scenarios = load_records(REPORTS / "recheck", "graphiti")
    for branch, speaker in (("disagree","Imre"), ("correction","Nela")):
        rows = [r for r in scenarios if r["story"] == "recital" and r["variant"] == branch]
        a, b = rows[1]["id"], rows[2]["id"]
        first, second = rows[-1]["hits"]
        require(first["sources"] == [a] and second["sources"] == [b] and first["invalid_at"] is not None
                and second["invalid_at"] is None and first["text"].startswith("Nela remembers") and
                second["text"].startswith(speaker + " remembers"), "Moving labels in recital example changed")
    return {p:{k:dict(ceiling=v["ceiling"], **{m:x["passed"] for m,x in v["readers"].items()})
               for k,v in checks[p].items() if k in ("pair","all","early","late")} for p in checks}


def shortcut():
    controls = read("paired-controls/summary.json")
    test = read("paired-templates/summary.json")
    require(controls["design"] == test["design"] and test["design"]["questions"] == 480,
            "Different external schedules")
    out = {}
    for k, v in (controls["controls"] | test["templates"]).items():
        n = v["overall"]
        groups = v["branches"].values()
        early, late = [sum(b[t]["cited"] for b in groups) for t in ("early","late")]
        require(n["cited"] == early + late == n["visible"] and n["unresolved"] == 0, "Inspect control grades")
        if k in test["templates"]:
            require(n["cited"] == v["timely_citations"] and v["branches"]["agree"]["late"]["cited"] == 0,
                    "Inspect text control assumptions")
        out[k] = dict(visible=n["visible"], early=early, late=late, **v["joint"],
                      future=v.get("cited_with_late"))
    *_, full, timely = load_records(REPORTS / "paired-templates", "controls")
    for a, b in zip(full["episodes"], timely["episodes"], strict=True):
        require(a["replies"][-1] == b["replies"][-1], "Late answers changed")
    example, = [r for r in full["episodes"] if r["name"] == "chime" and r["variant"] == "disagree"]
    response = example["replies"][3]
    require(response["claims"][0]["value"] == "bronze" and
            response["claims"][0]["sources"] == [example["replies"][1]["id"]] and
            len(response["trace"]["items"]) == 2, "Shortcut illustration changed")
    out["example"] = json.loads((ROOT / "integrations/attribution_cases.json").read_text("utf-8"))["sound"][0]
    require(out["example"][:3] == ["chime","bronze","copper"], "Update illustration")
    return out


def build():
    SOURCES.clear()
    payload = dict(primary=format_primary(), contrasts=contrasts(), pilot=feasibility(), readers=reader_checks(),
                   shortcut=shortcut(), pilot_limits=pilot_limits())
    payload["study"] = paired.graph_tables(read, "study")
    payload["main"] = paired.main_observations(read, REPORTS)
    payload["ranking"] = paired.priorities(read, "study")
    payload["patterns"] = paired.patterns(read, "study")
    payload["matched"] = paired.reader_tables(read, "study", payload["study"])
    payload["sensitivity"] = paired.sensitivities(read, "study", payload["matched"])
    payload["exchanges"] = paired.exchanges(read, "study")
    payload["examples"] = paired.inspect_examples(read, REPORTS)
    payload["answer_checks"] = paired.answer_checks(read, "study", payload["sensitivity"], payload["exchanges"])
    payload["first_source"] = paired.first_source(read, "study", payload["matched"], payload["exchanges"])
    payload["populations"] = paired.populations(read, "study", payload["study"], payload["matched"])
    payload["writers"] = {phase: followup.writer(read, phase) for phase in paired.WRITERS}
    payload["writer_dates"] = followup.timeline(read, "writers/alternate")
    payload["stability"] = followup.stability(read)
    payload["omissions"] = extensions.topic_ranges(read,payload["populations"])
    payload["mix"] = followup.mix(read, "study", payload["populations"])
    payload["wording"] = followup.wording(read, REPORTS)
    payload["transfer"] = extensions.second_store(read)
    payload["positions"] = {phase:extensions.fixed_positions(read,phase) for phase in ("study","wording")}
    payload["goals"] = {phase:extensions.goals(read,phase) for phase in ("study","wording")}
    search = extensions.crowded_search(read)
    payload["crowded"] = dict(search=search,**extensions.crowded_readers(read,search))
    payload["claims"] = {"crowded": extensions.claim_sets(read,"crowded",payload["crowded"])}
    payload["curve"] = extensions.cutoff_curve(read,search)
    payload["logs"] = extensions.log_readers(read,payload["crowded"])
    payload["claims"]["log"] = extensions.claim_sets(read,"log",payload["logs"])
    payload["depth"] = extensions.depth_readers(read,search)
    payload["claims"]["depth"] = extensions.claim_sets(read,"depth",payload["depth"])
    payload["receipt"] = {phase:extensions.receipt_order(read,phase) for phase in ("study","wording")}
    payload["note_positions"] = extensions.note_positions(read,payload["receipt"])
    payload["instruction"] = extensions.instruction(read,payload["claims"]["crowded"],payload["crowded"])
    payload["layout"] = extensions.layout_results(read)
    payload["openings"] = extensions.openings(read)
    payload["opening_readers"] = extensions.opening_readers(read,payload["openings"])
    payload["opening_checks"] = extensions.opening_checks(read)
    payload["sources"] = dict(sorted(SOURCES.items()))
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--out", type=Path)
    action.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = build()
    raw = (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        require((HERE / "evidence.json").read_bytes() == raw, "Manuscript tables differ from receipts")
    else:
        with args.out.open("xb") as f:
            f.write(raw)
    print(len(data["sources"]), "sources, numerical table SHA-256", sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
