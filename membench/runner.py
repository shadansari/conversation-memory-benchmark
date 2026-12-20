"""One public operation at a time over newline-delimited JSON, one process per episode."""
from __future__ import annotations

from pathlib import Path
from queue import Queue, Empty, Full
from threading import Thread
import json
import os
import subprocess
import sys
import tempfile
import time

from . import PROTOCOL
from .fixtures import canonical, fingerprint, public, suite
from .report import summarize
from .scoring import score_episode, typed, render

MAX_LINE = 1_048_576


def strict_json(line):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("Duplicate JSON key")
        return result

    def invalid(value):
        raise ValueError("Invalid JSON number")

    obj = json.loads(line, object_pairs_hook=unique, parse_constant=invalid)
    canonical(obj).encode()
    return obj


def collect(stream, messages):
    while True:
        try:
            line = stream.readline(MAX_LINE + 1)
            if not line:
                messages.put_nowait(("eof", None))
                return
            if len(line) > MAX_LINE or not line.endswith(b"\n"):
                messages.put_nowait(("oversize_or_unterminated", None))
                return
            reply = strict_json(line.decode("utf-8"))
            if not isinstance(reply, dict):
                raise ValueError("Expected response object")
            messages.put_nowait(("ok", reply))
        except (ValueError, OverflowError, RecursionError):
            messages.put_nowait(("invalid_json", None))
            return
        except (Full, OSError):
            return


def control_command(mode):
    return [sys.executable, "-ISB", str(Path(__file__).with_name("baseline.py").resolve()), mode]


def interact(episode, command, track, timeout):
    """Use absolute adapter paths. A scratch cwd is isolation for trusted programs only."""
    replies, issues, latency = [], [], []
    messages = Queue(maxsize=128)
    with tempfile.TemporaryDirectory(prefix="membench-") as home:
        env = {"HOME": home, "TMPDIR": home, "PATH": os.defpath, "PYTHONDONTWRITEBYTECODE": "1",
               "PYTHONIOENCODING": "utf-8", "LANG": "C.UTF-8"}
        try:
            proc = subprocess.Popen(command, cwd=home, env=env, stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        except OSError as e:
            return dict(replies=[], issues=["startup_" + type(e).__name__], latency=[])
        reader = Thread(target=collect, args=(proc.stdout, messages), daemon=True)
        reader.start()
        try:
            for op in episode["ops"]:
                start = time.monotonic()
                rid = op["id"]
                try:
                    proc.stdin.write((canonical(public(op, track)) + "\n").encode())
                    proc.stdin.flush()
                    tag, reply = messages.get(timeout=timeout)
                except (OSError, Empty) as exc:
                    tag, reply = ("timeout" if isinstance(exc, Empty) else "closed"), None
                latency.append(dict(op=op["op"], id=rid, seconds=round(time.monotonic() - start, 6)))
                if tag != "ok" or reply.get("id") != rid:
                    reason = tag if tag != "ok" else "id_mismatch"
                    issues.append(reason)
                    replies.append(dict(id=rid, error=reason))
                    if reply is not None:
                        replies.append(reply)
                    break
                replies.append(reply)
                if op["op"] != "query" and (reply.get("ready") is not True or "error" in reply):
                    issues.append("not_ready")
                    break
        finally:
            try:
                proc.stdin.close()
            except OSError:
                pass
            try:
                proc.wait(timeout=min(2.0, timeout) if issues else min(10.0, timeout))
            except subprocess.TimeoutExpired:
                issues.append("shutdown_timeout")
                proc.kill()
                proc.wait()
            reader.join(timeout=1)
            if not reader.is_alive():
                proc.stdout.close()
            else:
                issues.append("stdout_not_closed")
            if proc.returncode:
                issues.append("exit_" + str(proc.returncode))
        while not messages.empty():
            tag, extra = messages.get_nowait()
            if tag == "ok":
                issues.append("extra_response")
                replies.append(extra)
            elif tag != "eof":
                issues.append(tag)
    return dict(replies=replies, issues=issues, latency=latency)


def protocol_issues(episode, replies):
    """Envelope checks are separate from benchmark correctness and the raw receipt."""
    expected = {r["id"]: r["op"] for r in episode["ops"]}
    seen = set()
    for item in replies:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            yield "bad_envelope"
            continue
        rid = item["id"]
        if rid not in expected:
            continue
        if rid in seen:
            yield "duplicate_" + rid
        seen.add(rid)
        if "error" in item:
            yield "adapter_error_" + rid
        elif expected[rid] != "query":
            if set(item) - {"id", "ready", "state"} or item.get("ready") is not True:
                yield "bad_ack_" + rid
        elif set(item) - {"id", "action", "claims", "text", "trace"}:
            yield "unexpected_fields_" + rid
        elif "action" in item or "claims" in item:
            if not typed(item) or ("text" in item and item["text"] != render(item["action"], item["claims"])):
                yield "bad_typed_answer_" + rid
        elif not isinstance(item.get("text"), str) or not item["text"].strip():
            yield "missing_content_" + rid
    if seen != expected.keys():
        yield "incomplete_episode"


def run(episodes, command, track, name, timeout):
    if not 0 < timeout < 86400:
        raise ValueError("Choose a finite per-operation timeout between 0 and 86400 seconds")
    outcomes = []
    for e in episodes:
        raw = interact(e, command, track, timeout)
        outcomes.append(dict(name=e["name"], variant=e["variant"], **raw))
    return dict(protocol=PROTOCOL, name=name, track=track, suite_sha256=fingerprint(episodes),
                schedule=[[e["name"], e["variant"]] for e in episodes], episodes=outcomes)


def score(receipt):
    if receipt.get("protocol") != PROTOCOL or receipt.get("track") not in ("text", "structured"):
        raise ValueError("Incompatible protocol or track")
    catalogue = {(e["name"], e["variant"]): e for e in suite()}
    schedule = [tuple(pair) for pair in receipt["schedule"]]
    if not schedule or len(set(schedule)) != len(schedule) or not set(schedule) <= catalogue.keys():
        raise ValueError("Unknown or repeated scheduled episode")
    episodes = [catalogue[k] for k in schedule]
    if receipt["suite_sha256"] != fingerprint(episodes):
        raise ValueError("Schedule or fixture digest mismatch")
    by_id = {(e["name"], e["variant"]): e for e in receipt["episodes"]}
    if len(by_id) != len(receipt["episodes"]) or set(by_id) - set(schedule):
        raise ValueError("Unexpected or duplicate episode")
    results = []
    for key, e in zip(schedule, episodes):
        entry = by_id.get(key, dict(issues=["episode_missing"], replies=[]))
        result = score_episode(e, entry["replies"])
        result["failures"].extend(entry.get("issues", []))
        result["failures"].extend(protocol_issues(e, entry["replies"]))
        result["failures"].extend("invalid_trace_" + r["id"] for r in result["rows"] if r["invalid_trace"])
        results.append(result)
    return dict(name=receipt["name"], track=receipt["track"], protocol=PROTOCOL,
                suite_sha256=receipt["suite_sha256"], summary=summarize(results), episodes=results)
