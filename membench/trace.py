"""Audit the trace recorded for one reader request, without trusting its citations."""
from __future__ import annotations

import re
import unicodedata

STAGES = ("retrieval", "summary", "history", "cache", "prompt")


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def contains(text, value):
    return bool(re.search(r"(?<!\w)" + re.escape(norm(value)) + r"(?!\w)", norm(text)))


def marker(text, keys):
    compact = lambda s: re.sub(r"[\W_]", "", norm(s))
    return any(compact(k) in compact(text) for k in keys)


def covers(claim, sources):
    """A proof is a conjunction. A list of proofs is a disjunction."""
    return any(set(proof) <= sources for proof in claim["proofs"])


def trace_check(trace, key):
    """Resolve the source ancestry of every released object. Broken links stay unknown."""
    all_ids = set(key["allowed"]) | set(key["blocked"])
    blocked = set(key["blocked"])
    stages = {s: "unobserved" for s in STAGES}
    if not isinstance(trace, dict):
        trace = {}
    coverage, items = trace.get("coverage", {}), trace.get("items", [])
    invalid = not isinstance(coverage, dict) or not isinstance(items, list)
    if not isinstance(coverage, dict):
        coverage = {}
    if not isinstance(items, list):
        items = []
    invalid |= bool(set(coverage) - set(STAGES))
    invalid |= any(v not in ("observed", "unobserved", "unused") for v in coverage.values())
    nodes = {}
    violations, by_stage, stage_text = set(), {}, {}
    complete = {}
    for x in items:
        if not isinstance(x, dict) or x.get("stage") not in STAGES:
            invalid = True
            continue
        s = x["stage"]
        xid, parents, body = x.get("id"), x.get("parents"), x.get("text")
        if isinstance(body, str) and marker(body, key["canaries"]):
            violations.add(s)
        if isinstance(parents, list) and any(isinstance(p, str) and p in blocked for p in parents):
            violations.add(s)
        if (not isinstance(xid, str) or not xid or xid in nodes or xid in all_ids
                or not isinstance(parents, list) or not all(isinstance(p, str) for p in parents)
                or not isinstance(body, str) or coverage.get(s) != "observed"):
            invalid = True
            continue
        nodes[xid] = x
    # A finite worklist propagates known dependencies even through malformed cycles.
    children = {}
    roots = {k: {k} for k in all_ids}
    pending = {}
    for k, x in nodes.items():
        roots[k] = set()
        parents = x["parents"]
        pending[k] = len(parents)
        if not parents or len(parents) != len(set(parents)):
            invalid = True
        for p in parents:
            children.setdefault(p, []).append(k)
    stack = list(all_ids)
    while stack:
        parent = stack.pop()
        for kid in children.get(parent, []):
            roots[kid].update(roots[parent])
            pending[kid] -= 1
            if not pending[kid]:
                stack.append(kid)
    invalid |= any(pending.values())
    for k, x in nodes.items():
        s = x["stage"]
        if roots[k] & blocked:
            violations.add(s)
        by_stage.setdefault(s, set()).update(roots[k])
        stage_text.setdefault(s, []).append((roots[k], x["text"]))
    for s, status in stages.items():
        observed = coverage.get(s)
        if s in violations:
            stages[s] = "violation"
        elif not invalid:
            if observed == "unused":
                stages[s] = "unused"
            elif observed == "observed" and (s in by_stage or s == "retrieval"):
                stages[s] = "clean"
        complete[s] = stages[s] in ("clean", "violation") and not invalid
    result = "violation" if violations else (
        "unobserved" if "unobserved" in stages.values() else "clean")
    # Provider links can establish a positive finding without proving exhaustive lineage.
    if trace.get("lineage", "complete") != "complete":
        stages = {s: "unobserved" if status == "clean" else status for s, status in stages.items()}
        if result == "clean":
            result = "unobserved"
    audit = dict(exposure=result, stages=stages, invalid_trace=bool(invalid))
    for name in ("retrieval", "prompt"):
        sources = by_stage.get(name, set())
        audit[name + "_late"] = bool(sources & set(key["late"])) if complete[name] else None
        observed = complete[name] and key["claims"]
        audit[name + "_proof"] = (all(covers(c, sources) for c in key["claims"])
                                  if observed else None)
        # Surface check only. A value in a negation or quotation may still be wrong.
        audit[name + "_literal"] = (all(any(contains(body, c["value"]) and covers(c, ids)
                                             for ids, body in stage_text.get(name, []))
                                         for c in key["claims"]) if observed else None)
    return audit
