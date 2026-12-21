"""One-command offline verification of all bundled synthetic experiments."""
from pathlib import Path
import argparse
import hashlib
import gzip
import json
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"


def run(*args):
    proc = subprocess.run([sys.executable, "-EB", *args], cwd=ROOT, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, encoding="utf-8")
    if proc.returncode:
        raise SystemExit(f"Failed command {args}\n{proc.stdout[-1200:]}\n{proc.stderr[-2400:]}")
    return proc.stdout


def check(test, label):
    if not test:
        raise SystemExit("Verification failed · " + label)
    print("OK", label, flush=True)


def expected(name):
    return json.loads((REPORTS / name).read_text("utf-8"))


def controls():
    data = json.loads(run("-m", "membench", "run", "--control", "all", "--json"))
    return {k: v["summary"] for k, v in data.items()}


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def recount_crowded(through):
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)/"packets"
        run("-IS","integrations/paired_adapter.py","compile","--suite","crowded","--out",str(folder))
        check_public = json.loads(run("-IS","integrations/verify_crowded.py",str(folder/"runner"),
                                      "--through",through))
    search = expected("log-search.json")
    goals = [r[g] for r in search["rows"] for g in ("named","any")]
    check(len(goals)==128 and check_public["targets"]=={q["query"]:q["source"] for q in goals}
          and check_public["bm25"]=={q["query"]:q["order"]["bm25"] for q in goals},
          "Eight messages · All target sources and BM25 ranks from public text and a vocabulary")
    return check_public


def verify_longer(result,phases):
    for phase in phases:
        analysis = {"crowded":"crowded_compare","log":"log_read","depth":"depth_read"}[phase]
        run("-IS","integrations/crossread.py","--experiment",phase)
        run("-IS","integrations/"+analysis+".py","--check")
        run("-IS","integrations/answer_sets.py","--experiment",phase,"--check")
        comparison = expected("readers-"+phase+"/comparison.json")
        if phase=="depth":
            check(all(comparison["plan"][k]==v for k,v in result["subsets"].items()),
                  "Longer displays · Independent reconstruction of displaced reports and lost labels")
        for model,reader in comparison["readers"].items():
            data = reader["views"]
            if phase=="crowded":
                cases = {p:{g:v["passed"] for g,v in groups.items()} for p,groups in data.items()}
            else:
                cases = {p:{g:v[p]["passed"] for g,v in data.items()} for p in comparison["limits"]}
            check(cases==result[phase][model],phase+" · "+model+" · Exact answer sets by question and group")
    ten = expected("readers-crowded/claims.json")["qwen"]["views"]["ten"]["any"]
    check(ten["passed"]["cited"]==[] and len(ten["passed"]["in_list"])==len(ten["multiple"])==16,
          "All notes in returned order · Qwen listed the correct cited claim on all sixteen latest questions")


def verify_cue_graphs():
    run("-IS","integrations/version_cues.py")
    run("-IS","integrations/cue_evidence.py","--check")
    data = expected("cues/evidence.json")
    fields = ("before","after","lost","label_before","label_after","lost_label","end_at_second")
    with tempfile.TemporaryDirectory() as td:
        rows = str(Path(td)/"messages.jsonl")
        run("-IS","integrations/cue_evidence.py","--messages",rows)
        recounted = json.loads(run("-IS","integrations/verify_cues.py",rows))
    derived = [[s,v,b,{k:r[k] for k in fields}] for s,v,b,r in data["rows"]]
    check(recounted==derived and len(derived)+len(data["failed"])==384,
          "Both report openings · Seven evidence checks on every completed graph")


def verify_cue_readers():
    run("-IS","integrations/crossread.py","--experiment","cues")
    run("-IS","integrations/cue_read.py","--check")
    run("-IS","integrations/cue_values.py","--check")
    data = expected("readers-cues/comparison.json")
    with tempfile.TemporaryDirectory() as td:
        rows = str(Path(td)/"messages.jsonl")
        folder = str(Path(td)/"rendered")
        run("-IS","integrations/cue_evidence.py","--messages",rows)
        run("-IS","integrations/export_displays.py","--experiment","cues","--out",folder)
        scores = json.loads(run("-IS","integrations/verify_cue_read.py",folder,rows))
    for m,r in data["readers"].items():
        check(scores[m]==r["rows"] and len(scores[m])==data["plan"]["presentations"],
              m+" · Every note, source and cited answer with both or neither opening")


def verify_layout():
    run("-IS","integrations/crossread.py","--experiment","layout")
    run("-IS","integrations/layout_compare.py","--check")
    data = expected("readers-layout/comparison.json")
    with tempfile.TemporaryDirectory() as td:
        for phase in ("layout","goal-study"):
            run("-IS","integrations/export_displays.py","--experiment",phase,"--out",str(Path(td)/phase))
        raw = json.loads(run("-IS","integrations/verify_layout.py",str(Path(td)/"layout"),
                             "--originals",str(Path(td)/"goal-study")))
    for m in ("qwen","ministral"):
        fields = ("story","branch","cutoff","policy","citation","exact")
        derived = [[r[k] for k in fields] for r in data["readers"][m]["rows"]]
        check(raw[m]==derived and len(derived)==1088,
              m+" · Original sources, dates and both grades under every numbering and order")


def verify_note_positions(result,comparison,data):
    check(result["orders"]==comparison["plan"]["two_notes"] and
          sorted(result["orders"])==data["two_notes"],"Selected pairs from their actual source notes")
    for m,metrics in result["readers"].items():
        for k,labels in metrics.items():
            pairs = data["readers"][m][k]["positions"]
            for label,goals in labels.items():
                for g,counts in goals.items():
                    check(all(pairs[label][g][field]==n for field,n in counts.items()),
                          " · ".join([m,k,label,g,"First and last including every changed grade"]))


def verify_displays(experiment,positions=None):
    """Use request exports as an independent route from raw message words to the credited sets."""
    single = experiment == "single"
    comparison = expected("readers-"+experiment+"/comparison.json")
    with tempfile.TemporaryDirectory() as td:
        def export(phase):
            folder = str(Path(td)/phase)
            run("-IS","integrations/export_displays.py","--experiment",phase,"--out",folder)
            return folder
        folder = export(experiment)
        source = [] if single else ["--originals",export(experiment.replace("receipt-","goal-"))]
        result = json.loads(run("-IS","integrations/verify_displays.py",folder,*source))
        if positions is not None:
            direct = json.loads(run("-IS","integrations/verify_displays.py",folder,*source,"--by-position"))
            verify_note_positions(direct,comparison,positions)
    for model in ("qwen","ministral"):
        data = comparison["readers"][model]
        if single:
            values = {p:v["counts"] for p,v in data["views"].items()}
        else:
            values = {}
            for metric in ("citation","exact"):
                values[metric] = {}
                for group,item in data[metric].items():
                    by_date = {t:{p:d["passed"] for p,d in record["orders"].items()}
                               for t,record in item["by_dates"].items()}
                    values[metric][group] = dict(by_date=by_date, four=item["four"]["passed"])
        check(result[model] == values, experiment+" · "+model+" · Complete sets from exported inputs and replies")


def verify_objectives(phase):
    run("-IS", "integrations/crossread.py","--experiment","goal-"+phase)
    for script in ("objectives","goal_rank","goal_values"):
        run("-IS", "integrations/"+script+".py", "--experiment",phase, "--check")
    folder="readers-goal-"+phase
    data = expected(folder+"/comparison.json")
    ranking = expected(folder+"/ranks.json")
    wording = expected(folder+"/values.json")
    revised = phase == "wording"
    check((data["plan"]["calls"],data["plan"]["questions"],data["plan"]["occurrences"]) ==
          (471 if revised else 429,144,576) and not ranking["missing"] and len(ranking["observed"]) == 48,
          phase+" · Changed contributor in the question only, with 48 shared lists")
    for model,scores in (("qwen",(8,0) if revised else (3,0)),
                         ("ministral",(7,2) if revised else (4,0))):
        group = ranking["readers"][model]["valid_first"]["any"]
        tests = wording["readers"][model]["scores"]["valid_first"]["any"]["all"]
        check(all(x["before"] > x["after"] and x["scoreable"] == 48 for x in tests.values()),
              phase+" · "+model+" latest-report answer tests and source selection")
        promoted = group["matrix"]["promoted"]
        check((len(promoted["loss"]),len(promoted["gain"])) == scores and
              sum(len(v) for v in promoted.values()) == (28 if revised else 21) and
              all(x["same_notes"] and x["same_headers"] for x in group["cases"].values()) and
              sum(x["presentation"] == "order" for x in group["cases"].values()) == (30 if revised else 23),
              phase+" · "+model+" answers after the latest report moved into first place")


def verify_positions(phase):
    run("-IS", "integrations/crossread.py", "--experiment", "positions-"+phase)
    run("-IS", "integrations/fixed_positions.py", "--experiment", phase, "--check")
    data = expected("readers-positions-"+phase+"/comparison.json")
    readers = data["readers"]
    revised = phase == "wording"
    check((data["plan"]["calls"],data["plan"]["occurrences"]) == ((284,334) if revised else (280,336))
          and len(data["plan"]["paired"]) == 48 and
          all(v["controls"] == dict(n=192, grades=[], replies=[]) for v in readers.values()),
          phase+" · Matched-position repeat responses and grades")
    m = readers["ministral"]
    shifts = m["changes"]["hide"]
    lost = [r["removed"]["disagree"]["all"] for r in readers.values()]
    check(all(v["n"] == (28 if revised else 20) and v["passed"] == v["literal"] == 0 for v in lost) and
          (len(shifts["disagree"]["losses"]),len(shifts["correction"]["gains"]),len(shifts["swaps"])) ==
          ((24,19,13) if revised else (19,22,12)) and
          sorted(shifts["disagree"]["losses"]) == m["overlap"]["disagree"]["losses"],
          phase+" · Missing text with all citation labels and evidence positions kept")


def verify_transfer():
    run("-IS", "integrations/transfer.py")
    run("-IS", "integrations/crossread.py", "--experiment", "transfer")
    for script in ("transfer_compare", "transfer_values"):
        run("-IS", "integrations/"+script+".py", "--check")
    bank = expected("transfer/analysis.json")
    readers = expected("readers-transfer/comparison.json")["readers"]
    screens = expected("readers-transfer/values.json")
    check(bank["planned"] == bank["completed"] == 240 and bank["calls"] == 1440 and
          all(b["linked_full"] == b["arms"]["returned"]["attributed"] == 240
              for b in (bank["overall"]["early"],bank["overall"]["late"])) and
          all(m["usage"]["calls"] == 1017 and m["usage"]["occurrences"] == 1440 and
              m["matched_inputs"]["full_vs_linked"] == dict(common=478,identical=478,
                  different_grade=0,different_reply=0) for m in readers.values()),
          "Hindsight · 240 fresh banks and 478 identical original-message controls per reader")
    for m,pairs,earlier in (("qwen",(39,41),(39,40)),("ministral",(13,34),(4,39))):
        pair = readers[m]["across"]["returned"]["pair"]
        deadline = readers[m]["within"]["received"]["early_correction"]
        check(pair["n"] == deadline["n"] == 48 and (pair["before"],pair["after"]) == pairs and
              (deadline["before"],deadline["after"]) == earlier,
              m+" · Observed pairs across stores and early correction answers by receipt deadline")
    ordinary = screens["ordinary"]["deadlines"]["late"]
    dates = screens["dates"]["transfer"]["own_other"]
    check(ordinary["exact"] == 192 and ordinary["article"] + ordinary["term"] == 34 and
          ordinary["wrong_report"] == ordinary["other_value"] == 14 and
          dates["overall"]["named"]["both"] == 48 and dates["wrong_report"]["qwen"]["named"]["both"] == 13,
          "Second store · Answer wording, other citations and date clues")


def verify_repeat():
    """Compare write calls by operation and within-write position, ignoring reader interleaving."""
    run("-IS", "integrations/writer_check.py", "--modes", "repeat")
    run("-IS", "integrations/evidence_path.py", "--experiment", "repeat", "--check")
    def calls(phase):
        groups = {}
        with gzip.open(REPORTS / phase / "calls.jsonl.gz") as stream:
            for line in stream:
                row = json.loads(line)
                if row["phase"].endswith("/put"):
                    groups.setdefault(row["phase"],[]).append(
                        (row["input_sha256"],row["output_sha256"],row["finish"]))
        return groups
    main, repeat = calls("study"), calls("writers/repeat")
    result = expected("writers/repeat/comparison.json")
    check(len(repeat)==48 and sum(map(len,repeat.values()))==145 and
          all(v == main[k] for k,v in repeat.items()) and
          len(result["disagree"]["late"]["lost"]["both"])==8 and
          all(r["n"]==12 and not r["different_first"] and not r["different_second"]
              and all(not r[t]["changed_order_only"] and not r[t]["changed_candidates"] for t in ("early","late"))
              and all(not r["strict"][k] and not r["late"]["lost"][k] for k in ("first_only","second_only"))
              for r in result.values()),
          "Fresh Qwen control · 145 identical writer inputs and outputs and 48 matching ranked searches")


def verify_matched(phase):
    for name in ("reader_audit","reader_matrix","citation_limit","proof_sensitivity",
                 "action_changes","value_sensitivity","first_source","populations","question_mix"):
        run("-IS", f"integrations/{name}.py", "--experiment", phase, "--check")
    run("-IS", "integrations/branch_patterns.py", "--experiment", phase, "--with-readers", "--check")
    matrix = expected(f"readers-{phase}/matrix.json")
    path = expected(f"{phase}/path.json")
    audits = expected(f"readers-{phase}/audit.json")
    check(matrix["phase"] == phase and set(matrix["readers"]) == set(audits) == {"qwen","ministral"} and
          all(value["presentations"] == 16*path["observed"] for value in audits.values()) and
          len(set(value["distinct_calls"] for value in audits.values())) == 1,
          phase + " · Graph paths, answer receipts, policies, proof criteria and incompatible requests")
    if phase in ("study", "wording"):
        script = ("-IS", "integrations/verify_readers.py", "--experiment", phase)
        complete = json.loads(run(*script, "--complete"))
        groups = expected(f"readers-{phase}/populations.json")["complete"]
        for model,data in complete.items():
            scores = groups["readers"][model]["exact"]["policies"]
            check(all(item["n"]==groups["n"]==len(path["early"]["complete"]) and item["count"]==scores[v]["pair"] and
                      all(item[b]==scores[v][b] for b in ("disagree","correction")) and
                      item["pairs"]==matrix["readers"][model]["policies"][v]["pair_on_complete"]
                      for v,item in data.items()),phase + " · Recount on complete situations · " + model)
        counts = json.loads(run(*script))
        for model,data in counts.items():
            p = matrix["readers"][model]["policies"]
            check(all(entry["pairs"] == p[view]["groups"]["pair"]["passed"] and
                      all(entry[b] == p[view]["branches"][b]["late"]["cited"] for b in ("disagree","correction"))
                      for view,entry in data.items()) and len(data) == 4,
                  phase + " · Recount from reply records and call links · " + model)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--gatemem", type=Path, help="also run the optional pinned upstream rule comparison")
    cli.add_argument("--stalebench", type=Path, help="also check the released diag_graphiti.py at the pinned revision")
    args = cli.parse_args()
    if sys.version_info < (3, 11):
        cli.error("Python 3.11 or later required")
    run("-W", "error::ResourceWarning", "-m", "unittest", "discover", "-s", "tests")
    check(True, "Offline unit tests")
    inputs = json.loads(run("-m", "membench", "validate"))
    check(inputs == expected("inputs.json"), "Public, full and key digests")
    check(controls() == expected("controls.json"), "Seven structured controls")
    test = json.loads(run("-IS", "integrations/paired_adapter.py", "verify-controls", "reports/paired-controls"))
    check(test["design"]["questions"] == 480 and test["controls"]["ledger"]["overall"]["cited"] == 480
          and test["controls"]["current"]["joint"] == {"pair":48, "all_late":48, "all_ten":0},
          "Matched text protocol and clock controls")
    stress = json.loads(run("-IS", "integrations/paired_adapter.py", "verify-controls", "reports/paired-templates"))
    simple = stress["templates"]
    check(stress["design"] == test["design"] and simple["name"]["joint"]["pair"] == 48 and
          simple["day"]["cited_with_late"] == 192 and simple["prefix"]["late_context"] == 0,
          "Text-only shortcut, query-by-query reconstruction and late evidence")
    run("-m", "membench.lab", "--check", "reports/supplement.json")
    check(True, "Deadline, access lifecycle and midnight controls")
    print(run("-IS", "integrations/analyze.py", "--verify"), end="")
    trial = expected("trial/analysis.json")
    check(trial["reader_calls"] == 1280 and not trial["partial"] and
          trial["inputs"]["episode_sha256"] == inputs["suite_sha256"] and
          trial["inputs"]["engines"] == ["graphiti", "hindsight", "full"],
          "Complete primary schedule and replay")
    run("-IS", "integrations/precision.py", "--check", "reports/precision.json")
    check(True, "Repeated prompts, answers, dates and citations")
    run("-IS", "integrations/contrasts.py")
    contrasts = expected("contrasts/analysis.json")
    check(len(contrasts["rows"]) == 208 and len(contrasts["language"]["rows"]) == 80
          and len(contrasts["clocks"]["rows"]) == 52, "Paired, question-only and evidence diagnostics")
    run("-IS", "integrations/recheck.py", "--policies")
    extra = expected("recheck/analysis.json")
    check(extra["reader_calls"] == 64 and extra["inputs"]["runtime_sha256"] == trial["inputs"]["runtime_sha256"]
          and expected("recheck/policies/analysis.json")["calls"] == 128, "New stories and four read policies")
    run("-IS", "integrations/audit_pairs.py", "--check", "reports/audit-pairs.json")
    check(True, "Distinct prompts, source rules and evidence by rank")
    run("-IS", "integrations/reader_audit.py", "--experiment", "pilot", "--check")
    readers = expected("readers-pilot/audit.json")
    check(set(readers) == {"qwen", "ministral"} and
          all(r["presentations"] == 2056 and r["distinct_calls"] == 471 for r in readers.values()),
          "Identical pilot evidence, reader receipts and paired unresolved outcomes")
    for module in ("evidence_path", "reader_matrix", "citation_limit"):
        run("-IS", f"integrations/{module}.py", "--experiment", "pilot", "--check")
    check(expected("recheck/path.json")["branches"]["disagree"]["late"]["strict_path"] == 3,
          "Pilot evidence transitions, citation limits and complete reader comparisons")
    depth = json.loads(run("-IS", "integrations/paired_adapter.py", "plan", "--suite", "crowded"))
    check(depth["questions"] == 128 and depth["stores"] == 64 and set(depth["wire_sha256"]) == {"text"},
          "Four-branch text protocol with branch-invariant query IDs")
    run("-IS", "integrations/log_search.py", "--check")
    check(True, "Eight-message original log search by time, name and BM25")
    eight = recount_crowded("depth")
    verify_longer(eight,("crowded","log","depth"))
    run("-IS","integrations/quick_archive.py","--check")
    check(True,"Standalone archive · 192 inputs and 384 grades reconstructed without key or analysis files")
    run("-IS","integrations/inference_usage.py","--check")
    check(True,"Completed, failed and interrupted request totals match the raw journals")
    run("-IS","integrations/reader_tables.py","--check")
    check(True,"Supplementary reader tables match the recorded answers and paired changes")
    depth = expected("readers-depth/comparison.json")["readers"]
    for name,after,recovered,restored in (("qwen",12,8,7),("ministral",15,9,8)):
        r = depth[name]
        tests = r["changes"]
        increases = [tests[g]["five_to_all_first"] for g in ("disagree_named","displaced","missing_label")]
        check(all(v==dict(n=128,grade=[],response=[]) for v in r["controls"].values()) and
              [v["after"] for v in increases]==[after,recovered,restored] and
              increases[0]["gains"]==increases[1]["gains"] and
              len(tests["disagree_any"]["five_to_all_first"]["losses"])==7,
              name+" · Label recovery, displaced reports and full-order repeats")
    run("-IS","integrations/log_overlap.py","--check")
    overlap = expected("readers-log/overlap.json")["groups"]
    check(overlap["both"]["n"]==4 and overlap["added"]["n"]==12 and
          all(not overlap["both"][m]["latest"]["loss"] and
              len(overlap["added"][m]["latest"]["loss"])==n
              for m,n in (("qwen",6),("ministral",7))),
          "Log search · earlier account in view on all new latest-answer losses")
    scores = expected("crowded/analysis.json")
    rows = [row for row in scores["rows"] if row["branch"]=="disagree"]
    primary = eight["primary"]
    check(scores["completed"]==64 and scores["calls"]==2049 and
          primary["missing"]==scores["primary"]["missing"]==[] and
          all(primary[p]==sorted(r["story"] for r in rows if r["named"]["views"][p]["literal"])
              for p in ("returned","valid_first","valid_only","ten")) and
          sorted(set(primary["returned"])-set(primary["valid_first"]))==sorted(scores["primary"]["loss"]) and
          len(scores["primary"]["displaced"])==10 and
          sum(r["named"]["name_day"] for r in scores["rows"])==8,
          "Eight messages · 64 complete histories and 10 named reports displaced below five")
    run("-IS", "integrations/study.py")
    run("-IS", "integrations/evidence_path.py", "--experiment", "study", "--check")
    study = expected("study/analysis.json")
    proof = expected("study/path.json")
    check(study["planned"] == 240 and study["completed"] == 239 and
          study["pairs"]["paired"] == 48 and study["pairs"]["complete"] == 47 and
          proof["absent"] == [["weather","agree"]] and proof["resources"]["total"]["n"] == 2385 and
          proof["branches"]["disagree"]["late"]["lost"] == 24,
          "Matched graph receipts, complete cases, write failure and primary loss")
    simple = json.loads(run("-IS", "integrations/verify_primary.py"))
    losses = [r for r in proof["rows"] if r["branch"] == "disagree" and r["late"]["lost"]]
    passed = {b:{r["story"] for r in proof["rows"] if r["branch"] == b and r["late"]["cited"]}
              for b in ("disagree", "correction")}
    check(simple["loss_cases"] == sorted(r["story"] for r in losses) and simple["before"] == 46
          and simple["kept"] == 22 and simple["ordinary_pairs"] == len(passed["disagree"] & passed["correction"]) == 39 and
          simple["lost_ordinary_cited"] == 21 and simple["lost_no_label"] == 20 and
          simple["lost_cited_and_no_label"] == 17 and simple["both_labels_still_available"] == 27,
          "Standalone two-file recount matches the graded journals")
    source = ["--upstream", str(args.stalebench.resolve(strict=True))] if args.stalebench else []
    run("-IS", "integrations/crowded.py", *source)
    run("-IS", "integrations/evidence_budget.py", "--experiment", "crowded", "--check")
    run("-IS", "integrations/list_length.py", "--check", *source)
    run("-IS", "integrations/show_length.py", "--check", "reports/length.html")
    check(True, "Eight-message graphs, 176 searches at ten limits and the interactive evidence lists")
    run("-IS", "integrations/writer_check.py", "--modes", "alternate")
    run("-IS", "integrations/evidence_path.py", "--experiment", "alternate", "--check")
    run("-IS", "integrations/branch_patterns.py", "--experiment", "alternate", "--check")
    run("-IS", "integrations/writer_dates.py", "--experiment", "alternate", "--check")
    alternate = expected("writers/alternate/dates.json")
    check(alternate["matched"]["margins"] == [24, 4, 7, 22] and
          alternate["comparison"]["all_early"]["dated"] == 33,
          "Alternative writer · shifts between peer branches and receipt deadlines")
    run("-IS", "integrations/wording.py")
    run("-IS", "integrations/evidence_path.py", "--experiment", "wording", "--check")
    run("-IS", "integrations/writer_dates.py", "--experiment", "wording", "--check")
    run("-IS", "integrations/wording_audit.py", "--first-only", "--check")
    initial = expected("wording/first-write.json")
    recount = json.loads(run("-IS", "integrations/verify_primary.py", "--experiment", "wording"))
    changes = expected("wording/path.json")
    check(initial["n"] == initial["same_inputs"] == 239 and initial["calls_compared"] == 493 and
          initial["distinct_changed"] == 1 and initial["affected"] == ["soundcheck"] and
          changes["planned"] == changes["observed"] == 240 and changes["resources"]["total"]["n"] == 2430 and
          changes["branches"]["disagree"]["late"]["lost"] == 30,
          "Rephrased second reports · all branches and the repeated first-write control")
    changed = [r for r in changes["rows"] if r["branch"] == "disagree" and r["late"]["lost"]]
    ordinary = {b:{r["story"] for r in changes["rows"] if r["branch"] == b and r["late"]["cited"]}
                for b in ("disagree", "correction")}
    check(recount["loss_cases"] == sorted(r["story"] for r in changed) and recount["before"] == 46
          and recount["kept"] == 16 and recount["ordinary_pairs"] ==
          len(ordinary["disagree"] & ordinary["correction"]) == 37 and
          recount["lost_ordinary_cited"] == 25 and recount["lost_no_label"] == 28 and
          recount["lost_cited_and_no_label"] == 23 and recount["both_labels_still_available"] == 20,
          "Rephrased histories · Standalone recount matches the graph journal")
    for experiment in ("study", "alternate", "wording"):
        run("-IS", "integrations/check_stalebench.py", "--experiment", experiment, "--check", *source)
        run("-IS", "integrations/evidence_budget.py", "--experiment", experiment, "--check")
        check(True, experiment + " · StaleBench selectors and attainable two-report coverage" +
              (" (released source verified)" if source else " (local implementation)"))
    verify_matched("study")
    verify_matched("wording")
    run("-IS", "integrations/reader_matrix.py", "--experiment", "compare", "--check")
    run("-IS", "integrations/wording_audit.py", "--check")
    run("-IS", "integrations/topic_check.py", "--check")
    omitted = expected("topic-check.json")
    check(all(phase["observed"]["ranges"]["label"]["topics"]==12 and
              phase["common"]["ranges"]["ministral"]["correction"]["positive"]==12 and
              phase["common"]["ranges"]["ministral"]["disagree"]["negative"]==12
              for phase in omitted.values()),"Topic omissions and direct cited-answer changes")
    overlap = expected("wording/exchanges.json")["ministral"]
    joint = overlap["overlap"]["paired"]
    require_both = overlap["versions"]["wording"]["paired"]
    check(joint["n"] == 48 and len(joint["both"]) == 7 and len(joint["blocked_both"]) == 5 and
          len(require_both["exchange"]) == 14 and len(require_both["blocked"]) == 11 and
          (require_both["pooled"]["before"],require_both["pooled"]["after"]) == (52,47),
          "Same-situation reader changes in the two wordings")
    verify_repeat()
    verify_transfer()
    for phase in ("study","wording"):
        verify_positions(phase)
        verify_objectives(phase)
    run("-IS","integrations/crossread.py","--experiment","receipt-study")
    run("-IS","integrations/receipt_order.py","--experiment","study","--check")
    run("-IS","integrations/date_positions.py","--check")
    positions = expected("receipt-positions.json")
    verify_displays("receipt-study",positions["study"])
    run("-IS","integrations/crossread.py","--experiment","receipt-wording")
    run("-IS","integrations/receipt_order.py","--experiment","wording","--check")
    verify_displays("receipt-wording",positions["wording"])
    run("-IS","integrations/crossread.py","--experiment","single")
    run("-IS","integrations/one_report.py","--check")
    run("-IS","integrations/answer_choice.py","--check")
    verify_displays("single")
    verify_layout()
    verify_cue_graphs()
    verify_cue_readers()
    for session in ("stability-a", "stability-b"):
        run("-IS", "integrations/crossread.py", "--experiment", session)
    run("-IS", "integrations/stability.py", "--check")
    stable = expected("readers-study/stability.json")["readers"]
    check(len(stable) == 2 and all(r["n"] == 192 and not any(r["different"].values())
                                   for r in stable.values()),
          "Two fresh repeats · 768 separate calls with matching outputs and verdicts")
    run("-IS", "integrations/pair_review.py", "--studies", "study", "wording", "pilot", "--writers", "--check", "reports/paired.html")
    check(True, "Paired testimony explorer matches reader and graph journals")
    run("-IS", "integrations/show_chime.py", "--check", "reports/chime.html")
    check(True, "The two-message demonstration matches the six pairs of replies")
    run("-IS", "integrations/show_instruction.py", "--check", "reports/instruction.html")
    check(True, "The single-answer explorer reflects all 512 responses and their cited sources")
    run("-IS", "integrations/show_numbers.py", "--check", "reports/numbers.html")
    check(True, "Paired numberings match all 1,088 displays and 2,176 replies")
    run("-IS", "integrations/show_order.py", "--check", "reports/order.html")
    check(True, "The roof example matches all 18 combinations of date, order and question")
    run("-IS", "integrations/show_deadline.py", "--check", "reports/when.html")
    check(True, "Both time limits, all 12 chime replies and the 48-situation comparisons")
    run("-IS", "integrations/transition_figure.py", "--studies", "study", "wording", "--check", "reports/transitions.html")
    check(True, "Interactive Figure 3, answer criteria and individual grades")
    with tempfile.TemporaryDirectory() as td:
        html = Path(td) / "review.html"
        run("-IS", "integrations/review.py", "--contrasts", "reports/contrasts", "--out", str(html))
        check(file_hash(html) == file_hash(REPORTS / "review.html"), "Rebuilt evidence explorer")
        folder = Path(td) / "reviewers"
        run("-IS", "integrations/blind.py", "--out", str(folder))
        mapping = json.loads((folder / "organizer.json").read_text("utf-8"))
        check(sum(len(ids) for ids in mapping.values()) == 1280, "Blind forms cover the full primary trial")
        for scope, task, size in [("pilot", "key", 32), ("study", "key", 480), ("pilot", "evidence", 38),
                                   ("study", "evidence", 599), ("wording", "key", 480),
                                   ("wording", "evidence", 621), ("writers", "evidence", 1359),
                                   ("focus", "key", 96), ("focus", "evidence", 72), ("focus", "reply", 211),
                                   ("crowded", "key", 48), ("crowded", "evidence", 29)]:
            target = folder / (scope + "-" + task)
            run("-IS", "integrations/state_review.py", "--task", task, "--scope", scope, "--out", str(target))
            inventory = json.loads((target / "organizer.json").read_text("utf-8"))
            check(len(inventory) == size, f"Blind {scope} forms for {task}")
    for scope,n,questions,sets,dup,lost,blocked in [
            ("focus",48,96,72,24,24,20), ("crowded",16,48,29,3,10,9)]:
        summary = json.loads(run("-IS","integrations/review_join.py","--scope",scope,"--inventory"))
        check(summary==dict(situations=n,questions=questions,sets=sets,identical=dup,
                            lost_literal=lost,lost_label=blocked),
              scope+" · Question and evidence assignment links across all situations")
    if (ROOT/"rating").is_dir():
        run("-IS", "integrations/form_pages.py", "--check", "rating")
        check(True, "Blank offline worksheets match the blinded assignment")
    if (ROOT / "paper").is_dir():
        run("-IS", "paper/tables.py", "--check")
        run("-IS", "paper/bibliography.py", "--check")
        results = run("-IS", "paper/iclr/results.py")
        sections = re.findall(r"\\newcommand\{\\(\w+Rows|ReaderPrompt)\}", results)
        check(sections == ["EdgeRows", "EvidenceRows", "ReaderRows", "SourceRows", "ScoreRows",
                           "ReaderPrompt"] and sum(" & " in line for line in results.splitlines()) == 23,
              "ICLR draft · Rebuilt all five tables and the reader prompt from the synthetic studies")
        page = ROOT / "paper/index.html"
        papers = {"iclr-draft.pdf", "memory-benchmark.pdf", "technical-report.pdf", "explained.pdf"}
        demos = {"chime", "when", "length", "order", "numbers", "instruction", "transitions", "paired"}
        links = re.findall('href="([^"]+)"', page.read_text("utf-8"))
        expected_links = papers | {f"../reports/{name}.html" for name in demos}
        check(sorted(links) == sorted(expected_links) and
              all((page.parent / p).is_file() and (page.parent / p).resolve().is_relative_to(ROOT)
                  for p in links),
              "Offline reading page links")
        check(all((page.parent / p).read_bytes().startswith(b"%PDF-") for p in papers),
              "Manuscript tables, citation coverage, bibliography and PDF presence")
    if args.gatemem:
        folder = str(args.gatemem.resolve(strict=True))
        for script, filename in [("check_gatemem", "gatemem"), ("compare_rules", "rules")]:
            result = json.loads(run("-IS", f"integrations/{script}.py", folder))
            check(result == expected(filename + ".json"), "GateMem · " + filename)
    else:
        print("Optional GateMem upstream checks skipped. Supply --gatemem with the pinned source tree.")
    print("Offline replay complete. New model inference and human adjudication are separate.")


if __name__ == "__main__":
    main()
