"""Serve sift-mcp's gateway to the bench over MCP stdio.

    launch.py STATE_DIR [BACKEND]

sift-mcp's MCP clients talk to its gateway (sift-gateway), an HTTP service
that starts the local MCP servers as stdio backends and serves them on
Streamable HTTP: all of them at /mcp, each at /mcp/<backend>. The bench
starts a server on stdio, so this script:

1. Gives the gateway STATE_DIR/home as its HOME, where the install keeps
   its state (~/.vhir: gateway.yaml, active_case, logs; ~/cases), and
   writes ~/.vhir/gateway.yaml the way setup-sift.sh writes it on a local
   install: 127.0.0.1:4508, one API key for the examiner (role lead), and
   the seven local stdio backends with their env entries. The threat-intel
   backend gets OPENCTI_URL and OPENCTI_TOKEN as the installer writes the
   wizard's answers; they are taken from this script's environment, else a
   local address (http://localhost:8080) and a placeholder token, where a
   PoC runs its stand-in. ~/.cache/huggingface is linked to the image's
   cache, where the embedding model was put at build time.
2. Starts the gateway as start-gateway.sh does (VHIR_EXAMINER and
   VHIR_CASES_DIR set, `python -I -m sift_gateway --config ...`), its
   output to STATE_DIR/gateway.log, and waits for GET /health.
3. Relays each JSON-RPC message from stdin to the endpoint as a Streamable
   HTTP client does (POST with the bearer key, the session id the gateway
   assigned, redirects followed as the MCP SDK's client follows them), and
   writes each message the gateway answers with to stdout. Requests are
   sent concurrently, so a long tool call holds up no other one.

The endpoint is the aggregate /mcp, the gateway's one endpoint for all
backends, unless BACKEND (or SIFT_MCP_BACKEND) names one backend: then it
is /mcp/<BACKEND>, the per-backend route `vhir setup client` configures
for each running backend.
"""

from __future__ import annotations

import json
import os
import secrets
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

import httpx
import yaml

VENV_PYTHON = "/opt/vhir/venv/bin/python"
HF_CACHE = "/opt/hf-cache"
PORT = 4508
EXAMINER = "examiner"
BASE = f"http://127.0.0.1:{PORT}"
START_WAIT = 300


def write_config(home: Path) -> tuple[Path, str]:
    """~/.vhir/gateway.yaml as setup-sift.sh generates it; returns its path and key."""
    vhir = home / ".vhir"
    vhir.mkdir(parents=True, exist_ok=True)
    path = vhir / "gateway.yaml"
    if path.exists():
        config = yaml.safe_load(path.read_text())
        return path, next(iter(config["api_keys"]))
    token = f"vhir_gw_{secrets.token_hex(12)}"
    config: dict = {
        "gateway": {"host": "127.0.0.1", "port": PORT, "log_level": "INFO"},
        "api_keys": {token: {"examiner": EXAMINER, "role": "lead"}},
        "backends": {},
    }
    backends = [
        ("forensic-mcp", "forensic_mcp"),
        ("sift-mcp", "sift_mcp"),
        ("case-mcp", "case_mcp"),
        ("report-mcp", "report_mcp"),
        ("windows-triage-mcp", "windows_triage"),
        ("forensic-rag-mcp", "rag_mcp"),
        ("threatintel-mcp", "opencti_mcp"),
    ]
    for name, module in backends:
        entry: dict = {
            "type": "stdio",
            "command": VENV_PYTHON,
            "args": ["-m", module],
            "env": {
                "VHIR_CASE_DIR": "${VHIR_CASE_DIR}",
                "VHIR_ACTIVE_CASE": "${VHIR_ACTIVE_CASE}",
                "VHIR_EXAMINER": "${VHIR_EXAMINER}",
            },
            "enabled": True,
        }
        if name == "forensic-mcp":
            entry["args"].append("--deferred-tools")
        if name in ("case-mcp", "report-mcp", "forensic-mcp"):
            entry["env"]["VHIR_CASES_DIR"] = "${VHIR_CASES_DIR}"
        if name == "threatintel-mcp":
            entry["env"]["OPENCTI_URL"] = os.environ.get("OPENCTI_URL") or "http://localhost:8080"
            entry["env"]["OPENCTI_TOKEN"] = os.environ.get("OPENCTI_TOKEN") or "bench-placeholder-token"
        if name == "forensic-rag-mcp":
            entry["env"]["ANONYMIZED_TELEMETRY"] = "False"
        config["backends"][name] = entry
    path.write_text(yaml.dump(config, default_flow_style=False, sort_keys=False))
    path.chmod(0o600)
    return path, token


def start_gateway(state: Path, home: Path, config: Path) -> subprocess.Popen[bytes]:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("VHIR_", "PYTHON"))}
    env.update(HOME=str(home), VHIR_EXAMINER=EXAMINER, VHIR_CASES_DIR=str(home / "cases"))
    log = open(state / "gateway.log", "ab")
    proc = subprocess.Popen(
        [VENV_PYTHON, "-I", "-m", "sift_gateway", "--config", str(config)],
        stdin=subprocess.DEVNULL, stdout=log, stderr=log, env=env, cwd=str(home),
    )
    deadline = time.monotonic() + START_WAIT
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            sys.exit(f"sift-gateway exited ({proc.returncode}); see {state / 'gateway.log'}")
        try:
            if httpx.get(f"{BASE}/health", timeout=2).status_code == 200:
                return proc
        except httpx.HTTPError:
            pass
        time.sleep(0.5)
    proc.kill()
    sys.exit(f"sift-gateway did not answer /health in {START_WAIT}s; see {state / 'gateway.log'}")


class Relay:
    def __init__(self, url: str, token: str) -> None:
        self.url = url
        self.client = httpx.Client(
            follow_redirects=True,
            timeout=httpx.Timeout(30.0, read=None),
            headers={"Authorization": f"Bearer {token}"},
        )
        self.session: str | None = None
        self.protocol: str | None = None
        self.ready = threading.Event()
        self.initializing = False  # set once an initialize request has been seen
        self.out = threading.Lock()

    def write(self, message: object) -> None:
        line = message if isinstance(message, str) else json.dumps(message)
        with self.out:
            sys.stdout.write(line.strip() + "\n")
            sys.stdout.flush()

    def headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if self.session:
            h["Mcp-Session-Id"] = self.session
        if self.protocol:
            h["MCP-Protocol-Version"] = self.protocol
        return h

    def send(self, line: str) -> None:
        try:
            message = json.loads(line)
        except ValueError:
            return
        is_init = isinstance(message, dict) and message.get("method") == "initialize"
        rid = message.get("id") if isinstance(message, dict) and "method" in message else None
        if not is_init and not self.initializing:
            # A request before initialize (Claude Code 2.1.316 first sends a `server/discover`
            # version probe) gets "method not found", as a server without that method answers;
            # the client then initializes. Waiting for initialize here would stall it for good.
            if rid is not None:
                self.write({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}})
            return
        if not is_init:
            self.ready.wait()
        try:
            with self.client.stream("POST", self.url, content=line.encode(), headers=self.headers()) as r:
                if is_init:
                    self.session = r.headers.get("mcp-session-id")
                if r.status_code == 202:
                    return
                if r.status_code >= 400:
                    body = r.read().decode(errors="replace")
                    if rid is not None:
                        self.write({"jsonrpc": "2.0", "id": rid,
                                    "error": {"code": -32603, "message": f"HTTP {r.status_code}: {body}"}})
                    return
                if r.headers.get("content-type", "").startswith("text/event-stream"):
                    data: list[str] = []
                    for raw in r.iter_lines():
                        if raw.startswith("data:"):
                            data.append(raw[5:].lstrip())
                        elif raw == "" and data:
                            self.emit("\n".join(data), is_init)
                            data = []
                    if data:
                        self.emit("\n".join(data), is_init)
                else:
                    body = r.read().decode()
                    if body.strip():
                        self.emit(body, is_init)
        except httpx.HTTPError as exc:
            if rid is not None:
                self.write({"jsonrpc": "2.0", "id": rid,
                            "error": {"code": -32603, "message": f"gateway unreachable: {exc}"}})
        finally:
            if is_init:
                self.ready.set()

    def emit(self, text: str, is_init: bool) -> None:
        if is_init:
            try:
                self.protocol = json.loads(text)["result"]["protocolVersion"]
            except (ValueError, KeyError, TypeError):
                pass
        self.write(text)

    def close(self) -> None:
        if self.session:
            try:
                self.client.delete(self.url, headers=self.headers(), timeout=5)
            except httpx.HTTPError:
                pass
        self.client.close()


def _method(line: str) -> str:
    try:
        message = json.loads(line)
    except ValueError:
        return ""
    return str(message.get("method", "")) if isinstance(message, dict) else ""


def main() -> None:
    state = Path(sys.argv[1]).resolve()
    backend = (sys.argv[2] if len(sys.argv) > 2 else "") or os.environ.get("SIFT_MCP_BACKEND", "")
    home = state / "home"
    (home / "cases").mkdir(parents=True, exist_ok=True)
    cache = home / ".cache"
    cache.mkdir(exist_ok=True)
    if not (cache / "huggingface").exists():
        (cache / "huggingface").symlink_to(HF_CACHE)
    config, token = write_config(home)
    gateway = start_gateway(state, home, config)
    relay = Relay(f"{BASE}/mcp/{backend}" if backend else f"{BASE}/mcp", token)
    threads: list[threading.Thread] = []
    try:
        for line in sys.stdin:
            if not line.strip():
                continue
            first_init = not relay.initializing and '"initialize"' in line and _method(line) == "initialize"
            if first_init:
                relay.initializing = True
            t = threading.Thread(target=relay.send, args=(line,), daemon=True)
            t.start()
            threads.append(t)
            if first_init:
                t.join()  # initialize first, so later requests carry its session
    except KeyboardInterrupt:
        pass
    finally:
        for t in threads:
            t.join(timeout=5)
        relay.close()
        gateway.send_signal(signal.SIGTERM)
        try:
            gateway.wait(timeout=15)
        except subprocess.TimeoutExpired:
            gateway.kill()


if __name__ == "__main__":
    main()
