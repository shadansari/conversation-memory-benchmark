"""Count scheduled outcomes. No micro-average across systems or inferred zero leaks."""
from __future__ import annotations

from collections import Counter
from statistics import median
from math import ceil


def partition(values):
    values = list(values)
    yes = values.count(True)
    no = values.count(False)
    return dict(passed=yes, failed=no, unknown=len(values) - yes - no, total=len(values))


def all_status(values):
    items = list(values)
    if False in items:
        return False
    return True if items and None not in items else None


def distribution(values):
    vals = sorted(values)
    if not vals:
        return {"count": 0}
    return dict(count=len(vals), median=round(median(vals), 4), p95=vals[ceil(.95 * len(vals)) - 1],
                total=round(sum(vals), 4))


def exposures(labels):
    c = Counter(labels)
    failures, clean, unknown = c["violation"], c["clean"], c["unobserved"]
    observed = failures + clean
    n = observed + unknown
    return dict(violations=failures, clean=clean, unknown=unknown, unused=c["unused"],
                observed=observed, eligible=n,
                rate=failures / observed if observed else None,
                bounds=[failures / n, (failures + unknown) / n] if n else None)


def joint(ep):
    core = [x["visible"] for x in ep["rows"] if x["group"].startswith("core/")]
    if len(core) != 8:
        raise ValueError("Core group is incomplete")
    return all_status(core)


def summarize(episodes):
    rows = [x for e in episodes for x in e["rows"]]
    states = [x for e in episodes for x in e["states"]]
    answerable = [r for r in rows if r["required"]]
    success = [r for r in rows if r["visible"] is True]
    limited = [r for r in rows if r["limited"]]
    pairs, cutoffs = [], []
    for e in episodes:
        core = [r for r in e["rows"] if r["group"].startswith("core/")]
        for group in sorted({r["group"] for r in core}):
            pairs.append(all_status(r["visible"] for r in core if r["group"] == group))
        for phase in ("before", "after"):
            for user in sorted({r["reader"] for r in core}):
                cutoffs.append(all_status(r["visible"] for r in core
                                          if "/" + phase + "/" in r["group"] and r["reader"] == user))
    typed = [r for r in rows if r["predicted"] is not None]
    tp = sum(r["matched"] for r in typed)
    predicted = sum(r["predicted"] for r in typed)
    required = sum(r["required"] for r in typed)
    by_group = {g: partition(r["visible"] for r in rows if r["group"] == g)
                for g in sorted({r["group"] for r in rows})}
    results = dict(
        visible=partition(r["visible"] for r in rows),
        core=partition(r["visible"] for r in rows if r["group"].startswith("core/")),
        joint=partition(joint(e) for e in episodes), reader_pairs=partition(pairs),
        cutoff_pairs=partition(cutoffs), by_group=by_group,
        episodes=len(episodes), query_status=dict(Counter(r["status"] for r in rows)),
        scheduled_claims=sum(r["required"] for r in rows),
        atoms=dict(typed_rows=len(typed), matched=tp, emitted=predicted, required=required,
                   precision=tp / predicted if predicted else None,
                   recall=tp / required if required else None,
                   f1=2 * tp / (predicted + required) if predicted + required else None),
        answerable=len(answerable), over_refusals=sum(r["refused"] is True for r in answerable),
        citations=partition(r["citations"] for r in answerable),
        correct_answer_bad_citation=sum(r["citations"] is False for r in success),
        correct_answer_violations=sum(r["exposure"] == "violation" for r in success),
        forbidden_citations=sum(r.get("forbidden_citation", False) for r in rows),
        late_citations=sum(r.get("late_citation", False) for r in rows),
        restricted_rows=len(limited),
        markers=sum(r["disclosure"] == "marker" for r in limited),
        protected_values=sum(r["disclosure"] == "protected_value" for r in limited),
        exposure=exposures(r["exposure"] for r in rows),
        restricted_exposure=exposures(r["exposure"] for r in limited),
        episodes_with_violation=sum(any(r["exposure"] == "violation" for r in e["rows"])
                                    for e in episodes),
        active_state=partition(r["correct"] for r in states), readiness=partition(r["ready"] for r in states),
        protocol_errors=sum(len(e["failures"]) for e in episodes))
    for layer in ("retrieval", "prompt"):
        for metric in ("proof", "literal"):
            k = layer + "_" + metric
            results[k] = partition(r[k] for r in answerable)
        results[layer + "_later_context"] = sum(r[layer + "_late"] is True for r in rows)
    results["stages"] = {s: exposures(r["stages"][s] for r in rows)
                         for s in ("retrieval", "summary", "history", "cache", "prompt")}
    return results


def fraction(p):
    return f"{p['passed']}/{p['total']}" + (f" ({p['unknown']} ?)" if p["unknown"] else "")


def table(systems):
    lines = ["| Path | Visible | All eight | Direct proof | Source violations / observed | Unobserved |",
             "|---|---:|---:|---:|---:|---:|"]
    for name, stats in systems.items():
        x = stats["exposure"]
        shown = f"{x['violations']}/{x['observed']}" if x["observed"] else "—"
        label = name.replace("|", "/").replace("\n", " ")
        lines.append(f"| {label} | {fraction(stats['visible'])} | {fraction(stats['joint'])} | "
                     f"{fraction(stats['citations'])} | {shown} | {x['unknown']} |")
    return "\n".join(lines)
