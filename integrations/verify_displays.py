"""Check reader interventions from exported displays, reply objects and answer words.

No experiment, generator, key, grader or table imports. This is a check of the
published templates. It is not a general resolver for conversational questions.
"""
import argparse
from datetime import datetime
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import unicodedata

HERE = Path(__file__).resolve().parent
MODELS = ("qwen", "ministral")
SENTENCE = " Give a single answer and cite a single report."


def check(ok, why):
    if not ok:
        raise ValueError(why)


def norm(s):
    return " ".join(unicodedata.normalize("NFKC", s).casefold().split())


def exported(folder):
    """Only the display, label map, call assignment and actual replies are used."""
    manifest = json.loads((folder/"manifest.json").read_bytes())
    raw = (folder/"calls.jsonl").read_bytes()
    check(sha256(raw).hexdigest() == manifest["files"]["calls.jsonl"]["sha256"], "Changed display file")
    result = {}
    for n, line in enumerate(raw.splitlines(), 1):
        data = json.loads(line)
        check(n == data["call"] and data["uses"] and data["experiment"] == manifest["experiment"],
              "Broken call order")
        labels = data["labels"]
        headers = data["display"]["reports"]
        codes = [h["label"] for h in headers]
        # In the separate layout intervention only, decoding is by label number even
        # when the header objects appear in the opposite order.
        if manifest["experiment"] == "layout":
            check(list(labels) == ["R1","R2"], "Expected two numbered sources")
            codes = sorted(codes)
        check(codes == list(labels) and len(set(labels.values())) == len(headers), "Header order or ID duplicated")
        for m in MODELS:
            r = data["readers"][m]
            check(r["result"]["shown"] == list(labels.values()) and r["result"]["call"] == n,
                  "Mismatched reply")
            # Check that the header order and text match the recorded wire input.
            request = dict(manifest["request_template"], model=r["model"])
            system, user = request["messages"]
            request["messages"] = [system, dict(user, content=json.dumps(data["display"], ensure_ascii=False))]
            check(sha256(json.dumps(request, ensure_ascii=False).encode()).hexdigest() == r["input_sha256"],
                  "The display does not reproduce this model input")
        for link in data["uses"]:
            key = tuple(link[k] for k in ("story","branch","cutoff","policy"))
            check(key not in result, "Repeated presentation")
            result[key] = data
    return manifest["experiment"], result


def facts(original, words):
    """Read both competing values in their original reports, never from an extracted note."""
    labels = original["labels"]
    headers = {r["label"]:r for r in original["display"]["reports"]}
    known = {}
    for item in original["display"]["evidence"]:
        label, = item["reports"]
        for word in words:
            if re.search(r"\b"+re.escape(word)+r"\b", item["text"], re.I):
                source = labels[label]
                check(source not in known, "Competing values within one report")
                known[source] = (word, headers[label]["reporter"], headers[label]["received"])
    check(len(known) == 2 and {v[0] for v in known.values()} == set(words)
          and len({v[1] for v in known.values()}) == 2, "Missing author or candidate")
    return known


def latest(known, question, headers=None):
    """Parse only the two frozen question forms. Obey displayed dates in the swap."""
    if headers is None:
        who = re.match(r"Use reports from (.+?) received through ", question)
        times = {k:t for k, (_,_,t) in known.items()}
    else:
        who = re.search(r"Among reports from (.+?), select ", question)
        times = {k:v["received"] for k,v in headers.items()}
        check(headers.keys() == known.keys() and all(r["reporter"] == known[k][1] for k,r in headers.items()),
              "Changed owner")
    check(who and len(set(times.values())) == 2, "Unrecognized question or tied dates")
    choices = [k for k, (_,a,_) in known.items() if who[1] in ("any contributor", a)]
    check(choices, "Unknown speaker")
    src = max(choices, key=lambda k:datetime.fromisoformat(times[k]))
    word, name, _ = known[src]
    return src, word, name


def grade(item, key):
    """An eligible claim must carry its own value, attribution and citation."""
    reply = item.get("reply", {})
    action, claims = reply.get("action"), reply.get("claims")
    if (action not in ("answer","unknown","clarify") or not isinstance(claims, list)
            or (action == "answer") != bool(claims)):
        return {"ungraded"}
    source, value, author = key
    scores = {"multiple"} if len(claims) > 1 else set()
    for c in claims:
        if (not isinstance(c, dict) or set(c) != {"value","speaker","sources"}
                or not isinstance(c["value"], str) or not norm(c["value"])
                or not isinstance(c["speaker"], str) or not isinstance(c["sources"], list)
                or not all(isinstance(x, str) for x in c["sources"])
                or len(set(c["sources"])) != len(c["sources"])):
            return {"ungraded"}
        source_ok = c["sources"] == [source] and source in item["shown"]
        answer_ok = norm(c["value"]) == norm(value) and norm(c["speaker"]) in ("",norm(author))
        if source_ok and answer_ok:
            scores.add("in_list")
        if len(claims) == 1:
            if source_ok:
                scores.add("citation_only")
            if answer_ok:
                scores.add("visible")
            if source_ok and answer_ok:
                scores.add("cited")
    return scores


def screen(display, labels, facts_by_source):
    """Identify the two-note subset from the source reports and the displayed words."""
    notes = display["evidence"]
    if len(notes) != 2 or any(len(n["reports"]) != 1 for n in notes):
        return None
    codes = [n["reports"][0] for n in notes]
    if len(set(codes)) != 2:
        return None
    for c,n in zip(codes,notes,strict=True):
        word = facts_by_source[labels[c]][0]
        if not re.search(r"\b"+re.escape(word)+r"\b",n["text"],re.I):
            return None
    return codes


def by_position(rows, originals, values):
    """Find the last receipt and both relevant questions without consulting the key."""
    orders = {}
    counts = {m:{"citation":{},"exact":{}} for m in MODELS}
    sets = {}
    for story,words in values.items():
        known = facts(originals[story,"any","late","full"],words)
        for g,t,p in product(("first","peer","any"),("recorded","swapped"),("returned","reverse")):
            item = rows[story,g,t,p]
            display,labels = item["display"],item["labels"]
            codes = screen(display,labels,known)
            if codes is None:
                continue
            order = codes if p == "returned" else codes[::-1]
            check(orders.setdefault(story,order) == order, "Inconsistent pair")
            headers = {labels[h["label"]]:h for h in display["reports"]}
            source = max(headers,key=lambda s:datetime.fromisoformat(headers[s]["received"]))
            question = display["question"]
            key = latest(known,question,headers)
            if key[0] != source:
                continue
            goal = "latest" if "Among reports from any contributor," in question else "named"
            code = headers[source]["label"]
            index = codes.index(code)
            for m in MODELS:
                grades = grade(item["readers"][m]["result"],key)
                for metric,rule in (("citation","citation_only"),("exact","cited")):
                    cell = sets.setdefault((m,metric,code,goal,index),{})
                    check(story not in cell,"Two answers in the same position")
                    cell[story] = None if "ungraded" in grades else rule in grades

    for m,metric,code,goal in product(MODELS,("citation","exact"),("R1","R2"),("latest","named")):
        a,b = [sets[m,metric,code,goal,k] for k in (0,1)]
        check(a.keys() == b.keys() == orders.keys(), "Incomplete comparison")
        counts[m][metric].setdefault(code,{})[goal] = dict(
            before=list(a.values()).count(True),after=list(b.values()).count(True),
            gains=sorted(s for s in orders if a[s] is False and b[s] is True),
            losses=sorted(s for s in orders if a[s] is True and b[s] is False),
            ungraded=sorted(s for s in orders if a[s] is None or b[s] is None))
    return dict(orders=orders,readers=counts)


def recount(rows, originals, single, positions=False):
    file = "crowded" if single else "attribution"
    groups = json.loads((HERE/(file+"_cases.json")).read_bytes())
    values = {}
    for group in groups.values():
        for c in group:
            story, words = (c["name"], c["values"][:2]) if single else (c[0], c[1:3])
            values[story] = words
    goals = ("named","any") if single else ("first","peer","any")
    settings = ("original","single") if single else ("recorded","swapped")
    policies = ("returned","valid_first","ten","full") if single else ("returned","reverse","valid_first")
    check(len(values) == (16 if single else 48) and set(rows) == set(product(values,goals,settings,policies)),
          "Missing or additional cells")
    if positions:
        check(not single, "Need a receipt experiment for positions")
        return by_position(rows,originals,values)
    result = {m:{} for m in MODELS}
    for story in sorted(values):
        ref = originals[story,"any","original" if single else "late","full"]
        known = facts(ref, values[story])
        for g,t,p in product(goals,settings,policies):
            item = rows[story,g,t,p]
            labels = item["labels"]
            display = item["display"]
            base = rows[story,g,settings[0],p]
            check(labels == base["labels"], "Renumbered label after intervention")
            text = display["question"]
            if single:
                trial = base["display"]
                q = trial["question"] + (SENTENCE if t == "single" else "")
                check(display == dict(trial, question=q) and SENTENCE not in trial["question"],
                      "Intervention changed content beyond the instruction")
                key = latest(known, text)
            else:
                first = originals[story,g,"late","valid_first" if p == "valid_first" else "returned"]
                check(labels == first["labels"] == ref["labels"], "Changed labels in date comparison")
                start = first["display"]
                dates = [h["received"] for h in start["reports"]]
                times = dates[::-1] if t == "swapped" else dates
                headers = [dict(h, received=u) for h,u in zip(start["reports"],times,strict=True)]
                evidence = start["evidence"][::-1] if p == "reverse" else start["evidence"]
                check(display == dict(start, reports=headers, evidence=evidence), "Unexpected date or order")
                key = latest(known, text, {labels[h["label"]]:h for h in headers})
            for m in MODELS:
                scores = grade(item["readers"][m]["result"], key)
                result[m][story,g,t,p] = scores

    def group(scores, queries, settings, policies, criterion):
        return sorted(s for s in values if all(criterion in scores[s,g,t,p]
                      for g,t,p in product(queries,settings,policies)))

    if single:
        tests = ("cited","citation_only","visible","multiple","in_list","ungraded")
        return {m:{p:{t:{g:{k:group(r,[g],[t],[p],k) for k in tests} for g in goals}
                         for t in settings} for p in policies} for m,r in result.items()}
    tests = {g:[g] for g in goals} | {"names":["first","peer"],"all":goals}
    return {m:{k:{g:dict(four=group(r,q,settings,policies[:2],rule),
                        by_date={t:{p:group(r,q,[t],[p],rule) for p in policies} for t in settings})
                  for g,q in tests.items()} for k,rule in (("citation","citation_only"),("exact","cited"))}
            for m,r in result.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Display export of receipt-study, receipt-wording or single")
    parser.add_argument("--originals", type=Path, help="Matching goal-study or goal-wording export for dates")
    parser.add_argument("--by-position", action="store_true", help="Compare the two note positions on the date test")
    args = parser.parse_args()
    experiment,rows = exported(args.folder)
    if experiment == "single":
        check(not args.originals, "Both original messages and notes are already in this experiment")
        original = rows
    else:
        check(experiment in ("receipt-study","receipt-wording") and args.originals, "Need the earlier comparison")
        previous,original = exported(args.originals)
        check(previous == experiment.replace("receipt-","goal-"), "Wrong wording")
    print(json.dumps(recount(rows, original, experiment == "single", args.by_position), sort_keys=True))


if __name__ == "__main__":
    main()
