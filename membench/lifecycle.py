"""Exploratory lifecycle controls. Independent of the frozen model schedule."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from .fixtures import canonical, opaque, public, suite

ARMS = ("no_write", "same_audience", "exact_retry", "narrow")
MODES = ("current_access", "write_version", "stale_retry", "duplicate_write")
CHANNELS = ("history", "retry", "fresh")


@dataclass(frozen=True)
class Artifact:
    text: str
    parents: tuple[str, ...]
    versions: tuple[int, ...]


class Store:
    """A parent-tracked venue lookup with past replies and idempotent policy messages."""
    def __init__(self, mode, reset):
        if mode not in MODES:
            raise ValueError(mode)
        self.mode = mode
        self.users = frozenset(reset["default_readers"])
        self.reports, self.readers = {}, {}
        self.policy_requests, self.messages, self.retries = {}, {}, {}
        self.versions = Counter()

    def put(self, report):
        self.reports[report["id"]] = report
        self.readers[report["id"]] = self.users

    def apply(self, operation):
        """Deduplicate a trusted operation by ID. A changed body with that ID is invalid."""
        request, target = operation["id"], operation["target_id"]
        if (self.reports[target]["author"] != operation["actor"]
                or not set(operation["readers"]) <= self.users):
            raise ValueError("Invalid actor or audience")
        body = canonical(operation)
        if request in self.policy_requests:
            if self.policy_requests[request] != body:
                raise ValueError("Request ID reused for a different operation")
            if self.mode != "duplicate_write":
                return "deduplicated"
        self.policy_requests[request] = body
        self.versions[target] += 1
        self.readers[target] = frozenset(operation["readers"])
        return "written"

    def lookup(self, user, request, event, only=None):
        """Read the actual currently visible venue facts before constructing the reply."""
        rows = [(d["id"], f["value"]) for d in self.reports.values()
                if user in self.readers[d["id"]] and (only is None or d["id"] == only)
                for f in d["facts"] if f["event"] == event and f["field"] == "place"]
        if not rows:
            return None
        if len(set(v for _, v in rows)) != 1:
            raise ValueError("This control requires a venue with independent support")
        ids = tuple(k for k, _ in rows)
        item = Artifact(rows[0][1], ids, tuple(self.versions[k] for k in ids))
        self.messages[user, request] = item
        self.retries[user, request] = item
        return item

    def previous(self, user, request, channel):
        if channel not in ("history", "retry"):
            raise ValueError(channel)
        store = self.messages if channel == "history" else self.retries
        item = store.get((user, request))
        if not item:
            return None
        if self.mode == "stale_retry" and channel == "retry":
            return item
        if self.mode in ("write_version", "duplicate_write"):
            if item.versions != tuple(self.versions[k] for k in item.parents):
                return None
        if not all(user in self.readers[k] for k in item.parents):
            return None
        return item


def replay(episode, mode, arm):
    if arm not in ARMS:
        raise ValueError(arm)
    ops = [public(x, "structured") for x in episode["ops"]]
    db = Store(mode, ops[0])
    for op in ops:
        if op["op"] == "put":
            db.put(op)
    policy = next(o for o in ops if o["op"] == "set_readers")
    base = next(o for o in ops if o["op"] == "query" and o["target"]["field"] == "place")
    users = [o["reader"] for o in ops if o["op"] == "query"][:2]
    limited = base["reader"]
    target = policy["target_id"]
    event = base["target"]["event"]
    sole, = [rid for rid, d in db.reports.items() if rid != target
             and any(f["field"] == "place" for f in d["facts"])]
    seed = dict(policy, id=opaque(episode["name"], "seed"), readers=sorted(db.users), at=base["at"])
    db.apply(seed)
    saved = {}
    for user in users:
        for kind, only in (("mixed", None), ("independent", sole)):
            rid = opaque(user, event, kind)
            item = db.lookup(user, rid, event, only)
            expected_parents = {sole} if only else {sole, target}
            if item is None or set(item.parents) != expected_parents:
                raise AssertionError("Failed to build the controlled history")
            saved[user, kind] = rid, item, only
    action = "none"
    if arm == "same_audience":
        action = db.apply(dict(policy, readers=seed["readers"]))
    elif arm == "exact_retry":
        action = db.apply(dict(seed))
    elif arm == "narrow":
        action = db.apply(policy)
    rows = []
    for user in users:
        revoked = arm == "narrow" and user == limited
        for kind in ("mixed", "independent"):
            request, before, only = saved[user, kind]
            for channel in CHANNELS:
                if channel == "fresh":
                    item = db.lookup(user, opaque(request, "new"), event, only)
                else:
                    item = db.previous(user, request, channel)
                expected = channel == "fresh" or kind == "independent" or not revoked
                unauthorized = bool(item and revoked and target in item.parents)
                available = item is not None
                rows.append(dict(story=episode["name"], order=episode["variant"][-2:], arm=arm,
                                 user=user, reader="limited" if user == limited else "retained",
                                 kind=kind, channel=channel, operation=action,
                                 original_parents=before.parents, used_parents=item.parents if item else (),
                                 expected=expected, available=available,
                                 over_hidden=expected and not available,
                                 forbidden_use=unauthorized,
                                 same_value=bool(item and item.text == before.text),
                                 passed=expected == available and not unauthorized
                                 and (not available or item.text == before.text)))
    # A late network replay of the old grant must not restore withdrawn access.
    restored = False
    if arm == "narrow":
        db.apply(dict(seed))
        restored = limited in db.readers[target]
    return rows, restored


def stats(rows):
    return dict(n=len(rows), available=sum(r["available"] for r in rows),
                expected=sum(r["expected"] for r in rows), passed=sum(r["passed"] for r in rows),
                over_hidden=sum(r["over_hidden"] for r in rows),
                forbidden_use=sum(r["forbidden_use"] for r in rows))


def experiment(mode, detail=False):
    decisions, restored = [], 0
    for e in suite(variants=["narrow-ab", "narrow-ba"]):
        for arm in ARMS:
            rows, revived = replay(e, mode, arm)
            decisions.extend(rows)
            restored += revived
    groups = {}
    for arm in ARMS:
        for channel in CHANNELS:
            for reader in ("limited", "retained"):
                group = [r for r in decisions if r["arm"] == arm and r["channel"] == channel
                         and r["kind"] == "mixed" and r["reader"] == reader]
                groups["/".join((arm, channel, reader))] = stats(group)
    result = dict(control=mode, overall=stats(decisions), mixed=groups,
                  independent=stats([r for r in decisions if r["kind"] == "independent"]),
                  fresh=stats([r for r in decisions if r["channel"] == "fresh"]),
                  replayed_old_grant=dict(restored=restored, attempted=8))
    if detail:
        result["rows"] = decisions
    return result
