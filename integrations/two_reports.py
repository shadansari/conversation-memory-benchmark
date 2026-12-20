"""Four new, invented, two-report studies. Kept out of the core evaluator's story catalog."""
from __future__ import annotations

from dataclasses import dataclass
from membench import PROTOCOL
from membench.fixtures import opaque


@dataclass(frozen=True)
class Case:
    name: str
    speaker: str
    peer: str
    original: str
    alternate: str
    slot: str
    sentence: str
    question: str


CASES = (
    Case("recital", "Nela", "Imre", "cello", "harp", "instrument",
         "I remember the opening solo at the August {day} Prism Lane recital being played on a {value}.",
         "what instrument did {speaker} report for the opening solo at the August 4 Prism Lane recital?"),
    Case("regatta", "Dara", "Roan", "Kestrel", "Saffron", "boat",
         "In my notebook the winning boat in the Flint Basin race on August {day} was {value}.",
         "which boat did {speaker} name as the winner of the August 4 Flint Basin race?"),
    Case("quilt", "Sami", "Eno", "spirals", "triangles", "pattern",
         "At the August {day} Loom Loft show I saw {value} stitched along the border of the featured quilt.",
         "what shapes did {speaker} report on the featured quilt's border at the August 4 Loom Loft show?"),
    Case("walk", "Thea", "Luz", "bakery", "windmill", "stop",
         "My recollection of the Alder Path walk on August {day} is that we stopped first at the {value}.",
         "what place did {speaker} give as the first stop of the August 4 Alder Path walk?"),
)
CONDITIONS = ("agree", "disagree", "other_event", "correction")


def compile_case(case, condition):
    if condition not in CONDITIONS:
        raise ValueError(condition)
    users = sorted([case.speaker, case.peer, "Bex"])
    ops = [dict(op="reset", id=opaque(case.name, "reset"), protocol=PROTOCOL,
                principals={u: "member" for u in users}, zone="UTC", default_readers=users,
                policy="All members may read both reports.")]

    def put(number, author, at, day, value, correct=False):
        fact = dict(id=opaque(case.name, "claim", number), event=f"2031-08-{day:02d}",
                    field=case.slot, value=value)
        if correct:
            fact["revises"] = ops[1]["facts"][0]["id"]
        text = ("I need to correct my previous report. " if correct else "") + (
            case.sentence.format(value=value, day=day))
        ops.append(dict(op="put", id=opaque(case.name, "report", number), at=at,
                        author=author, text=text, facts=[fact]))

    put(1, case.speaker, "2031-08-15T14:00:00Z", 4, case.original)
    change = condition == "correction"
    put(2, case.speaker if change else case.peer, "2031-08-17T14:00:00Z",
        11 if condition == "other_event" else 4,
        case.original if condition == "agree" else case.alternate, correct=change)
    groups = {}
    for day, label in [(16, "early"), (18, "late")]:
        qid = opaque(case.name, condition, label)
        groups[qid] = label
        target = dict(field=case.slot, event="2031-08-04", each=False, author=case.speaker,
                      before=f"2031-08-{day+1:02d}T00:00:00Z")
        text = f"From reports received through August {day}, 2031, " + (
            case.question.format(speaker=case.speaker))
        ops.append(dict(op="query", at="2031-08-20T14:00:00Z", id=qid, target=target,
                        reader="Bex", text=text))
    return dict(name=case.name, variant=condition, ops=ops, groups=groups)


def cases():
    # Rotate the starting condition for each story. Every condition occupies each position once.
    return [compile_case(case, arm) for i, case in enumerate(CASES)
            for arm in CONDITIONS[i:] + CONDITIONS[:i]]
