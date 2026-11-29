"""Serve mcp-velociraptor to the bench over MCP stdio, with its Velociraptor.

    launch.py STATE_DIR

mcp-velociraptor is a bridge: every tool runs VQL on a Velociraptor server
over its gRPC API, with the API client config that `velociraptor config
api_client` writes (README, step 1). The image has the Velociraptor 0.77.1
binary, and this script gives the bridge a server and one enrolled client
(endpoint) in the same container:

1. Under STATE_DIR/velociraptor it writes, once, a server config
   (`velociraptor config generate`, with the frontend on 127.0.0.1:8000, the
   API on 127.0.0.1:8001, the GUI on 127.0.0.1:8889 and the datastore, logs
   and client state under that folder), the client config derived from it
   (`config client`) and an API client config for the user "api" with the
   roles administrator and api, as the README creates it (`config api_client
   --name api --role administrator,api`). A config already there is reused.
2. Starts the frontend (`frontend`), waits for its ports, then starts the
   client (`client`), and waits until the client has enrolled and its
   interrogation has filled in its hostname. The client's id and hostname are
   written to STATE_DIR/velociraptor/client.json. Their output goes to
   frontend.log and client.log in that folder.
3. Runs mcp_velociraptor_bridge.py, as the README's MCP client config does
   (the virtualenv's python on the script), with VELOCIRAPTOR_API_CONFIG set
   to that API client config unless the environment already sets it. Its
   stdin and stdout are this script's; other variables (ENABLE_DANGEROUS_TOOLS,
   VELOCIRAPTOR_ORG_ID, ...) are passed through as set by the PoC.

When the bridge exits, the frontend and the client are stopped. Nothing is
written to stdout but the bridge's own output.
"""

from __future__ import annotations

import json
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

VELOCIRAPTOR = "/usr/local/bin/velociraptor"
BRIDGE_DIR = Path("/opt/mcp-velociraptor")
BRIDGE_PYTHON = BRIDGE_DIR / ".venv/bin/python"
FRONTEND_PORT, API_PORT, GUI_PORT = 8000, 8001, 8889
START_WAIT = 120
ENROL_WAIT = 180


def log(message: str) -> None:
    print(f"launch.py: {message}", file=sys.stderr, flush=True)


def velociraptor(*args: str, **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run([VELOCIRAPTOR, *args], capture_output=True, text=True, **kwargs)


def write_configs(state: Path) -> None:
    server_config = state / "server.config.yaml"
    if server_config.exists():
        return
    (state / "client-tmp").mkdir(parents=True, exist_ok=True)
    merge = {
        "Datastore": {"location": str(state / "datastore"), "filestore_directory": str(state / "datastore")},
        "Frontend": {"bind_address": "127.0.0.1", "bind_port": FRONTEND_PORT},
        "API": {"bind_address": "127.0.0.1", "bind_port": API_PORT},
        "GUI": {"bind_address": "127.0.0.1", "bind_port": GUI_PORT},
        # 127.0.0.1, not localhost: the client would try ::1 first and back
        # off for minutes when the frontend is not yet up there.
        "Client": {
            "server_urls": [f"https://127.0.0.1:{FRONTEND_PORT}/"],
            "writeback_linux": str(state / "client.writeback.yaml"),
            "tempdir_linux": str(state / "client-tmp"),
            "local_buffer": {"filename_linux": str(state / "client-buffer.bin")},
        },
        "Logging": {"output_directory": str(state / "logs"), "separate_logs_per_component": True},
    }
    generated = velociraptor("config", "generate", "--merge", json.dumps(merge), check=True)
    tmp = server_config.with_suffix(".tmp")
    tmp.write_text(generated.stdout)
    client = velociraptor("--config", str(tmp), "config", "client", check=True)
    (state / "client.config.yaml").write_text(client.stdout)
    velociraptor(
        "--config", str(tmp), "config", "api_client",
        "--name", "api", "--role", "administrator,api", str(state / "api_client.yaml"),
        check=True,
    )
    tmp.rename(server_config)


def wait_port(port: int, proc: subprocess.Popen, what: str) -> None:
    deadline = time.monotonic() + START_WAIT
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"{what} exited with {proc.returncode}")
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
            return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError(f"{what} did not open port {port} in {START_WAIT}s")


def wait_client(state: Path, client: subprocess.Popen) -> dict | None:
    query = "SELECT client_id, os_info.hostname AS hostname FROM clients() WHERE os_info.hostname"
    deadline = time.monotonic() + ENROL_WAIT
    while time.monotonic() < deadline:
        if client.poll() is not None:
            log(f"client exited with {client.returncode}")
            return None
        out = velociraptor("--api_config", str(state / "api_client.yaml"), "query", "--format", "jsonl", query)
        rows = [json.loads(line) for line in out.stdout.splitlines() if line.strip().startswith("{")]
        if rows:
            return rows[0]
        time.sleep(1)
    log(f"no enrolled client after {ENROL_WAIT}s")
    return None


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    state = Path(sys.argv[1]).resolve() / "velociraptor"
    state.mkdir(parents=True, exist_ok=True)
    children: list[subprocess.Popen] = []

    def stop_children() -> None:
        for proc in reversed(children):
            if proc.poll() is None:
                proc.terminate()
        for proc in children:
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()

    try:
        write_configs(state)
        frontend = subprocess.Popen(
            [VELOCIRAPTOR, "--config", str(state / "server.config.yaml"), "frontend"],
            stdin=subprocess.DEVNULL, stdout=(state / "frontend.log").open("a"), stderr=subprocess.STDOUT,
        )
        children.append(frontend)
        wait_port(FRONTEND_PORT, frontend, "frontend")
        wait_port(API_PORT, frontend, "frontend")
        client = subprocess.Popen(
            [VELOCIRAPTOR, "--config", str(state / "client.config.yaml"), "client"],
            stdin=subprocess.DEVNULL, stdout=(state / "client.log").open("a"), stderr=subprocess.STDOUT,
        )
        children.append(client)
        info = wait_client(state, client)
        if info:
            (state / "client.json").write_text(json.dumps(info) + "\n")
            log(f"client {info['client_id']} ({info['hostname']}) enrolled")
    except Exception as exc:
        log(f"Velociraptor did not start: {exc}")
        stop_children()
        return 1

    env = dict(os.environ)
    env.setdefault("VELOCIRAPTOR_API_CONFIG", str(state / "api_client.yaml"))
    bridge = subprocess.Popen([str(BRIDGE_PYTHON), str(BRIDGE_DIR / "mcp_velociraptor_bridge.py")], cwd=BRIDGE_DIR, env=env)

    def forward(signum, _frame) -> None:
        if bridge.poll() is None:
            bridge.send_signal(signum)

    signal.signal(signal.SIGTERM, forward)
    signal.signal(signal.SIGINT, forward)
    try:
        return bridge.wait()
    finally:
        stop_children()


if __name__ == "__main__":
    sys.exit(main())
