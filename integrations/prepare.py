"""Provision or check the optional Apple Silicon trial runtime. No network by default."""
from __future__ import annotations

from pathlib import Path
from urllib.request import urlopen
import argparse
import json
import os
import platform
import re
import secrets
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from host import E5, FILES, check_assets, digest, private_env

GGUF = "https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/resolve/3885219b6810b007914f3a7950a8d1b469d598a5/"
E5_URL = "https://huggingface.co/intfloat/multilingual-e5-small/resolve/614241f622f53c4eeff9890bdc4f31cfecc418b3/"
LLAMA = "https://github.com/ggml-org/llama.cpp/releases/download/b13360/llama-b13360-bin-macos-arm64.tar.gz"
LLAMA_ARCHIVE = "489781cbc058763ee5f2b1ff5803c97df63a2d2f513cd7be48cd2366910901ba"
PG = Path("home/.pg0/installation/18.7.0")
BINARIES = {
    "assets/llama-b13360/llama-server": "4f93ed7028b726f0df2db407d81621d939c7afff92625abd48ae1bba8f74bed6",
    str(PG / "bin/postgres"): "1738688a5b24a7c20e49af3a9136f8cb37b771ca3b19edccac559cdcfaba0fb0",
    str(PG / "lib/vector.dylib"): "815d3cc7e3a418fc3fad33915677443aa1167c7ee11c01a7f4504b172ea3afa1",
}


def fetch(url, dest, expected):
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + ".partial")
    print("Fetching", dest.name, flush=True)
    with urlopen(url, timeout=180) as src, part.open("xb") as out:
        shutil.copyfileobj(src, out, 4 * 1024 * 1024)
    if digest(part) != expected:
        raise ValueError(f"Digest mismatch for {dest.name}")
    part.rename(dest)


def assets(runtime):
    for name, expected in FILES.items():
        if name.startswith(E5 + "/"):
            filename = Path(name).name
            url = E5_URL + ("onnx/" if filename == "model.onnx" else "") + filename
        else:
            url = GGUF + name
        fetch(url, runtime / "assets" / name, expected)
    with tempfile.TemporaryDirectory(dir=runtime) as td:
        file = Path(td) / "llama.tar.gz"
        fetch(LLAMA, file, LLAMA_ARCHIVE)
        with tarfile.open(file) as tar:
            tar.extractall(td, filter="data")
        [server] = Path(td).rglob("llama-server")
        shutil.copytree(server.parent, runtime / "assets/llama-b13360",
                        symlinks=True, ignore=shutil.ignore_patterns("llama.tar.gz"))


def lockfile(engine):
    return HERE / "locks" / f"{engine}-macos-arm64.txt"


def venv(engine, runtime, source):
    env = private_env(runtime / "home")
    uv = shutil.which("uv")
    if not uv:
        raise RuntimeError("Install uv first")
    cache = (source or runtime) / (engine + "-cache")
    flags = ["--no-config", "--no-progress", "--cache-dir", str(cache), "--no-python-downloads"]
    if source:
        flags.append("--offline")
    dest = runtime / engine
    for args in (["venv", "--python", sys.executable, str(dest)],
                 ["pip", "sync", "--python", str(dest / "bin/python"), "--link-mode", "copy",
                  "--no-build", str(lockfile(engine))]):
        subprocess.run([uv, *args, *flags], env=env, cwd=runtime, check=True)


def unpack_pg(runtime):
    """The pinned pg0 wheel bundles PostgreSQL. Initialize an empty, disposable cluster."""
    binary = runtime / "hindsight/lib/python3.11/site-packages/pg0/bin/pg0"
    with tempfile.TemporaryDirectory(prefix="mb-pg-", dir="/private/tmp") as td:
        env = private_env(Path(td))
        env.update(PG0_INSTALLATION_DIR=str((runtime / PG).parent),
                   PG0_PASSWORD=secrets.token_urlsafe(32))
        name = "prepare_" + secrets.token_hex(6)
        cmd = [str(binary), "start", "--name", name, "-c", "listen_addresses=127.0.0.1"]
        try:
            subprocess.run(cmd, check=True, env=env, cwd=td, stdout=subprocess.DEVNULL)
        finally:
            subprocess.run([binary, "stop", "--name", name], check=True, env=env, cwd=td,
                           stdout=subprocess.DEVNULL)


def verify(runtime):
    check_assets(runtime)
    for filename, expected in BINARIES.items():
        if digest(runtime / filename) != expected:
            raise ValueError("Unexpected binary " + filename)
    for engine in ("graphiti", "hindsight"):
        cmd = [runtime / engine / "bin/python", "-IB", "-c",
               "import importlib.metadata as m, json; "
               "print(json.dumps([[d.name,d.version] for d in m.distributions()]))"]
        lines = lockfile(engine).read_text("utf-8").splitlines()
        rows = json.loads(subprocess.check_output(cmd, cwd=runtime, env=private_env(runtime / "home")))
        normalize = lambda s: re.sub(r"[-_.]+", "-", s).lower()
        wanted = {normalize(n): v for n, v in (line.split("==") for line in lines)}
        found = {normalize(n): v for n, v in rows}
        if wanted != found:
            raise ValueError(f"{engine} installation mismatch: {set(wanted.items()) ^ set(found.items())}")
        print(engine, len(wanted), "packages verified")
    print("Model and binary digests verified")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--fetch", action="store_true", help="download pinned public artifacts")
    actions.add_argument("--from-runtime", type=Path, help="reuse an offline runtime and both uv caches")
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 11) or platform.machine() != "arm64" or sys.platform != "darwin":
        parser.error("The optional runtime lock is for CPython 3.11 on Apple Silicon")
    runtime = args.runtime.resolve()
    if args.fetch or args.from_runtime:
        source = args.from_runtime.resolve(strict=True) if args.from_runtime else None
        runtime.mkdir(mode=0o700, parents=True, exist_ok=False)
        (runtime / "home").mkdir(mode=0o700)
        for engine in ("graphiti", "hindsight"):
            venv(engine, runtime, source)
        if source:
            (runtime / "assets").symlink_to(source / "assets", target_is_directory=True)
            (runtime / PG).parent.mkdir(parents=True, exist_ok=True)
            (runtime / PG).symlink_to(source / PG, target_is_directory=True)
        else:
            assets(runtime)
            unpack_pg(runtime)
    verify(runtime)


if __name__ == "__main__":
    main()
