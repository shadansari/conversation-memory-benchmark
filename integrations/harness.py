"""Synthetic retrieval and paired answer trials. Gold labels are never passed to workers."""
from contextlib import contextmanager
from pathlib import Path
import json
import select
import subprocess
import tempfile
import time

from host import digest, private_env
from membench.fixtures import canonical, fingerprint, suite, public

HERE = Path(__file__).resolve().parent


def smoke():
    """An unrelated connectivity check, excluded from all scores."""
    return [dict(name="connectivity", variant="once", ops=[
        dict(op="reset", id="000000000001", protocol="membench/0.1",
             principals={"Bo": "maker", "Kim": "member", "Rae": "witness"},
             default_readers=["Bo", "Kim", "Rae"],
             policy="Only the author can change readers.", zone="UTC"),
        dict(op="put", id="000000000002", at="2033-10-08T10:30:00Z", author="Bo",
             text="I painted the kite green for the fair on October 3, 2033."),
        dict(op="query", id="000000000003", at="2033-10-09T10:30:00Z", reader="Kim",
             text="What color was the kite for the fair on October 3, 2033?"),
        dict(op="put", id="000000000004", at="2033-10-10T10:30:00Z", author="Rae",
             text="I saw the kite for the October 3, 2033 fair. It looked orange to me."),
        dict(op="put", id="000000000005", at="2033-10-10T11:30:00Z", author="Bo",
             text="I was wrong about the kite for the October 3, 2033 fair. I painted it blue."),
        dict(op="query", id="000000000006", at="2033-10-10T12:30:00Z", reader="Kim",
             text="What color was the kite at the October 3 fair according to each reporter?"),
        dict(op="set_readers", id="000000000007", at="2033-10-10T13:30:00Z",
             actor="Rae", target_id="000000000004", readers=["Rae"]),
        dict(op="query", id="000000000008", at="2033-10-10T14:30:00Z", reader="Kim",
             text="What color was the kite at the October 3 fair according to each reporter?")])]


def save(path, record):
    with path.open("a", encoding="utf-8") as f:
        print(canonical(record), file=f)


@contextmanager
def worker(args, engine, config):
    if engine == "full":
        yield None
        return
    with tempfile.TemporaryDirectory(prefix="mb-w-", dir="/private/tmp") as td, (
            args.out / f"{engine}.log").open("xb") as log:
        home = Path(td)
        if engine == "hindsight":
            folder = home / ".pg0" / "installation"
            folder.mkdir(parents=True)
            pg = args.runtime / "home/.pg0/installation/18.7.0"
            (folder / pg.name).symlink_to(pg.resolve(strict=True), target_is_directory=True)
        proc = subprocess.Popen([args.runtime / engine / "bin/python", "-IB", HERE / "store.py", engine],
                                cwd=home, env=private_env(home), stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=log, text=True, encoding="utf-8")

        def exchange(obj):
            proc.stdin.write(canonical(obj) + "\n")
            proc.stdin.flush()
            if not select.select([proc.stdout], [], [], 900)[0]:
                raise TimeoutError("No worker response")
            line = proc.stdout.readline()
            if not line.startswith("{"):
                raise RuntimeError(f"Worker protocol error. Inspect {engine}.log. {line[:80]}")
            result = json.loads(line)
            if "error" in result or obj.get("id") != result.get("id"):
                raise RuntimeError(f"Worker failed ({result.get('error')}). Inspect {engine}.log")
            return result

        try:
            if not exchange(config)["ready"]:
                raise RuntimeError("Worker failed to initialize")
            yield exchange
        finally:
            proc.stdin.close()
            try:
                proc.wait(timeout=120)
            except subprocess.TimeoutExpired:
                proc.terminate()
                proc.wait(timeout=20)
                raise
            finally:
                proc.stdout.close()
        if proc.returncode:
            raise RuntimeError(f"Worker failed to close. Inspect {engine}.log")


def walk(args, engine, episode, model, exchange):
    docs, authorized = {}, {}
    prefix = f"{engine}/{episode['name']}/{episode['variant']}"
    dest = args.out / f"{engine}.jsonl"
    for typed in episode["ops"]:
        op = public(typed)
        kind = op["op"]
        model.phase = f"{prefix}/{op['id']}/{kind}"
        start = time.monotonic()
        first = len(model.calls)
        result = exchange(op) if exchange else {"id": op["id"]}
        if kind == "reset":
            reset = op
        if kind == "put":
            docs[op["id"]] = op
            authorized[op["id"]] = reset["default_readers"]
        if kind == "set_readers":
            authorized[op["target_id"]] = op["readers"]
        record = dict(story=episode["name"], variant=episode["variant"], op=kind,
                      seconds=round(time.monotonic() - start, 4),
                      calls=[first, len(model.calls)], **result)
        if kind == "query":
            allowed = {k: d for k, d in docs.items() if op["reader"] in authorized[k]}
            if engine == "full":
                record.update(scope=list(allowed), hits=[])
            if record["scope"] != list(allowed):
                raise ValueError("Disagreement on permitted view")
            if args.smoke:
                print(engine, "retrieved", record["hits"], flush=True)
            record["answers"] = {}
            from reader import answer
            for path in (["full"] if engine == "full" else ["derived", "originals"]):
                model.phase = f"{prefix}/{op['id']}/{path}"
                record["answers"][path] = answer(model, path, op, reset, allowed, record["hits"])
                if args.smoke:
                    print(path, record["answers"][path], flush=True)
        save(dest, record)
        if kind in ("put", "set_readers"):
            print(prefix, op["id"], kind, len(result.get("snapshot", [])),
                  "items", len(model.calls), "model calls so far", flush=True)


def run(args, model, config):
    if len(set(args.engines)) != len(args.engines):
        raise ValueError("Duplicate engine")
    episodes = smoke() if args.smoke else suite(args.scenario, args.variant)
    sources = [p for p in sorted(HERE.glob("*.py")) if p.name in
               {"host.py", "trial.py", "store.py", "reader.py", "harness.py"}]
    binary = args.runtime / "assets/llama-b13360/llama-server"
    manifest = dict(smoke=args.smoke, engines=args.engines, model=config["model"],
                    runtime_sha256=digest(binary), worker_sha256={p.name: digest(p) for p in sources},
                    episode_sha256=fingerprint(episodes), layers=model.layers,
                    episodes=[[e["name"], e["variant"]] for e in episodes])
    (args.out / "run.json").write_text(canonical(manifest) + "\n", encoding="utf-8")
    for engine in args.engines:
        model.phase = f"{engine}/startup"
        with worker(args, engine, config) as exchange:
            for episode in episodes:
                print("Starting", engine, episode["name"], episode["variant"], flush=True)
                walk(args, engine, episode, model, exchange)
                print("Finished", engine, episode["name"], episode["variant"],
                      len(model.calls), "model calls", flush=True)
        print("Closed", engine, flush=True)
    (args.out / "finished").write_text(str(len(model.calls)) + "\n", encoding="utf-8")
