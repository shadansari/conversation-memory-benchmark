"""Manage a private, disposable llama.cpp subprocess and normalized local requests."""
from __future__ import annotations

from contextlib import contextmanager
from hashlib import sha256
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread, Lock
import json
import os
import secrets
import socket
import subprocess
import sys
import time

MODEL = "Qwen3.5-9B-Q4_K_M"
IP = "127.0.0.1"
E5 = "multilingual-e5-small-614241f"
FILES = {
    MODEL + ".gguf": "03b74727a860a56338e042c4420bb3f04b2fec5734175f4cb9fa853daf52b7e8",
    E5 + "/model.onnx": "ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665",
    E5 + "/tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
    E5 + "/config.json": "69137736cab8b8903a07fe8afaafdda25aac55415a12a55d1bffa9f581abf959",
    E5 + "/tokenizer_config.json": "a1d6bc8734a6f635dc158508bef000f8e2e5a759c7d92f984b2c86e5ff53425b",
    E5 + "/special_tokens_map.json": "d05497f1da52c5e09554c0cd874037a083e1dc1b9cfd48034d1c717f1afc07a7",
}


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check_assets(runtime):
    for file, expected in FILES.items():
        if digest(runtime / "assets" / file) != expected:
            raise ValueError(f"Unexpected file digest for {file}")


def private_env(home):
    return dict(HOME=str(home), PATH="/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin",
                LANG="en_US.UTF-8", TMPDIR=str(home), HF_HUB_OFFLINE="1",
                TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                GRAPHITI_TELEMETRY_ENABLED="false", DO_NOT_TRACK="1",
                TOKENIZERS_PARALLELISM="false", PYTHONDONTWRITEBYTECODE="1",
                OMP_NUM_THREADS="4", OPENBLAS_NUM_THREADS="1", NO_PROXY=IP)


def loopback_only(event, args):
    if event == "socket.getaddrinfo" and args[0] not in (IP, "::1", "localhost", None):
        raise PermissionError("Only local name resolution is permitted")
    if event in ("socket.connect", "socket.bind"):
        addr = args[1]
        if isinstance(addr, tuple) and addr[0] not in (IP, "::1"):
            raise PermissionError("Only loopback sockets are permitted")


def port():
    with socket.socket() as s:
        s.bind((IP, 0))
        return s.getsockname()[1]


class ModelError(Exception):
    pass


class Qwen:
    """A new server per trial. No inference result cache or persistent chat history."""
    def __init__(self, runtime, scratch, out, layers="all"):
        self.assets = runtime / "assets"
        self.home = scratch
        self.out = out
        self.layers = layers
        self.port = port()
        self.key = secrets.token_urlsafe(36)
        self.lock = Lock()
        self.phase = "startup"
        self.calls = []

    def http(self, route, body=None):
        c = HTTPConnection(IP, self.port, timeout=210)
        try:
            headers = {"Authorization": "Bearer " + self.key, "Content-Type": "application/json"}
            c.request("POST" if body else "GET", route, body, headers)
            res = c.getresponse()
            result = res.read()
            if res.status != 200:
                raise ModelError(f"{route} returned {res.status}: {result[:350]!r}")
            return json.loads(result)
        finally:
            c.close()

    def complete(self, payload):
        request = dict(payload, model=MODEL, temperature=0, seed=42, stream=False,
                       chat_template_kwargs={"enable_thinking": False})
        request["max_tokens"] = min(8192, request.pop("max_completion_tokens", None)
                                    or request.get("max_tokens") or 4096)
        body = json.dumps(request, ensure_ascii=False).encode()
        with self.lock:
            start = time.monotonic()
            log = {"phase": self.phase, "id": len(self.calls) + 1,
                   "input_sha256": sha256(body).hexdigest()}
            try:
                result = self.http("/v1/chat/completions", body)
                answer = result["choices"][0]
                log.update(usage=result["usage"], finish=answer["finish_reason"],
                           output_sha256=sha256(json.dumps(answer, sort_keys=True).encode()).hexdigest())
                return result
            except Exception as exc:
                log["error"] = type(exc).__name__
                raise
            finally:
                log["seconds"] = round(time.monotonic() - start, 4)
                self.calls.append(log)
                with (self.out / "calls.jsonl").open("a", encoding="utf-8") as f:
                    print(json.dumps(log, sort_keys=True), file=f)

    @contextmanager
    def running(self):
        cmd = [self.assets / "llama-b13360/llama-server", "-m", self.assets / (MODEL + ".gguf"),
               "--alias", MODEL, "--host", IP, "--port", str(self.port),
               "--offline", "--no-ui", "--no-slots", "--reasoning", "off", "--jinja",
               "--ctx-size", "32768", "--parallel", "1", "--gpu-layers", self.layers,
               "--no-context-shift", "--cache-ram", "0"]
        with (self.out / "llama.log").open("xb") as log:
            env = private_env(self.home)
            env["LLAMA_API_KEY"] = self.key
            proc = subprocess.Popen(cmd, cwd=self.home, env=env, stdin=subprocess.DEVNULL,
                                    stdout=log, stderr=log, start_new_session=True)
            try:
                deadline = time.monotonic() + 140
                while time.monotonic() < deadline and proc.poll() is None:
                    try:
                        if self.http("/health").get("status") == "ok":
                            break
                    except (OSError, ModelError):
                        pass
                    time.sleep(.25)
                else:
                    raise RuntimeError("Local model did not become ready. Inspect llama.log.")
                if [m["id"] for m in self.http("/v1/models")["data"]] != [MODEL]:
                    raise RuntimeError("Unexpected model")
                with self.proxy() as connection:
                    yield connection
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=20)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()

    @contextmanager
    def proxy(self):
        host = self
        token = secrets.token_urlsafe(36)

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                pass

            def do_POST(self):
                if self.path != "/v1/chat/completions":
                    return self.send_error(404)
                if self.headers.get("Authorization") != "Bearer " + token:
                    return self.send_error(401)
                try:
                    n = int(self.headers["Content-Length"])
                    if not 0 < n <= 2_000_000:
                        return self.send_error(413)
                    result = host.complete(json.loads(self.rfile.read(n)))
                    payload = json.dumps(result).encode()
                except Exception as exc:
                    print("Model proxy:", type(exc).__name__, str(exc)[:220], file=sys.stderr)
                    return self.send_error(502)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

        with ThreadingHTTPServer((IP, 0), Handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                yield {"url": f"http://{IP}:{server.server_port}/v1", "model": MODEL,
                       "token": token, "e5": str(self.assets / E5)}
            finally:
                server.shutdown()
                thread.join()
