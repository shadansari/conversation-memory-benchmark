"""Turn the first scheduled disagreement and correction into an offline demonstration."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import pair_review
from analyze import safe_payload
from membench.fixtures import canonical, iso
from receipts import require

POLICIES = ("returned", "valid_only", "full")
BRANCHES = ("disagree", "correction")
TEMPLATE = HERE / "chime-template.html"


def example(data):
    item = data["items"][0]
    first = item["first"]
    require(item["name"] == "chime" and first["author"] == "Ilia" and "bronze" in first["text"]
            and first["at"].startswith("2031-08-15") and "through August 18" in item["questions"]["late"],
            "Check the first source and question")
    variants = [item["variants"][b] for b in BRANCHES]
    second = variants[0]["second"]
    require(second["author"] == "Ravi" and "copper" in second["text"] and
            second["at"].startswith("2031-08-17") and dict(second, author="Ilia") == variants[1]["second"],
            "Expected a unique sender difference")
    messages = [first["id"], second["id"]]
    result = dict(first=first["text"], second=second["text"], question=item["questions"]["late"],
                  histories={})
    for branch, item in zip(BRANCHES, variants, strict=True):
        query = item["questions"]["late"]
        target = BRANCHES.index(branch)
        require(query["goal"] == ("bronze", "copper")[target] and query["source"] == messages[target],
                "Unexpected source key")
        first_hit, = [h for h in query["hits"] if h["sources"] == messages[:1]]
        require(not first_hit["valid"] and iso(first_hit["invalid_at"]) == iso(second["at"]) and
                item["initial"][0]["unit"] == first_hit["unit"] and item["initial"][0]["invalid_at"] is None,
                "Check the older note's end")
        views = {}
        for policy in POLICIES:
            call = query["policies"][policy]["call"]
            event = data["library"][str(call)]
            notes = []
            for statement in event["payload"]["evidence"]:
                label, = statement["reports"]
                notes.append(dict(message=messages.index(event["labels"][label]) + 1, text=statement["text"]))
            shown = [note["message"] for note in notes]
            require(sorted(shown) == ([2] if policy == "valid_only" else [1, 2]),
                    "Unexpected available reports")
            replies = {}
            for name, response in event["replies"].items():
                reply = response["response"]["reply"]
                if reply["action"] == "clarify":
                    require(name == "ministral" and policy == "valid_only" and branch == "disagree" and
                            not reply["claims"], "New clarification")
                    value, source = None, None
                else:
                    claim, = reply["claims"]
                    proof, = claim["sources"]
                    value, source = claim["value"], messages.index(proof) + 1
                    require(source in shown and value == ("bronze", "copper")[source - 1], "Changed reply")
                correct = response["cited"]
                require(correct is (target + 1 == source) and
                        correct is (policy == "full" or (policy == "returned") == (branch == "disagree")),
                        "Example scores changed")
                replies[name] = dict(value=value, source=source, correct=correct)
            require(set(replies) == {"qwen", "ministral"}, "Missing reader")
            views[policy] = dict(notes=notes, replies=replies, call=call)
        result["histories"][branch] = dict(sender=item["second"]["author"], answer=query["goal"],
                                          query=query["id"], views=views)
    return result


def render(root):
    data = example(pair_review.phase_data(root, "study"))
    raw = canonical(data).replace("&", r"\u0026").replace("<", r"\u003c").replace(">", r"\u003e")
    template = TEMPLATE.read_text("utf-8")
    require(template.count("@@DATA@@") == 1, "Wrong example template")
    return template.replace("@@DATA@@", safe_payload(raw).decode()).encode("utf-8")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = cli.parse_args()
    output = render(args.reports)
    if args.out:
        with args.out.open("xb") as stream:
            stream.write(output)
    else:
        require(output == args.check.read_bytes(), "Illustration differs from the recorded run")
    print(len(output), "bytes, SHA-256", hashlib.sha256(output).hexdigest())


if __name__ == "__main__":
    main()
