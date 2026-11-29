"""Serve verdict-dfir's two MCP servers as one stdio server.

verdict-dfir is two stdio servers that its .mcp.json starts side by side:
findevil-mcp (Rust, 43 tools) and findevil-agent-mcp (Python, 14 tools). The
bench starts one server per variant, so this process starts both, as their
launchers in scripts/ do, and relays JSON-RPC between the client and them:

- initialize goes to both; the answer is findevil-mcp's (protocol 2024-11-05,
  which findevil-agent-mcp is asked for too), with both capabilities merged.
- tools/list is both lists, findevil-mcp's first.
- tools/call goes to the server that lists the tool; its response is passed
  back unchanged except for the id. An unknown name goes to findevil-mcp,
  which answers it as it would on its own.
- Notifications go to both; a cancellation goes to the server running that
  request. Messages a server sends on its own are passed to the client.

Usage: python3 -I mux.py <repo root>. Each server's stderr is this
process's stderr.
"""

import json
import subprocess
import sys
import threading
from typing import Any

PROTOCOL = "2024-11-05"

out_lock = threading.Lock()


def send_client(msg: dict[str, Any]) -> None:
    with out_lock:
        sys.stdout.write(json.dumps(msg, separators=(",", ":")) + "\n")
        sys.stdout.flush()


class Child:
    def __init__(self, name: str, argv: list[str], cwd: str) -> None:
        self.name = name
        self.proc = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.lock = threading.Lock()
        self.next_id = 0
        # Our id -> (client id, or None for a request of our own, callback).
        self.pending: dict[int, tuple[Any, Any]] = {}
        # Client id -> our id, for cancellations.
        self.by_client: dict[str, int] = {}
        threading.Thread(target=self._read, daemon=True).start()

    def send(self, msg: dict[str, Any]) -> None:
        with self.lock:
            assert self.proc.stdin is not None
            self.proc.stdin.write(json.dumps(msg, separators=(",", ":")) + "\n")
            self.proc.stdin.flush()

    def request(self, msg: dict[str, Any], on_reply: Any = None) -> None:
        """Send a request; its response goes to on_reply, or to the client."""
        with self.lock:
            self.next_id += 1
            our = self.next_id
            self.pending[our] = (msg.get("id"), on_reply)
            if on_reply is None:
                self.by_client[json.dumps(msg.get("id"))] = our
        self.send({**msg, "id": our})

    def cancel(self, msg: dict[str, Any]) -> bool:
        params = msg.get("params") or {}
        our = self.by_client.get(json.dumps(params.get("requestId")))
        if our is None:
            return False
        self.send({**msg, "params": {**params, "requestId": our}})
        return True

    def _read(self) -> None:
        assert self.proc.stdout is not None
        for line in self.proc.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except ValueError:
                print(f"[mux] {self.name} wrote a non-JSON line: {line[:200]}", file=sys.stderr, flush=True)
                continue
            if "method" in msg:
                if "id" in msg:
                    # A request to the client: its response is routed back by this id.
                    server_requests[f"{self.name}:{json.dumps(msg['id'])}"] = (self, msg["id"])
                    msg = {**msg, "id": f"{self.name}:{json.dumps(msg['id'])}"}
                send_client(msg)
                continue
            with self.lock:
                entry = self.pending.pop(msg.get("id"), None)
                if entry is not None and entry[1] is None:
                    self.by_client.pop(json.dumps(entry[0]), None)
            if entry is None:
                print(f"[mux] {self.name} answered an unknown id: {line[:200]}", file=sys.stderr, flush=True)
                continue
            client_id, on_reply = entry
            if on_reply is not None:
                on_reply(msg)
            else:
                send_client({**msg, "id": client_id})
        print(f"[mux] {self.name} closed its stdout (exit {self.proc.wait()})", file=sys.stderr, flush=True)


# Requests a server sent the client, by the id the client saw
# ("<server>:<its id>"): the server and its own id.
server_requests: dict[str, tuple[Child, Any]] = {}


def gather(children: list[Child], msg: dict[str, Any]) -> list[dict[str, Any]]:
    """Send the request to every child and wait for all responses."""
    replies: list[dict[str, Any]] = [{} for _ in children]
    done = [threading.Event() for _ in children]
    for i, c in enumerate(children):

        def on_reply(r: dict[str, Any], i: int = i) -> None:
            replies[i] = r
            done[i].set()

        c.request(msg, on_reply)
    for d in done:
        d.wait()
    return replies


def main() -> None:
    root = sys.argv[1]
    rust = Child("findevil-mcp", ["bash", "scripts/run-mcp-rust.sh"], root)
    # scripts/run-mcp-python.sh runs `uv run --directory services/agent_mcp
    # python -m findevil_agent_mcp.server`; uv's environment there is synced
    # at build time, so its interpreter is started directly, from the same
    # folder and with the same project-env.sh.
    py = Child(
        "findevil-agent-mcp",
        [
            "bash",
            "-c",
            'source scripts/lib/project-env.sh && cd services/agent_mcp && exec .venv/bin/python -m findevil_agent_mcp.server',
        ],
        root,
    )
    children = [rust, py]
    owner: dict[str, Child] = {}

    def handle(msg: dict[str, Any]) -> None:
        method = msg.get("method")
        if method is None:
            # A response to a request a server sent.
            target = server_requests.pop(str(msg.get("id")), None)
            if target is not None:
                target[0].send({**msg, "id": target[1]})
            return
        if "id" not in msg:
            if method == "notifications/cancelled":
                for c in children:
                    if c.cancel(msg):
                        break
            else:
                for c in children:
                    c.send(msg)
            return
        if method == "initialize":
            params = {**(msg.get("params") or {}), "protocolVersion": PROTOCOL}
            r_rust, r_py = gather(children, {**msg, "params": params})
            if "error" in r_rust or "error" in r_py:
                send_client({**(r_rust if "error" in r_rust else r_py), "id": msg["id"]})
                return
            result = dict(r_rust["result"])
            result["capabilities"] = {**r_py["result"].get("capabilities", {}), **result.get("capabilities", {})}
            send_client({"jsonrpc": "2.0", "id": msg["id"], "result": result})
            return
        if method == "tools/list":
            replies = gather(children, msg)
            tools: list[dict[str, Any]] = []
            for c, r in zip(children, replies, strict=True):
                if "error" in r:
                    send_client({**r, "id": msg["id"]})
                    return
                for t in r["result"].get("tools", []):
                    owner.setdefault(t["name"], c)
                    tools.append(t)
            send_client({"jsonrpc": "2.0", "id": msg["id"], "result": {"tools": tools}})
            return
        if method == "tools/call":
            name = (msg.get("params") or {}).get("name")
            if name not in owner:
                # A call before tools/list: learn who has which tool first.
                for c, r in zip(children, gather(children, {"jsonrpc": "2.0", "id": 0, "method": "tools/list"}), strict=True):
                    for t in (r.get("result") or {}).get("tools", []):
                        owner.setdefault(t["name"], c)
            owner.get(name, rust).request(msg)
            return
        if method == "ping":
            send_client({"jsonrpc": "2.0", "id": msg["id"], "result": {}})
            return
        rust.request(msg)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            send_client({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        # Each request is handled on its own thread so a slow tools/call on
        # one server does not hold up the other.
        threading.Thread(target=handle, args=(msg,), daemon=True).start()
    for c in children:
        assert c.proc.stdin is not None
        c.proc.stdin.close()
    for c in children:
        c.proc.wait()


if __name__ == "__main__":
    main()
