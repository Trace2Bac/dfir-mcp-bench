"""Serve MyIRTeam's four MCP servers as one stdio server.

MyIRTeam is four stdio servers that its mcp-config.example.json starts side
by side, each through portable_mcp.py: myirteam-core (core-mcp/server.py),
local-forensic (mcp-server/autoruns_mcp.py), ir-collect
(ir-collect-mcp/server.py) and artifact-forensic
(artifact-forensic-mcp/server.py). The bench starts one server per variant,
so this process starts all four, in that order and as that file does
(python portable_mcp.py <server>, from the repository root, with the
environment this process has), and relays JSON-RPC between the client and
them:

- initialize goes to all four as the client sent it; the answer is
  myirteam-core's, with every server's capabilities merged and the four
  servers' instructions joined in order, each under its server's name (a
  client that starts them separately sees each server's own).
- tools/list is the four lists, in the order above. No two servers list the
  same tool name.
- tools/call goes to the server that lists the tool; its response is passed
  back unchanged except for the id. An unknown name goes to myirteam-core,
  which answers it as it would on its own.
- Notifications go to all four; a cancellation goes to the server running
  that request. Messages a server sends on its own are passed to the client.

Usage: python3 -I mux.py <repo root> <python>. Each server's stderr is this
process's stderr.
"""

import json
import subprocess
import sys
import threading
from typing import Any

SERVERS = ["myirteam-core", "local-forensic", "ir-collect", "artifact-forensic"]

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
    root, python = sys.argv[1], sys.argv[2]
    children = [Child(name, [python, "portable_mcp.py", name], root) for name in SERVERS]
    core = children[0]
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
            replies = gather(children, msg)
            for r in replies:
                if "error" in r:
                    send_client({**r, "id": msg["id"]})
                    return
            result = dict(replies[0]["result"])
            capabilities: dict[str, Any] = {}
            for r in reversed(replies):
                capabilities.update(r["result"].get("capabilities", {}))
            result["capabilities"] = capabilities
            parts = [
                f"[{c.name}]\n{r['result']['instructions']}"
                for c, r in zip(children, replies, strict=True)
                if r["result"].get("instructions")
            ]
            if parts:
                result["instructions"] = "\n\n".join(parts)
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
            owner.get(name, core).request(msg)
            return
        if method == "ping":
            send_client({"jsonrpc": "2.0", "id": msg["id"], "result": {}})
            return
        core.request(msg)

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
        # one server does not hold up the others.
        threading.Thread(target=handle, args=(msg,), daemon=True).start()
    for c in children:
        assert c.proc.stdin is not None
        c.proc.stdin.close()
    for c in children:
        c.proc.wait()


if __name__ == "__main__":
    main()
