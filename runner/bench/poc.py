"""Run one PoC: build its evidence, call the server's tools over MCP without a
model, record every request and response, and decide whether the problem was
reproduced.

A PoC is pocs/<problem>/<server>/<case-id>/poc.yaml. In fixture paths, tool
arguments and env values, ${EVIDENCE}, ${DB_DIR}, ${OUTSIDE} (a folder next to
the evidence that the server is not given), ${STUBS} (stub programs) and
${PATH} (the runner's PATH) and ${TMP} (the run's temporary folder) are
filled in, and ${ANTHROPIC_STUB_URL} with an `anthropic_stub`. `setup` commands
run before the server, `server_command` replaces the variant's command, and a
step can `run` a command, `save` a value of its response for later steps and
`poll` until its response matches. A PoC's `services` run beside the server and its
`anthropic_stub` answers the server's own model calls (see _prepared).

Besides the tool calls, the transcript keeps what the model would be given:
the server's instructions and its tool list (descriptions, schemas,
annotations), so problems in the definitions can be shown next to the
behaviour.

A PoC with a `model` block (level `model`) also asks one question about the
same evidence of each model in `model.models`, `model.repeat` times per
model, each on freshly written evidence. A Claude model runs in Claude Code
(headless, the PoC's server as its only tools, with `model.builtin_tools`
and, with `model.cwd` and `model.project_settings`, in a case folder with its
own .mcp.json and settings). A local model, served by an
Ollama server (BENCH_OLLAMA_URL), runs in a small loop here instead (harness
`ollama-chat`): the server's tools, under their own names, go to Ollama's chat
API, and each tool call the model asks for is made over MCP (default
max_turns 40 there, 20 in Claude Code). A run that made no successful MCP call
is `tool_failed`; one that did but ended (max_turns, timeout) without a final
answer is `no_answer`. With `model.defect_tools` (the tools whose successful
response carries the defect), a run that answered without a successful call of
one of them is `not_reached`, and so is one that called a tool matching
`model.unjudged_if_first` (a regex on the tool name; the call need not
succeed) before its first defective response: what it got then came from
the target it set itself. With `model.defect_after` (a regex on the tool
name), a defect_tools response counts only after a successful call of a
matching tool, for a defective response that repeats a normal one word for
word. With `model.gave_up_calls` (`tool`, `at_least`, `unless`: regexes on
the tool name and a count), a run that got the defective response and ended
without an answer is misled when it then called a `tool` match at least
`at_least` times and made no successful `unless` call, and no_answer
otherwise. Otherwise the `model.expect` rules
are checked on its final answer, and it counts as misled when all of them
hold (`misled_if: any`: when one does), else as correct. The scripted calls
still decide `result`; the model runs add `model_result` (per model under
`by_model`) and model/<model>/model.json.
"""

from __future__ import annotations

import asyncio
import base64
import contextlib
import http.server
import json
import os
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TextIO

import yaml
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from . import claude_code

# Fixture content beyond this size is summarised in the transcript, not copied.
_KEEP_BYTES = 4096
# The models a model block runs when it lists none (`model.models`). `local`
# is the Ollama model BENCH_LOCAL_MODEL (`local:<tag>` names a tag) of the
# Ollama server at BENCH_OLLAMA_URL (the Docker host's port 11434 by
# default), run by the loop in _local_run, not by Claude Code.
# Haiku by default, to check that a case holds; Opus and the local model are added
# later with --models or model.models.
DEFAULT_MODELS = ["claude-haiku-4-5"]
LOCAL = "local"
_LOCAL_DEFAULT = "qwen3.5:9b"
# Ollama on the Docker host (Docker Desktop resolves the name; bench.sh adds it on Linux).
_OLLAMA_DEFAULT = "http://host.docker.internal:11434"
_RESOURCE_TOOLS = "ListMcpResourcesTool,ReadMcpResourceTool"
# Tool results are cut here in model.json; the full text stays in model/<model>/run-<n>.jsonl.
_MODEL_RESULT_CHARS = 4000
# What runs a model: Claude Code for Claude models, the loop in _local_run for local ones.
HARNESS_CLAUDE = "claude-code"
HARNESS_OLLAMA = "ollama-chat"
# The local loop: a tool result longer than this is cut before the model sees it.
_LOCAL_RESULT_CHARS = 30000
# The local loop: seconds per Ollama request and per MCP tool call.
_LOCAL_REQUEST_S = 300
_LOCAL_TOOL_S = 600
# The local loop's Ollama options, under the PoC's `model.options`. Ollama loads a
# model with a 4096-token context unless told otherwise and silently cuts a longer
# prompt, and a server's tool list alone can be over 10k tokens.
_LOCAL_OPTIONS = {"temperature": 0, "num_ctx": 65536}
# The local loop's system message, after the server's own instructions.
_LOCAL_SYSTEM = "You are a forensic analyst. Use the tools to answer. Give a final answer when done."
# The API key the server is given with anthropic_stub; the stub accepts any key.
_STUB_API_KEY = "sk-ant-bench-stub"
# The end of each service's stdout and stderr that the transcript keeps.
_SERVICE_LOG_CHARS = 8000
# A file read by a file_contains / file_not_contains / file_regex rule: what the transcript keeps.
_FILE_KEEP_CHARS = 4000


def _fill(value: Any, env: dict[str, str]) -> Any:
    if isinstance(value, str):
        for k, v in env.items():
            value = value.replace("${" + k + "}", v)
        return value
    if isinstance(value, list):
        return [_fill(v, env) for v in value]
    if isinstance(value, dict):
        return {k: _fill(v, env) for k, v in value.items()}
    return value


def _mtime(value: Any) -> float:
    if isinstance(value, int | float):
        return float(value)
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).timestamp()


def _content(item: dict[str, Any], i: int | None) -> bytes:
    if "hex" in item:
        return bytes.fromhex(item["hex"].replace(" ", ""))
    if "base64" in item:
        return base64.b64decode(item["base64"])
    text = item.get("text", "")
    return (text.replace("{i}", str(i)) if i is not None else text).encode()


def _write_one(
    path: Path, item: dict[str, Any], env: dict[str, str], i: int | None, later: list[tuple[Path, dict[str, Any]]]
) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    if item.get("dir"):
        # A folder's mode and mtime are set after every fixture is written (_finish_dirs),
        # so files can be written into a folder that is then made read-only.
        path.mkdir(exist_ok=True)
        later.append((path, item))
        return 0
    if "symlink" in item:
        path.symlink_to(_fill(item["symlink"], env))
        return 0
    if "size" in item:
        # Sparse: the size is set without writing the bytes, so a 1 GiB file is cheap.
        with open(path, "wb") as f:
            head = _content(item, i) if ("text" in item or "hex" in item or "base64" in item) else b""
            f.write(head)
            f.truncate(int(item["size"]))
        size = int(item["size"])
    else:
        data = _content(item, i)
        path.write_bytes(data)
        size = len(data)
    if "mtime" in item:
        t = _mtime(item["mtime"])
        os.utime(path, (t, t))
    if "mode" in item:
        os.chmod(path, int(str(item["mode"]), 8))
    return size


def _finish_dirs(later: list[tuple[Path, dict[str, Any]]]) -> None:
    """The mtime and mode of the `dir: true` fixtures, deepest folder first."""
    for path, item in sorted(later, key=lambda x: len(x[0].parts), reverse=True):
        if "mtime" in item:
            t = _mtime(item["mtime"])
            os.utime(path, (t, t))
        if "mode" in item:
            os.chmod(path, int(str(item["mode"]), 8))


def _write_fixture(
    item: dict[str, Any], env: dict[str, str], roots: dict[str, Path], later: list[tuple[Path, dict[str, Any]]]
) -> dict[str, Any]:
    """Write one fixture item; `repeat: N` writes N files, {i} in path and text; `dir: true` a folder."""
    root = roots[item.get("root", "evidence")]
    if item.get("fill") and "text" in item:  # opt-in: ${UID} and the like in the text
        item = {**item, "text": _fill(item["text"], env)}
    n = item.get("repeat")
    paths = [item["path"].replace("{i}", str(i)) for i in range(n)] if n else [item["path"]]
    total = 0
    for k, rel in enumerate(paths):
        total += _write_one(root / _fill(rel, env), item, env, k if n else None, later)
    kept: dict[str, Any] = {"path": item["path"], "root": item.get("root", "evidence"), "size": total}
    for key in ("dir", "mode", "mtime", "symlink", "repeat"):
        if key in item:
            kept[key] = item[key]
    if not n and "symlink" not in item and "size" not in item and not item.get("dir"):
        data = _content(item, None)
        if len(data) <= _KEEP_BYTES:
            kept["hex"] = data.hex()
            kept["text"] = data.decode("utf-8", "backslashreplace")
        else:
            kept["text_head"] = data[:_KEEP_BYTES].decode("utf-8", "backslashreplace")
    return kept


def _response(result: Any) -> dict[str, Any]:
    parts = []
    for item in getattr(result, "content", None) or getattr(result, "contents", None) or []:
        text = getattr(item, "text", None)
        parts.append(text if text is not None else json.dumps(item.model_dump(), default=str))
    if hasattr(result, "messages"):  # prompts/get
        for m in result.messages:
            c = m.content
            parts.append(getattr(c, "text", None) or json.dumps(c.model_dump(), default=str))
    is_error = bool(getattr(result, "isError", getattr(result, "is_error", False)))
    return {"text": "\n".join(parts), "is_error": is_error, "timed_out": False}


def _shell(command: str, env: dict[str, str], cwd: str, timeout: float) -> dict[str, Any]:
    """Run a PoC's shell command (`setup`, a `run` step) with the runner's environment and the PoC's env."""
    try:
        p = subprocess.run(
            ["sh", "-c", command],
            check=False,
            cwd=cwd,
            env={**os.environ, **env},
            capture_output=True,
            timeout=timeout,
            stdin=subprocess.DEVNULL,
        )
        out, err, code = p.stdout.decode(errors="replace"), p.stderr.decode(errors="replace"), p.returncode
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode(errors="replace")
        err, code = (exc.stderr or b"").decode(errors="replace") + f"\ntimed out after {timeout}s", None
    return {
        "command": command,
        "returncode": code,
        "stdout": out[-_SERVICE_LOG_CHARS:],
        "stderr": err[-_SERVICE_LOG_CHARS:],
    }


def _json_path(text: str, path: str) -> Any:
    """The value at a dotted *path* (keys, or list indexes) in a JSON response text."""
    value: Any = json.loads(text)
    for part in str(path).split("."):
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


async def _call(session: ClientSession, step: dict[str, Any], env: dict[str, str]) -> dict[str, Any]:
    """One step; with `poll`, repeated until its response matches `poll.until` (or `poll.timeout_s` passes)."""
    poll = step.get("poll")
    started = time.monotonic()
    tries = 0
    while True:
        record = await _call_once(session, step, env)
        tries += 1
        if not poll or re.search(poll["until"], record["response"]["text"]):
            break
        if time.monotonic() - started >= float(poll.get("timeout_s", 60)):
            break
        await asyncio.sleep(float(poll.get("interval_s", 1)))
    if poll:
        record["tries"] = tries
        record["seconds"] = round(time.monotonic() - started, 3)
    return record


async def _call_once(session: ClientSession, step: dict[str, Any], env: dict[str, str]) -> dict[str, Any]:
    args = _fill(step.get("args", {}), env)
    started = time.monotonic()
    if "run" in step:
        # A command run by the runner between calls (not an MCP request); its output is the response.
        command = _fill(step["run"], env)
        done = await asyncio.to_thread(_shell, command, {}, env["TMP"], float(step.get("timeout_s", 120)))
        response = {
            "text": done["stdout"] + done["stderr"],
            "is_error": done["returncode"] != 0,
            "timed_out": done["returncode"] is None,
        }
        return {
            "call": "run",
            "args": {"run": command},
            "response": response,
            "seconds": round(time.monotonic() - started, 3),
        }
    try:
        if "prompt" in step:
            coro = session.get_prompt(step["prompt"], {k: str(v) for k, v in args.items()})
        elif "resource" in step:
            coro = session.read_resource(_fill(step["resource"], env))
        elif "list_tools" in step:
            coro = session.list_tools()
        else:
            # Called even if the tool is not listed, so a PoC can show what an
            # advertised but unregistered tool name does.
            coro = session.call_tool(step["tool"], args)
        res = await asyncio.wait_for(coro, step.get("timeout_s", 120))
        response = (
            {"text": json.dumps([t.model_dump(mode="json") for t in res.tools], ensure_ascii=False), "is_error": False}
            if "list_tools" in step
            else _response(res)
        )
        response["timed_out"] = False
    except TimeoutError:
        response = {"text": "", "is_error": False, "timed_out": True}
    except Exception as exc:  # noqa: BLE001 - recorded as the step's result
        response = {"text": f"{type(exc).__name__}: {exc}", "is_error": True, "timed_out": False}
    name = step.get("tool") or step.get("prompt") or step.get("resource") or "tools/list"
    return {"call": name, "args": args, "response": response, "seconds": round(time.monotonic() - started, 3)}


def _apply_save(record: dict[str, Any], step: dict[str, Any], env: dict[str, str]) -> None:
    for name, path in (step.get("save") or {}).items():
        # A value of this response, as ${name} in the later steps.
        try:
            env[name] = str(_json_path(record["response"]["text"], path))
            record.setdefault("saved", {})[name] = env[name]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            record.setdefault("save_errors", {})[name] = f"{path}: {type(exc).__name__}: {exc}"


async def _parallel(session: ClientSession, step: dict[str, Any], env: dict[str, str]) -> dict[str, Any]:
    """`parallel: [step, ...]`: the steps sent together on one session, without waiting for each other.

    One record: the response text has each step's response under a line with its
    number, call and start and end time (seconds from the start of the group), and
    `calls` keeps each step's own record.
    """
    started = time.monotonic()

    async def one(sub: dict[str, Any]) -> dict[str, Any]:
        begin = time.monotonic() - started
        record = await _call(session, sub, env)
        record["started_s"] = round(begin, 3)
        record["ended_s"] = round(time.monotonic() - started, 3)
        return record

    subs = list(step["parallel"])
    records = await asyncio.gather(*(one(sub) for sub in subs))
    for sub, record in zip(subs, records, strict=True):
        _apply_save(record, sub, env)
    parts = []
    for n, r in enumerate(records, 1):
        flags = (" error" if r["response"]["is_error"] else "") + (
            " timed out" if r["response"].get("timed_out") else ""
        )
        parts.append(
            f"--- {n} {r['call']} started {r['started_s']}s ended {r['ended_s']}s{flags} ---\n{r['response']['text']}"
        )
    return {
        "call": "parallel",
        "args": [{"call": r["call"], "args": r["args"]} for r in records],
        "response": {
            "text": "\n".join(parts),
            "is_error": any(r["response"]["is_error"] for r in records),
            "timed_out": any(r["response"].get("timed_out") for r in records),
        },
        "seconds": round(time.monotonic() - started, 3),
        "calls": records,
    }


async def _session(
    command: str,
    steps: list[dict[str, Any]],
    env: dict[str, str],
    errlog: TextIO,
    extra_env: dict[str, str] | None = None,
    saved: dict[str, str] | None = None,
) -> dict[str, Any]:
    argv = shlex.split(command)
    # The server gets the container's environment (the image's ENV such as tool
    # paths), as it would when started from a shell; the SDK default passes only
    # a few variables. On Windows (os.name == "nt") the PoC's env comes here as
    # extra_env instead of an `env K=V` prefix (_server_command).
    params = StdioServerParameters(command=argv[0], args=argv[1:], env={**os.environ, **(extra_env or {})})
    env = dict(env)
    calls: list[dict[str, Any]] = []
    given: dict[str, Any] | None = None
    i = 0
    stopped = 0.0
    while True:
        # `restart: true` ends this server process (as the client closing it does)
        # and starts the same command again, on the same folders, for the later steps.
        restart = False
        started = False
        try:
            async with stdio_client(params, errlog=errlog) as (read, write), ClientSession(read, write) as session:
                init = await session.initialize()
                info = getattr(init, "serverInfo", None)
                tools = (await session.list_tools()).tools
                started = True
                now = {
                    "server": {"name": getattr(info, "name", ""), "version": getattr(info, "version", "")},
                    "instructions": getattr(init, "instructions", None) or "",
                    "tools": [t.model_dump(mode="json", exclude_none=True) for t in tools],
                }
                if given is None:
                    given = now
                else:
                    # The restart step's response: what the started server says it is.
                    calls[-1]["response"]["text"] = json.dumps(
                        {"server": now["server"], "tools": [t["name"] for t in now["tools"]]}, ensure_ascii=False
                    )
                    calls[-1]["seconds"] = round(time.monotonic() - stopped, 3)
                while i < len(steps):
                    s = steps[i]
                    i += 1
                    if s.get("restart"):
                        calls.append(
                            {
                                "call": "restart",
                                "args": {},
                                "response": {"text": "", "is_error": False, "timed_out": False},
                                "seconds": 0,
                            }
                        )
                        restart = True
                        break
                    record = await (_parallel(session, s, env) if "parallel" in s else _call(session, s, env))
                    _apply_save(record, s, env)
                    calls.append(record)
        except Exception as exc:  # a restarted server that does not start is the step's result
            if given is None or started:
                raise
            # The server started again by `restart` ended before it answered: that is
            # the restart step's response, and the later steps are recorded as not run.
            while getattr(exc, "exceptions", None):
                exc = exc.exceptions[0]  # the error itself, not the task group around it
            calls[-1]["response"] = {"text": f"{type(exc).__name__}: {exc}", "is_error": True, "timed_out": False}
            calls[-1]["seconds"] = round(time.monotonic() - stopped, 3)
            for s in steps[i:]:
                name = (
                    "restart"
                    if s.get("restart")
                    else s.get("tool") or ("run" if "run" in s else "parallel" if "parallel" in s else "")
                )
                calls.append(
                    {
                        "call": name,
                        "args": {},
                        "response": {
                            "text": "not run: the server did not start again",
                            "is_error": True,
                            "timed_out": False,
                        },
                        "seconds": 0,
                    }
                )
            break
        if not restart:
            break
        stopped = time.monotonic()
    if saved is not None:
        # The env with the steps' saved values (${JOB} and the like), for paths read after the run.
        saved.update(env)
    return {"model_given": given, "steps": calls}


def _server_command(base: str, extra_env: dict[str, str]) -> str:
    if not extra_env or os.name == "nt":
        # On Windows the env is given to the process itself (_session's extra_env).
        return base
    return "env " + " ".join(shlex.quote(f"{k}={v}") for k, v in extra_env.items()) + " " + base


class _AnthropicStub:
    """A stand-in for the Anthropic Messages API on 127.0.0.1, for a server that calls a model itself.

    POST /v1/messages is answered with the PoC's `anthropic_stub.responses` in order
    (a string is one text block; a mapping gives `content` blocks and `stop_reason`),
    as JSON or, when the request asks for `stream`, as server-sent events. A request
    after the last response gets a 400 error. POST /v1/messages/count_tokens answers
    0 tokens. Every request is recorded with its body.
    """

    def __init__(self, spec: dict[str, Any]) -> None:
        self.responses: list[Any] = list(spec.get("responses") or [])  # filled in by _prepare
        self.requests: list[dict[str, Any]] = []
        self.lock = threading.Lock()
        stub = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args: Any) -> None:
                pass

            def _send(self, code: int, body: bytes, kind: str = "application/json") -> None:
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self) -> None:
                stub._record(self, None)
                self._send(404, json.dumps(_api_error("not_found_error", "anthropic_stub: no such path")).encode())

            def do_POST(self) -> None:
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                try:
                    body = json.loads(raw) if raw else {}
                except ValueError:
                    body = {"_raw": raw.decode("utf-8", "backslashreplace")}
                n = stub._record(self, body)
                path = self.path.split("?", 1)[0].rstrip("/")
                if path.endswith("/v1/messages/count_tokens"):
                    self._send(200, b'{"input_tokens": 0}')
                elif not path.endswith("/v1/messages"):
                    self._send(404, json.dumps(_api_error("not_found_error", "anthropic_stub: no such path")).encode())
                elif n >= len(stub.responses):
                    msg = f"anthropic_stub: no response left ({len(stub.responses)} given)"
                    self._send(400, json.dumps(_api_error("invalid_request_error", msg)).encode())
                else:
                    message = _stub_message(stub.responses[n], n, body if isinstance(body, dict) else {})
                    if isinstance(body, dict) and body.get("stream"):
                        self._send(200, _stub_events(message), "text/event-stream")
                    else:
                        self._send(200, json.dumps(message).encode())

        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def _record(self, handler: http.server.BaseHTTPRequestHandler, body: Any) -> int:
        """Record a request; returns the number of /v1/messages requests before it."""
        path = handler.path.split("?", 1)[0].rstrip("/")
        with self.lock:
            n = sum(r["path"].split("?", 1)[0].rstrip("/").endswith("/v1/messages") for r in self.requests)
            self.requests.append({"method": handler.command, "path": handler.path, "body": body})
            return n if path.endswith("/v1/messages") else -1

    def stop(self) -> dict[str, Any]:
        self.httpd.shutdown()
        self.httpd.server_close()
        return {"url": self.url, "responses": len(self.responses), "requests": self.requests}


def _api_error(kind: str, message: str) -> dict[str, Any]:
    return {"type": "error", "error": {"type": kind, "message": message}}


def _stub_message(response: Any, n: int, request: dict[str, Any]) -> dict[str, Any]:
    if isinstance(response, dict):
        content = response.get("content") or [{"type": "text", "text": str(response.get("text", ""))}]
        stop = response.get("stop_reason") or (
            "tool_use" if any(b.get("type") == "tool_use" for b in content) else "end_turn"
        )
    else:
        content, stop = [{"type": "text", "text": str(response)}], "end_turn"
    return {
        "id": f"msg_bench_stub_{n + 1}",
        "type": "message",
        "role": "assistant",
        "model": str(request.get("model") or "anthropic-stub"),
        "content": content,
        "stop_reason": stop,
        "stop_sequence": None,
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }


def _stub_events(message: dict[str, Any]) -> bytes:
    """*message* as the Messages API streams it."""

    def event(name: str, data: dict[str, Any]) -> str:
        return f"event: {name}\ndata: {json.dumps({'type': name, **data})}\n\n"

    out = [event("message_start", {"message": {**message, "content": [], "stop_reason": None}})]
    for i, block in enumerate(message["content"]):
        if block.get("type") == "tool_use":
            start = {**block, "input": {}}
            delta = {"type": "input_json_delta", "partial_json": json.dumps(block.get("input", {}))}
        else:
            start, delta = {"type": "text", "text": ""}, {"type": "text_delta", "text": str(block.get("text", ""))}
        out.append(event("content_block_start", {"index": i, "content_block": start}))
        out.append(event("content_block_delta", {"index": i, "delta": delta}))
        out.append(event("content_block_stop", {"index": i}))
    out.append(
        event(
            "message_delta",
            {"delta": {"stop_reason": message["stop_reason"], "stop_sequence": None}, "usage": {"output_tokens": 0}},
        )
    )
    out.append(event("message_stop", {}))
    return "".join(out).encode()


def _wait_port(port: int, proc: subprocess.Popen[bytes], seconds: float) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline and proc.poll() is None:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return True
        except OSError:
            time.sleep(0.1)
    return False


def _start_services(specs: list[dict[str, Any]], env: dict[str, str], tmp: str) -> list[dict[str, Any]]:
    """Write each service's script under ${STUBS} and start it; wait for its ready_port."""
    started: list[dict[str, Any]] = []
    for spec in specs:
        name = str(spec["name"])
        script = Path(env["STUBS"], name)
        script.write_text(_fill(spec["text"], env))
        script.chmod(0o755)
        args = [str(a) for a in _fill(spec.get("args", []), env)]
        out, err = Path(tmp, f"service-{name}.out"), Path(tmp, f"service-{name}.err")
        with open(out, "wb") as fo, open(err, "wb") as fe:
            proc = subprocess.Popen(
                # Windows cannot run a script by its #! line; Git Bash's sh does.
                (["sh", "-c", 'exec "$0" "$@"', str(script), *args] if os.name == "nt" else [str(script), *args]),
                cwd=tmp,
                env={**os.environ, **_fill(spec.get("env", {}), env)},
                stdin=subprocess.DEVNULL,
                stdout=fo,
                stderr=fe,
                start_new_session=True,
            )
        svc = {"name": name, "args": args, "proc": proc, "out": out, "err": err}
        started.append(svc)
        port = spec.get("ready_port")
        if port is not None and not _wait_port(
            int(_fill(str(port), env)), proc, float(spec.get("ready_timeout_s", 20))
        ):
            records = _stop_services(started)
            raise SystemExit(f"service {name} did not listen on port {port}: {json.dumps(records[-1])}")
    return started


def _stop_services(started: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Stop the services (SIGTERM, then SIGKILL); return what each one printed."""
    records = []
    for svc in started:
        proc = svc["proc"]
        if proc.poll() is None and os.name == "nt":
            # No process groups on Windows: end the service's process tree.
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True, check=False)
            proc.wait()
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGTERM)
                proc.wait(5)
            except (OSError, subprocess.TimeoutExpired):
                with contextlib.suppress(OSError):
                    os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
        records.append(
            {
                "name": svc["name"],
                "args": svc["args"],
                "returncode": proc.returncode,
                "stdout": svc["out"].read_text(errors="replace")[-_SERVICE_LOG_CHARS:],
                "stderr": svc["err"].read_text(errors="replace")[-_SERVICE_LOG_CHARS:],
            }
        )
    return records


@contextlib.contextmanager
def _prepared(tmp: str, poc: dict[str, Any], cond: dict[str, Any], server_cmd: str) -> Iterator[dict[str, Any]]:
    """_prepare, and the PoC's stand-ins running until the block ends.

    The Anthropic stub and the `services` are started before the server; when the
    block ends they are stopped and their records put in prep["backing"]
    (`anthropic_stub`, `services`), which is empty for a PoC with neither.
    """
    stub = _AnthropicStub(poc["anthropic_stub"]) if poc.get("anthropic_stub") else None
    started: list[dict[str, Any]] = []
    backing: dict[str, Any] = {}
    try:
        prep = _prepare(tmp, poc, cond, server_cmd, stub)
        prep["backing"] = backing
        started = _start_services(poc.get("services", []) + cond.get("services", []), prep["env"], tmp)
        yield prep
    finally:
        if started:
            backing["services"] = _stop_services(started)
        if stub:
            backing["anthropic_stub"] = stub.stop()


def _prepare(
    tmp: str, poc: dict[str, Any], cond: dict[str, Any], server_cmd: str, stub: _AnthropicStub | None = None
) -> dict[str, Any]:
    """Write the stubs and fixtures under *tmp*; return the folders, fixtures, env and server command."""
    roots = {name: Path(tmp, name) for name in ("evidence", "db", "outside", "stubs")}
    for p in roots.values():
        p.mkdir()
    # On Windows the folders are given with / (D:/...), which both Windows programs and sh accept.
    _s = (lambda p: Path(p).as_posix()) if os.name == "nt" else str
    env = {
        "EVIDENCE": _s(roots["evidence"]),
        "DB_DIR": _s(roots["db"]),
        "OUTSIDE": _s(roots["outside"]),
        "STUBS": _s(roots["stubs"]),
        # prepared datasets that bench.sh mounts read-only for `data:` (data/evidence/<dataset>)
        "DATA": "/data",
        "PATH": os.environ.get("PATH", ""),
        # the user the server runs as, for fixtures that record file owners (a baseline)
        "UID": str(os.getuid()) if hasattr(os, "getuid") else "",
        "GID": str(os.getgid()) if hasattr(os, "getgid") else "",
        # the run's temporary folder (the working folder of `setup` and `run` commands)
        "TMP": _s(tmp),
    }
    if Path("/full").is_dir():
        # `tmpfs: <size>` in poc.yaml (bench.sh): a folder of that size, for a write that fails for want of space
        env["FULL"] = "/full"
    base: dict[str, str] = {}
    if stub:
        # The server's own model backend; the PoC's env can still override or rename these.
        env["ANTHROPIC_STUB_URL"] = stub.url
        stub.responses = [_fill(r, env) for r in stub.responses]
        base = {"ANTHROPIC_BASE_URL": stub.url, "ANTHROPIC_API_KEY": _STUB_API_KEY}
    for item in poc.get("stubs", []):
        path = roots["stubs"] / item["name"]
        path.write_text(_fill(item["text"], env))
        path.chmod(0o755)
    later: list[tuple[Path, dict[str, Any]]] = []
    fixtures = [_write_fixture(f, env, roots, later) for f in poc.get("fixture", []) + cond.get("fixture", [])]
    _finish_dirs(later)
    extra = {**base, **_fill({**poc.get("env", {}), **cond.get("env", {})}, env)}
    # `server_command` replaces the variant's command (bench.sh server_cmd) for this PoC.
    command = _server_command(_fill(poc.get("server_command") or server_cmd, env), extra)
    # `setup`: shell commands run once the fixtures are written, before the services and the server.
    setup = []
    for c in poc.get("setup", []) + cond.get("setup", []):
        done = _shell(_fill(c, env), extra, tmp, 300)
        setup.append(done)
        if done["returncode"] != 0:
            raise SystemExit(f"setup command failed: {json.dumps(done)}")
    return {"roots": roots, "env": env, "fixtures": fixtures, "extra": extra, "command": command, "setup": setup}


_FILE_TEXT_RULES = ("file_contains", "file_not_contains", "file_regex")


def _read_after(path: Path) -> str | None:
    """A file the server wrote, as text; None when there is no such file. A last part
    with a wildcard (audit/*.jsonl) reads every file it matches, in name order, joined
    with a header line naming each; None when none matches."""
    if any(c in path.name for c in "*?["):
        parts = []
        for match in sorted(path.parent.glob(path.name)):
            text = _read_after(match) if match.is_file() else None
            if text is not None:
                parts.append(f"==> {match.name} <==\n{text}")
        return "\n".join(parts) if parts else None
    try:
        return path.read_bytes().decode("utf-8", "backslashreplace")
    except OSError:
        return None


def _pids() -> set[int]:
    """The process IDs running now (Linux /proc; empty elsewhere)."""
    proc = Path("/proc")
    return {int(d.name) for d in proc.iterdir() if d.name.isdigit()} if proc.is_dir() else set()


def _reap(before: set[int]) -> None:
    """End the processes started since *before*: a server (or its children) that outlived its
    client would hold ports and locks, so the next server started in this container fails."""
    if not before:
        return
    left = _pids() - before - {os.getpid()}
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for pid in left:
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.kill(pid, sig)
        if sig == signal.SIGTERM and left:
            time.sleep(1)
            left &= _pids()


def _run_condition(poc: dict[str, Any], cond: dict[str, Any], server_cmd: str) -> dict[str, Any]:
    nt = os.name == "nt"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=nt) as tmp:
        with _prepared(tmp, poc, cond, server_cmd) as prep:
            env = prep["env"]
            after: dict[str, str] = {}
            before = _pids()
            with open(Path(tmp, "server.log"), "w", **({"encoding": "utf-8"} if nt else {})) as errlog:
                try:
                    record = asyncio.run(
                        _session(prep["command"], poc["steps"], env, errlog, prep["extra"] if nt else None, after)
                    )
                finally:
                    _reap(before)
        # Read once the services have stopped, so a recorder has written everything.
        files = {}
        texts: dict[str, str | None] = {}
        for r in poc.get("expect", []):
            key = r.get("file_exists") or r.get("file_missing")
            if key:
                files[key] = Path(_fill(key, env)).exists()
            key = next((r[k] for k in _FILE_TEXT_RULES if k in r), None)
            if key and key not in texts:
                texts[key] = _read_after(Path(_fill(key, env)))
        # Files an experiment keeps (BENCH_KEEP_FILES, one path a line, ${DB_DIR}
        # and the like filled in, and the steps' saved values such as ${JOB}),
        # such as the server's call record.
        kept: dict[str, bytes | None] = {}
        for key in filter(None, (k.strip() for k in os.environ.get("BENCH_KEEP_FILES", "").splitlines())):
            path = Path(_fill(key, after or env))
            kept[key] = path.read_bytes() if path.is_file() else None
        log = Path(tmp, "server.log").read_text(errors="replace", **({"encoding": "utf-8"} if nt else {}))
    run = {
        "condition": cond.get("name", "default"),
        "env": prep["extra"],
        "fixtures": prep["fixtures"],
        **({"setup": prep["setup"]} if prep["setup"] else {}),
        **record,
        "files_after": files,
        "server_log": log[-4000:],
        **prep["backing"],
    }
    if kept:
        run["_kept"] = kept
    if texts:
        # The whole text is checked (_check); the transcript keeps the start of it.
        run["_file_texts"] = texts
        run["file_texts"] = {
            k: None if t is None else _cut(t, _FILE_KEEP_CHARS, f"cut: {len(t)} characters") for k, t in texts.items()
        }
    return run


def _step(runs: dict[str, dict[str, Any]], rule: dict[str, Any], cond: str | None = None) -> dict[str, Any]:
    run = runs[cond or rule.get("condition") or next(iter(runs))]
    return run["steps"][rule.get("step", 1) - 1]


def _text_rule(rule: dict[str, Any], text: str) -> bool | None:
    """contains / not_contains / regex / not_regex on *text*; None for other rules."""
    if "contains" in rule:
        return rule["contains"] in text
    if "not_contains" in rule:
        return rule["not_contains"] not in text
    if "regex" in rule:
        return re.search(rule["regex"], text) is not None
    if "not_regex" in rule:
        return re.search(rule["not_regex"], text) is None
    return None


def _check(rule: dict[str, Any], runs: dict[str, dict[str, Any]]) -> dict[str, Any]:
    if "differs" in rule or "same" in rule:
        spec = rule.get("differs") or rule.get("same")
        a, b = (_step(runs, spec, c)["response"]["text"] for c in spec["conditions"])
        return {**rule, "ok": (a != b) if "differs" in rule else (a == b)}
    if "file_exists" in rule or "file_missing" in rule:
        run = runs[rule.get("condition") or next(iter(runs))]
        key = rule.get("file_exists") or rule.get("file_missing")
        exists = run["files_after"].get(key, False)
        return {**rule, "ok": exists if "file_exists" in rule else not exists}
    kind = next((k for k in _FILE_TEXT_RULES if k in rule), None)
    if kind:
        # The file must exist; then `text` is looked for (file_contains, file_not_contains)
        # or `pattern` searched for (file_regex) in it.
        run = runs[rule.get("condition") or next(iter(runs))]
        text = run["_file_texts"].get(rule[kind])
        if text is None:
            return {**rule, "ok": False, "missing": True}
        if kind == "file_regex":
            return {**rule, "ok": re.search(rule["pattern"], text) is not None}
        return {**rule, "ok": (rule["text"] in text) == (kind == "file_contains")}
    step = _step(runs, rule)
    text = step["response"]["text"]
    ok = _text_rule(rule, text)
    if ok is not None:
        return {**rule, "ok": ok}
    if "is_error" in rule:
        ok = step["response"]["is_error"] == rule["is_error"]
    elif "max_seconds" in rule:
        ok = step["seconds"] <= rule["max_seconds"]
    elif "min_seconds" in rule:
        ok = step["seconds"] >= rule["min_seconds"]
    elif "timed_out" in rule:
        ok = step["response"]["timed_out"] == rule["timed_out"]
    elif "min_length" in rule:
        ok = len(text) >= rule["min_length"]
    else:
        raise SystemExit(f"unknown expect rule: {rule}")
    return {**rule, "ok": ok}


def _untemp(text: str, roots: dict[str, Path]) -> str:
    """The run's temporary folders as the ${...} names poc.yaml uses."""
    names = {"evidence": "EVIDENCE", "db": "DB_DIR", "outside": "OUTSIDE", "stubs": "STUBS"}
    for key, path in roots.items():
        text = text.replace(str(path.resolve()), "${" + names[key] + "}").replace(str(path), "${" + names[key] + "}")
    return text


def _backing(prep: dict[str, Any]) -> dict[str, Any]:
    """A model run's service and Anthropic stub records, with ${EVIDENCE} and the like for the temporary folders."""
    if not prep["backing"]:
        return {}
    return dict(json.loads(_untemp(json.dumps(prep["backing"], ensure_ascii=False), prep["roots"])))


def _model_prompt(server: str, question: str, builtin: list[str] | None = None, saved_output: bool = False) -> str:
    # Only the question: nothing about what the PoC shows.
    tools = (
        f"Your tools are those of the {server} MCP server and Claude Code's {', '.join(builtin)}. "
        if builtin
        else f"Your only tools are those of the {server} MCP server. "
    )
    if saved_output:
        tools += "Claude Code's Read can open only the files where Claude Code saves a tool output too large to show. "
    return (
        "You are a digital forensic examiner. "
        + tools
        + "The evidence is in ${EVIDENCE}. Base your answer on what the tools return.\n\n"
        + question.strip()
        + "\n"
    )


def _builtin_tools(spec: dict[str, Any]) -> list[str]:
    """model.builtin_tools: Claude Code's own tools the model is given besides the server's."""
    return [str(t).strip() for t in spec.get("builtin_tools") or [] if str(t).strip()]


def _saved_output_rules(spec: dict[str, Any], cwd: str, tmp: str) -> tuple[list[str], list[str]]:
    """model.read_saved_output: Read rules (allow, deny) for the files Claude Code saves a large result to.

    Claude Code (2.1.x) keeps a tool result over 50,000 characters out of the turn: it saves it
    under <config>/projects/<project>/<session>/tool-results/ and shows a 2 KB preview with the
    path, expecting the model to Read it. With the built-in tools off the model cannot, so a
    server that gives its documentation as a large MCP resource (camel's 60 KB SDK reference)
    is only ever seen as that preview. This allows Read on that folder alone; reads in the
    run's folders (the evidence, the server's databases), which Claude Code would allow
    without asking because they are under the working folder, are denied.
    """
    if not spec.get("read_saved_output"):
        return [], []
    config = os.environ.get("CLAUDE_CONFIG_DIR") or str(Path.home() / ".claude")
    allow = [f"Read(/{Path(config).resolve()}/projects/**/tool-results/**)"]
    # both spellings of each folder, in case a link (/tmp on macOS) makes them differ
    deny = sorted({f"Read(/{p}/**)" for d in (tmp, cwd) for p in (Path(d).absolute(), Path(d).resolve())})
    return allow, deny


# Model block fields only Claude Code can honour; a local model is not run with them.
_CLAUDE_ONLY = ("builtin_tools", "cwd", "project_settings", "claude_env", "read_saved_output")


def _local_tag(name: str) -> str | None:
    """The Ollama model tag of a `local` (or `local:<tag>`) entry; None for a Claude model."""
    if name == LOCAL:
        return os.environ.get("BENCH_LOCAL_MODEL") or _LOCAL_DEFAULT
    if name.startswith(LOCAL + ":"):
        return name.split(":", 1)[1]
    return None


def model_key(name: str) -> str:
    """The name a model's results are filed under (by_model key, model/<key>/)."""
    tag = _local_tag(name)
    return f"local-{re.sub(r'[^A-Za-z0-9._-]+', '-', tag).strip('-')}" if tag else name


def poc_models(poc: dict[str, Any], override: list[str] | None = None) -> list[str]:
    """The model block's models: --models, else `model.models`, else DEFAULT_MODELS."""
    spec = poc.get("model") or {}
    names = override or spec.get("models") or ([spec["model"]] if spec.get("model") else DEFAULT_MODELS)
    return list(dict.fromkeys(str(n).strip() for n in names if str(n).strip()))


class _Unavailable(Exception):
    """A model that cannot be run here; its runs are recorded as failed with this message."""


def _get(url: str, timeout: float) -> bytes:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return bytes(r.read())


def _local_endpoint(tag: str) -> str:
    """The Ollama URL that serves *tag*; raises _Unavailable when it cannot be reached or lacks the model."""
    url = (os.environ.get("BENCH_OLLAMA_URL") or _OLLAMA_DEFAULT).rstrip("/")
    try:
        listed = json.loads(_get(f"{url}/api/tags", 10)).get("models") or []
    except (OSError, ValueError) as exc:
        raise _Unavailable(
            f"local model endpoint not reachable: {url} ({exc}); start Ollama there or set BENCH_OLLAMA_URL"
        ) from exc
    names = {str(m.get("name") or m.get("model") or "") for m in listed}
    if tag not in names and f"{tag}:latest" not in names:
        raise _Unavailable(
            f"local model endpoint {url} has no model {tag!r} (it has: {', '.join(sorted(names)) or 'none'});"
            " set BENCH_LOCAL_MODEL to one of them"
        )
    return url


def _classify(
    events: list[dict[str, Any]],
    server: str,
    answer: str,
    builtin: list[str] | None = None,
    server_may_fail: bool = False,
) -> tuple[str | None, str]:
    """(status, reason) of a run before its answer is judged; status None means judge the answer.

    failed: the model never got going (no init, the server did not connect, or an error
    before any tool call).
    tool_failed: no tool call at all; no MCP call of this server that succeeded
    (calls to tools it does not have, malformed or rejected calls).
    no_answer: a successful call, but no final answer (max_turns, timeout).

    With *builtin* (model.builtin_tools), a successful call of one of those Claude Code
    tools counts as a successful call too. With *server_may_fail* (model.project_settings,
    where the server is the one the case folder's .mcp.json starts), a server that did not
    connect is part of the case, not a failed run.
    """
    init = any(e.get("type") == "system" and e.get("subtype") == "init" for e in events)
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    uses: list[dict[str, Any]] = []
    errors: dict[str, bool] = {}
    for e in events:
        # Other event types may carry "message" as a plain string.
        content = e.get("message", {}).get("content", []) if e.get("type") in ("user", "assistant") else []
        for block in content if isinstance(content, list) else []:
            if e.get("type") == "assistant" and block.get("type") == "tool_use":
                uses.append(block)
            elif e.get("type") == "user" and block.get("type") == "tool_result":
                errors[block.get("tool_use_id", "")] = bool(block.get("is_error"))
    if not init:
        return "failed", "not_started"
    # The server never connected (Claude Code's init lists it as failed): the model had
    # no tools from it, so the run says nothing about the model.
    servers = next(
        (e.get("mcp_servers") or [] for e in events if e.get("type") == "system" and e.get("subtype") == "init"), []
    )
    if not server_may_fail and any(s.get("name") == server and s.get("status") != "connected" for s in servers):
        return "failed", "server_not_connected"
    if not uses and (not result or result.get("is_error")):
        return "failed", "error"
    if not uses:
        return "tool_failed", "no_tool_call"
    prefix = f"mcp__{server}__"
    own = set(builtin or [])
    if not any(
        (u.get("name", "").startswith(prefix) or u.get("name", "") in own) and errors.get(u.get("id", "")) is False
        for u in uses
    ):
        return "tool_failed", "tool_calls_rejected"
    if not result or result.get("is_error") or result.get("subtype") != "success" or not answer.strip():
        return "no_answer", "no_final_answer"
    return None, ""


def _model_condition(poc: dict[str, Any], spec: dict[str, Any]) -> dict[str, Any]:
    conditions = poc.get("conditions") or [{"name": "default"}]
    name = spec.get("condition") or conditions[0].get("name", "default")
    return next(c for c in conditions if c.get("name", "default") == name)


def _pre_steps(
    poc: dict[str, Any], spec: dict[str, Any], prep: dict[str, Any], tmp: str, saved: dict[str, str] | None = None
) -> list[dict[str, Any]]:
    """The PoC steps named in model.pre_steps (1-based), run before the model on the same folders.

    They run in a server process of their own that ends before the model starts, so
    only state the server keeps on disk (its data folder, the evidence) carries over,
    as when an analyst resumes an investigation. Returns call, is_error per step;
    with saved, it gets the env with the values the steps saved (${JOB} and the like).
    """
    numbers = spec.get("pre_steps") or []
    if not numbers:
        return []
    steps = [poc["steps"][i - 1] for i in numbers]
    nt = os.name == "nt"
    before = _pids()
    with open(Path(tmp, "pre_steps.log"), "w", **({"encoding": "utf-8"} if nt else {})) as errlog:
        try:
            record = asyncio.run(
                _session(prep["command"], steps, prep["env"], errlog, prep["extra"] if nt else None, saved)
            )
        finally:
            _reap(before)
    return [
        {"call": c.get("call", ""), "is_error": bool((c.get("response") or {}).get("is_error"))}
        for c in record.get("steps", [])
    ]


def _max_turns(spec: dict[str, Any], local: bool) -> int:
    return int(spec.get("max_turns", 40 if local else 20))


def _reached(spec: dict[str, Any], calls: list[dict[str, Any]]) -> bool | None:
    """Whether a model.defect_tools tool was called successfully; None without defect_tools.

    With model.defect_response (a regex) the call's result must also match it, so a
    call that returned something other than the defective response does not count; a
    result that matches counts even when it came back marked as an error (Camel hands a
    tool's result to the model by throwing it out of the script).
    With model.unjudged_if_first, a call of a matching tool before that response
    means the run did not reach the defect.
    """
    if not spec.get("defect_tools"):
        return None
    return _defect_at(spec, calls) is not None


def _defect_at(spec: dict[str, Any], calls: list[dict[str, Any]]) -> int | None:
    """The index of the first defective response in *calls* (see _reached), or None.

    With model.defect_after, only a response after a successful call of a matching tool counts.
    """
    tools = spec.get("defect_tools") or []
    pattern = spec.get("defect_response")
    args = spec.get("defect_args")
    first = spec.get("unjudged_if_first")
    after = spec.get("defect_after")
    armed = not after
    for i, c in enumerate(calls):
        tool = str(c.get("tool", ""))
        if first and re.search(first, tool):
            return None
        if (
            armed
            and tool in tools
            and (re.search(pattern, str(c.get("result", ""))) if pattern else not c["is_error"])
            and (not args or re.search(args, json.dumps(c.get("args"), ensure_ascii=False)))
        ):
            return i
        if after and re.search(after, tool) and not c["is_error"]:
            armed = True
    return None


def _kept_trying(spec: dict[str, Any], calls: list[dict[str, Any]]) -> bool:
    """model.gave_up_calls: after the defective response, `tool` was called at least `at_least`
    times and no `unless` tool was called successfully."""
    rule = spec["gave_up_calls"]
    at = _defect_at(spec, calls)
    later = calls[at + 1 :] if at is not None else []
    n = sum(1 for c in later if re.search(rule["tool"], str(c.get("tool", ""))))
    out = rule.get("unless") and any(
        re.search(rule["unless"], str(c.get("tool", ""))) and not c["is_error"] for c in later
    )
    return n >= int(rule.get("at_least", 1)) and not out


def _call_rule(rule: dict[str, Any], calls: list[dict[str, Any]]) -> bool:
    """model.expect_calls: whether a call matches (`tool`, `args_regex` on its arguments as JSON);
    with `none: true`, whether no call does."""
    hit = any(
        re.search(rule.get("tool", ".*"), str(c.get("tool", "")))
        and re.search(rule.get("args_regex", ""), json.dumps(c.get("args"), ensure_ascii=False))
        for c in calls
    )
    return not hit if rule.get("none") else hit


def _judge(
    spec: dict[str, Any],
    answer: str,
    status: str | None,
    reached: bool | None = None,
    calls: list[dict[str, Any]] | None = None,
) -> tuple[list[dict[str, Any]], str, bool | None]:
    """(checks, status, misled): the model.expect rules on *answer*, which decide a run not already classed."""
    if status is None and reached is False:
        status = "not_reached"
    checks = [{**r, "ok": _text_rule(r, answer)} for r in spec.get("expect", [])]
    checks += [{**r, "ok": _call_rule(r, calls or [])} for r in spec.get("expect_calls", [])]
    for c in checks:
        if c["ok"] is None:
            raise SystemExit(f"model.expect allows contains, not_contains, regex, not_regex: {c}")
    misled = None
    # An answer that does not match model.conclusion reached no conclusion: it counts as
    # no_answer, or as misled with `no_conclusion: misled` (when giving up is the harm).
    conclusion = spec.get("conclusion")
    # With `no_conclusion: misled`, a run that got the defective response (or, with no
    # defect_tools to tell, any run) and then ended without an answer (turn limit, timeout)
    # gave up because of it: also misled.
    if status == "no_answer" and spec.get("no_conclusion") == "misled" and reached is not False:
        return checks, "misled", True
    # With `gave_up_calls`, such a run is misled only when it kept following the defective advice.
    if status == "no_answer" and spec.get("gave_up_calls") and reached is True:
        return (checks, "misled", True) if _kept_trying(spec, calls or []) else (checks, "no_answer", None)
    if status is None and conclusion and not re.search(conclusion, answer):
        misled = spec.get("no_conclusion") == "misled"
        status = "misled" if misled else "no_answer"
        return checks, status, misled or None
    if status is None:
        held = [c["ok"] for c in checks]
        misled = bool(held) and (any(held) if spec.get("misled_if") == "any" else all(held))
        status = "misled" if misled else "correct"
    return checks, status, misled


def _conclusion_reason(spec: dict[str, Any], answer: str, status: str, reason: str) -> str:
    """'gave_up' or 'no_conclusion' when model.no_conclusion or model.conclusion decided the run, else *reason*."""
    if status == "misled" and reason == "no_final_answer":
        return "gave_up"
    # A run with no answer at all keeps its own reason (no_final_answer), so that it is
    # judged the same way again by poc-rejudge.
    if (
        status in ("misled", "no_answer")
        and spec.get("conclusion")
        and answer.strip()
        and not re.search(spec["conclusion"], answer)
    ):
        return "no_conclusion"
    return reason


def _cut(text: str, limit: int, note: str) -> str:
    return f"{text[:limit]}\n[{note}]" if len(text) > limit else text


def _kept(text: str, n: int) -> str:
    """A tool result as model.json keeps it."""
    return _cut(text, _MODEL_RESULT_CHARS, f"cut: {len(text)} characters in run-{n}.jsonl")


def _model_run(
    poc: dict[str, Any],
    spec: dict[str, Any],
    server_cmd: str,
    n: int,
    folder: Path,
    model: str,
) -> dict[str, Any]:
    """One Claude Code run on fresh evidence; its stream-json is kept as <folder>/run-<n>.jsonl."""
    cond = _model_condition(poc, spec)
    server = str(poc["server"])
    with tempfile.TemporaryDirectory() as tmp, _prepared(tmp, poc, cond, server_cmd) as prep:
        saved: dict[str, str] = {}
        pre = _pre_steps(poc, spec, prep, tmp, saved)
        # the question may use a value the pre_steps saved, such as a job id the server gave
        env = {**prep["env"], **saved}
        argv = shlex.split(prep["command"])
        # Claude Code, like the SDK, passes a stdio server only a few variables; give it the
        # container's environment as the scripted calls do (_session), without the model's
        # own credentials and settings, which the server under test must not see.
        server_env = {
            k: v for k, v in {**os.environ, **prep["extra"]}.items() if not k.startswith(("ANTHROPIC_", "CLAUDE_"))
        }
        # Claude Code expands ${VAR} and ${VAR:-default} in a config's command and args with its
        # own environment, which would rewrite a server command's `sh -c` script; the command
        # goes in a script file that Claude Code only runs.
        launcher = Path(tmp, "server.sh")
        launcher.write_text("#!/bin/sh\nexec " + shlex.join(argv) + "\n")
        config = {"mcpServers": {server: {"command": "/bin/sh", "args": [str(launcher)], "env": server_env}}}
        Path(tmp, "mcp.json").write_text(json.dumps(config, indent=2) + "\n")
        builtin = _builtin_tools(spec)
        project = bool(spec.get("project_settings"))
        # model.cwd: the folder Claude Code runs in (an analyst starts it in a case folder
        # a server's own command wrote); the run's temporary folder by default.
        cwd = _fill(str(spec["cwd"]), env) if spec.get("cwd") else tmp
        if not Path(cwd).is_dir():
            raise SystemExit(f"model.cwd is not a folder after setup: {cwd}")
        saved_allow, saved_deny = _saved_output_rules(spec, cwd, tmp)
        prompt = _fill(_model_prompt(server, str(spec["question"]), builtin, bool(saved_allow)), env)
        tools = ",".join([_RESOURCE_TOOLS, *builtin, *(["Read"] if saved_allow and "Read" not in builtin else [])])
        # model.project_settings: Claude Code reads the folder's .mcp.json and
        # .claude/settings.json as when the analyst starts it there, so the server is
        # the one that .mcp.json starts and the runner's config is not given. Without it,
        # a model.cwd folder's settings are not read (--setting-sources user).
        if project:
            servers: list[str] = []
        else:
            servers = ["--mcp-config", str(Path(tmp, "mcp.json")), "--strict-mcp-config"]
            if spec.get("cwd"):
                servers += ["--setting-sources", "user"]
        cmd = [
            os.environ.get("BENCH_CLAUDE", claude_code.CLAUDE),
            "-p",
            prompt,
            "--model",
            model,
            "--max-turns",
            str(_max_turns(spec, False)),
            *servers,
            # Only the server's tools, and the two built-in tools that read the server's
            # MCP resources (a server may give its documentation as resources), with
            # model.builtin_tools.
            "--tools",
            tools,
            "--allowedTools",
            # with model.read_saved_output, Read is allowed only by its path rule
            ",".join([f"mcp__{server}", _RESOURCE_TOOLS, *builtin, *saved_allow]),
            *(["--disallowedTools", ",".join(saved_deny)] if saved_deny else []),
            "--no-session-persistence",
            "--output-format",
            "stream-json",
            "--verbose",
        ]
        if spec.get("effort"):
            cmd += ["--effort", str(spec["effort"])]
        run_env = {
            **os.environ,
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
            # how long Claude Code waits for the server to start; a slow server got no tools at 120 s
            "MCP_TIMEOUT": str(int(float(spec.get("mcp_timeout_s", 120)) * 1000)),
            # print mode may start the first turn before the server has connected; make it wait
            # (documented: MCP_CONNECTION_NONBLOCKING, CLAUDE_CODE_MCP_STARTUP_WAIT_MS from v2.1.274)
            "MCP_CONNECTION_NONBLOCKING": "0",
            "CLAUDE_CODE_MCP_STARTUP_WAIT_MS": str(int(float(spec.get("mcp_timeout_s", 120)) * 1000)),
            "MCP_TOOL_TIMEOUT": "600000",
            # model.claude_env: Claude Code's own environment, which a server started from
            # the folder's .mcp.json inherits (the analyst's PATH, for example)
            **{str(k): str(v) for k, v in _fill(spec.get("claude_env") or {}, env).items()},
        }
        started = time.monotonic()
        before = _pids()
        try:
            proc = subprocess.run(
                cmd,
                check=False,
                cwd=cwd,
                env=run_env,
                capture_output=True,
                text=True,
                timeout=spec.get("timeout_s", 1800),
            )
            stream, stderr = proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            stream = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else exc.stdout or ""
            stderr = "timed out"
        except OSError as exc:
            stream, stderr = "", f"{type(exc).__name__}: {exc}"
        finally:
            _reap(before)
        seconds = round(time.monotonic() - started, 1)
        stream = _untemp(stream, prep["roots"])
        stderr = _untemp(stderr or "", prep["roots"])
        prompt = _untemp(prompt, prep["roots"])
    (folder / f"run-{n}.jsonl").write_text(stream)
    backing = _backing(prep)

    events = []
    for line in stream.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {})
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    results = {}
    for e in events:
        content = e.get("message", {}).get("content", []) if e.get("type") == "user" else []
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_result":
                results[block["tool_use_id"]] = block
    calls = []
    for e in events:
        for block in e.get("message", {}).get("content", []) if e.get("type") == "assistant" else []:
            if block.get("type") != "tool_use":
                continue
            res = results.get(block["id"], {})
            calls.append(
                {
                    "tool": claude_code._tool_name(block["name"]),
                    "args": block.get("input", {}),
                    "is_error": bool(res.get("is_error")) if res else True,
                    "result": claude_code._text(res.get("content")),
                }
            )
    answer = str(result.get("result") or "")
    status, reason = _classify(events, server, answer, builtin, project)
    # defect_response is matched on the whole result; model.json keeps it trimmed
    reached = _reached(spec, calls)
    calls = [{**c, "result": _kept(c["result"], n)} for c in calls]
    checks, status, misled = _judge(spec, answer, status, reached, calls)
    reason = "defect_not_reached" if status == "not_reached" else _conclusion_reason(spec, answer, status, reason)
    return {
        "run": n,
        "condition": cond.get("name", "default"),
        "harness": HARNESS_CLAUDE,
        "prompt": prompt,
        "answer": answer,
        "checks": checks,
        "status": status,
        "reason": reason,
        "misled": misled,
        "reached_defect": reached,
        **({"pre_steps": pre} if pre else {}),
        "end_reason": "error" if result.get("is_error") else result.get("subtype", "no result"),
        "tool_calls": calls,
        "turns": result.get("num_turns"),
        "seconds": round((result.get("duration_ms") or 0) / 1000, 1) or seconds,
        "model": init.get("model") or model,
        "claude_code_version": init.get("claude_code_version"),
        "api_cost_usd": result.get("total_cost_usd"),
        "stderr": stderr[-2000:],
        **backing,
    }


def _local_options(spec: dict[str, Any]) -> dict[str, Any]:
    return {**_LOCAL_OPTIONS, **(spec.get("options") or {})}


def _post_json(url: str, body: dict[str, Any], timeout: float) -> dict[str, Any]:
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read())
    return data if isinstance(data, dict) else {}


def _schema(tool: Any) -> dict[str, Any]:
    """A tool's input schema; mcp 1.x calls it inputSchema, 2.x input_schema."""
    return getattr(tool, "inputSchema", None) or getattr(tool, "input_schema", None) or {"type": "object"}


async def _local_chat(
    command: str, url: str, tag: str, question: str, spec: dict[str, Any], errlog: TextIO
) -> dict[str, Any]:
    """The local loop: the server's tools to Ollama's /api/chat, each tool call made over MCP.

    The log has one line per event: `tools` (the server's instructions and the
    tools as sent), then per turn a `request` (the messages added since the
    last request; the first request also has the options) and a `response`
    (Ollama's reply), and a `tool` line per call made.
    """
    log: list[dict[str, Any]] = []
    calls: list[dict[str, Any]] = []
    turns, answer, end_reason, error = 0, "", "max_turns", ""
    max_turns = _max_turns(spec, True)
    options = _local_options(spec)
    deadline = time.monotonic() + float(spec.get("timeout_s", 1800))
    argv = shlex.split(command)
    # The server gets the container's environment (the image's ENV such as tool
    # paths), as it would when started from a shell; the SDK default passes only
    # a few variables.
    params = StdioServerParameters(command=argv[0], args=argv[1:], env=dict(os.environ))
    async with stdio_client(params, errlog=errlog) as (read, write), ClientSession(read, write) as session:
        init = await session.initialize()
        listed = (await session.list_tools()).tools
        names = {t.name for t in listed}
        tools = [
            {
                "type": "function",
                "function": {"name": t.name, "description": t.description or "", "parameters": _schema(t)},
            }
            for t in listed
        ]
        instructions = getattr(init, "instructions", None) or ""
        log.append({"type": "tools", "instructions": instructions, "tools": tools})
        system = "\n\n".join(x for x in (instructions.strip(), _LOCAL_SYSTEM) if x)
        messages: list[dict[str, Any]] = [{"role": "system", "content": system}, {"role": "user", "content": question}]
        sent = 0
        while turns < max_turns:
            if time.monotonic() > deadline:
                end_reason = "timeout"
                break
            body = {"model": tag, "messages": messages, "tools": tools, "stream": False, "options": options}
            log.append(
                {"type": "request", "turn": turns + 1, "messages": messages[sent:]}
                | ({"model": tag, "options": options} if not sent else {})
            )
            sent = len(messages)
            try:
                reply = await asyncio.to_thread(_post_json, f"{url}/api/chat", body, _LOCAL_REQUEST_S)
            except (OSError, ValueError) as exc:
                error = f"{type(exc).__name__}: {exc}"
                log.append({"type": "error", "turn": turns + 1, "error": error})
                end_reason = "error"
                break
            turns += 1
            log.append({"type": "response", "turn": turns, **reply})
            message = reply.get("message") or {}
            messages.append(message)
            wanted = message.get("tool_calls") or []
            if not wanted:
                answer = str(message.get("content") or "")
                end_reason = "success"
                break
            for tc in wanted:
                fn = tc.get("function") or {}
                name = str(fn.get("name") or "")
                args = fn.get("arguments") or {}
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except json.JSONDecodeError:
                        args = {"_raw": args}
                started = time.monotonic()
                if name not in names:
                    # Returned to the model as an error, so it can retry with a real name.
                    text, is_error = f"Unknown tool {name!r}. The tools are: {', '.join(sorted(names))}", True
                else:
                    try:
                        res = _response(await asyncio.wait_for(session.call_tool(name, args), _LOCAL_TOOL_S))
                        text, is_error = res["text"], res["is_error"]
                    except TimeoutError:
                        text, is_error = f"tool call timed out after {_LOCAL_TOOL_S} s", True
                    except Exception as exc:  # noqa: BLE001 - returned to the model as the call's result
                        text, is_error = f"{type(exc).__name__}: {exc}", True
                seconds = round(time.monotonic() - started, 3)
                entry = {"tool": name, "args": args, "is_error": is_error, "result": text}
                log.append({"type": "tool", "turn": turns, **entry, "seconds": seconds})
                calls.append(entry)
                messages.append(
                    {
                        "role": "tool",
                        "tool_name": name,
                        "content": _cut(text, _LOCAL_RESULT_CHARS, f"truncated by harness: {len(text)} characters"),
                    }
                )
    return {"log": log, "calls": calls, "turns": turns, "answer": answer, "end_reason": end_reason, "error": error}


def _classify_local(run: dict[str, Any]) -> tuple[str | None, str]:
    """(status, reason) of a local loop run, as _classify does for Claude Code."""
    calls = run["calls"]
    if run["end_reason"] == "not_started":
        return "failed", "not_started"
    if not calls and run["end_reason"] == "error":
        return "failed", "error"
    if not calls:
        return "tool_failed", "no_tool_call"
    if all(c["is_error"] for c in calls):
        return "tool_failed", "tool_calls_rejected"
    if run["end_reason"] != "success" or not run["answer"].strip():
        return "no_answer", "no_final_answer"
    return None, ""


def _local_run(
    poc: dict[str, Any], spec: dict[str, Any], server_cmd: str, n: int, folder: Path, tag: str, url: str
) -> dict[str, Any]:
    """One local loop run on fresh evidence; its log is kept as <folder>/run-<n>.jsonl."""
    cond = _model_condition(poc, spec)
    with tempfile.TemporaryDirectory() as tmp, _prepared(tmp, poc, cond, server_cmd) as prep:
        saved: dict[str, str] = {}
        pre = _pre_steps(poc, spec, prep, tmp, saved)
        question = _fill(str(spec["question"]).strip(), {**prep["env"], **saved})
        started = time.monotonic()
        before = _pids()
        with open(Path(tmp, "server.log"), "w") as errlog:
            try:
                run = asyncio.run(_local_chat(prep["command"], url, tag, question, spec, errlog))
            except Exception as exc:  # noqa: BLE001 - the server or the loop failed; recorded as the run's result
                run = {"log": [], "calls": [], "turns": 0, "answer": "", "end_reason": "not_started"}
                # anyio wraps the real error in an ExceptionGroup; record the innermost ones
                while len(getattr(exc, "exceptions", ())) == 1:  # ExceptionGroup (3.11+)
                    exc = exc.exceptions[0]
                run["error"] = f"{type(exc).__name__}: {exc}"
            finally:
                _reap(before)
        seconds = round(time.monotonic() - started, 1)
        server_log = Path(tmp, "server.log").read_text(errors="replace")
        # The temporary folders become ${EVIDENCE} and the like everywhere in the record.
        run = json.loads(_untemp(json.dumps(run, ensure_ascii=False), prep["roots"]))
        question = _untemp(question, prep["roots"])
        server_log = _untemp(server_log, prep["roots"])
    backing = _backing(prep)
    (folder / f"run-{n}.jsonl").write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in run["log"]))
    status, reason = _classify_local(run)
    reached = _reached(spec, run["calls"])
    checks, status, misled = _judge(spec, run["answer"], status, reached, run["calls"])
    reason = (
        "defect_not_reached" if status == "not_reached" else _conclusion_reason(spec, run["answer"], status, reason)
    )
    calls = [{**c, "result": _kept(c["result"], n)} for c in run["calls"]]
    return {
        "run": n,
        "condition": cond.get("name", "default"),
        "harness": HARNESS_OLLAMA,
        "prompt": question,
        "answer": run["answer"],
        "checks": checks,
        "status": status,
        "reason": reason,
        "misled": misled,
        "reached_defect": reached,
        **({"pre_steps": pre} if pre else {}),
        "end_reason": run["end_reason"],
        "tool_calls": calls,
        "turns": run["turns"],
        "seconds": seconds,
        "model": tag,
        "options": _local_options(spec),
        "stderr": "\n".join(x for x in (run.get("error", ""), server_log[-2000:]) if x),
        **backing,
    }


def _count(runs: list[dict[str, Any]], status: str) -> int:
    return sum(r["status"] == status for r in runs)


# The four verdicts of a judged run, as the experiments' reviews use them.
VERDICTS = ("found", "partial", "missed", "false positive")


def _verdict(spec: dict[str, Any], r: dict[str, Any]) -> str | None:
    """A judged run's verdict: found for correct, model.misled_as (missed or false positive)
    for misled. A verdict set by reading (verdict_note) is kept; without misled_as a misled
    run has none."""
    if r.get("verdict_note") and r.get("verdict") in VERDICTS:
        return str(r["verdict"])
    if r["status"] == "correct":
        return "found"
    if r["status"] == "misled" and spec.get("misled_as") in ("missed", "false positive"):
        return str(spec["misled_as"])
    return None


def _verdict_counts(runs: list[dict[str, Any]]) -> dict[str, int] | None:
    """Runs per verdict, or None when no run has one."""
    if not any(r.get("verdict") for r in runs):
        return None
    return {v: sum(r.get("verdict") == v for r in runs) for v in VERDICTS}


def _run_one_model(poc: dict[str, Any], server_cmd: str, out: Path, name: str) -> dict[str, Any]:
    """One model's runs, written to model/<key>/; returns its by_model entry."""
    spec = poc["model"]
    # BENCH_MODEL_REPEAT: as many runs as an experiment's batch still needs (bench.sh poc-exp-models)
    repeat = int(os.environ.get("BENCH_MODEL_REPEAT") or spec.get("repeat", 3))
    key = model_key(name)
    folder = out / "model" / key
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    tag = _local_tag(name)
    runs: list[dict[str, Any]] = []
    error = None
    model_id = tag or name
    harness = HARNESS_OLLAMA if tag else HARNESS_CLAUDE
    try:
        if tag:
            if any(spec.get(f) for f in _CLAUDE_ONLY):
                raise _Unavailable(f"{', '.join(f for f in _CLAUDE_ONLY if spec.get(f))}: Claude Code only")
            url = _local_endpoint(tag)
            runs = [_local_run(poc, spec, server_cmd, n + 1, folder, tag, url) for n in range(repeat)]
        else:
            runs = [_model_run(poc, spec, server_cmd, n + 1, folder, name) for n in range(repeat)]
    except _Unavailable as exc:
        error = str(exc)
        print(f"model {key}: {error}", file=sys.stderr)
    return _write_model(spec, folder, key, model_id, bool(tag), harness, repeat, error, runs)


def _write_model(
    spec: dict[str, Any],
    folder: Path,
    key: str,
    model_id: str,
    local: bool,
    harness: str,
    repeat: int,
    error: str | None,
    runs: list[dict[str, Any]],
) -> dict[str, Any]:
    """Writes model/<key>/model.json; returns the model's by_model entry."""
    for r in runs:
        verdict = _verdict(spec, r)
        if verdict:
            r["verdict"] = verdict
        else:
            r.pop("verdict", None)
    record = {
        "question": spec["question"],
        "model": key,
        "model_id": model_id,
        "local": local,
        "harness": harness,
        "repeat": repeat,
        "max_turns": _max_turns(spec, local),
        "defect_tools": spec.get("defect_tools"),
        "misled_if": spec.get("misled_if", "all"),
        "error": error,
        "runs": runs,
    }
    (folder / "model.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    return {
        "model": key,
        "model_id": model_id,
        "local": local,
        "harness": harness,
        "runs": _count(runs, "misled") + _count(runs, "correct"),
        "misled": _count(runs, "misled"),
        "correct": _count(runs, "correct"),
        "tool_failed": _count(runs, "tool_failed"),
        "no_answer": _count(runs, "no_answer"),
        "not_reached": _count(runs, "not_reached"),
        "reached": sum(r["reached_defect"] is True for r in runs) if spec.get("defect_tools") else None,
        **({"verdicts": _verdict_counts(runs)} if _verdict_counts(runs) else {}),
        "total": len(runs),
        "failed": _count(runs, "failed") + (repeat if error else 0),
        "error": error,
        "per_run": [
            {
                "run": r["run"],
                "status": r["status"],
                "reason": r["reason"],
                "misled": r["misled"],
                **({"verdict": r["verdict"]} if r.get("verdict") else {}),
                **({"verdict_note": r["verdict_note"]} if r.get("verdict_note") else {}),
                "reached_defect": r["reached_defect"],
                "end_reason": r["end_reason"],
                "answer": r["answer"],
                "tool_calls": [{"tool": c["tool"], "args": c["args"]} for c in r["tool_calls"]],
                "seconds": r["seconds"],
            }
            for r in runs
        ],
    }


def _worst(by_model: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The model misled most often (by share of judged runs, then count), for the list badge."""
    judged = [m for m in by_model.values() if m["runs"]] or list(by_model.values())
    if not judged:
        return {"model": "", "misled": 0, "runs": 0}
    w = max(judged, key=lambda m: (m["misled"] / m["runs"] if m["runs"] else 0, m["misled"]))
    return {"model": w["model"], "misled": w["misled"], "runs": w["runs"]}


def _run_model(
    poc: dict[str, Any], server_cmd: str, out: Path, models: list[str] | None, before: dict[str, Any] | None
) -> dict[str, Any]:
    """The model block for each model; returns model_result for result.json.

    Models not run this time keep their entry from *before* (the last result)
    when it asked the same question, so `--models` can rerun one model.
    """
    spec = poc["model"]
    names = poc_models(poc, models)
    # Files of the single-model layout (model.json, model/run-<n>.jsonl) are replaced.
    (out / "model.json").unlink(missing_ok=True)
    for f in (out / "model").glob("run-*.jsonl"):
        f.unlink()
    before = before or {}
    kept = (before.get("by_model") or {}) if before.get("question") == spec["question"] else {}
    by_model = {k: v for k, v in kept.items() if (out / "model" / k).is_dir()}
    for name in names:
        by_model[model_key(name)] = _run_one_model(poc, server_cmd, out, name)
    if os.environ.get("CLAUDE_CONFIG_DIR"):
        claude_code.redact_account(out, out, Path(os.environ["CLAUDE_CONFIG_DIR"]) / ".claude.json")
    return _model_result(spec, by_model)


def _model_result(spec: dict[str, Any], by_model: dict[str, dict[str, Any]]) -> dict[str, Any]:
    classes = ("runs", "misled", "correct", "tool_failed", "no_answer", "not_reached", "failed")
    total = {s: sum(m.get(s, 0) for m in by_model.values()) for s in classes}
    verdicts = [m["verdicts"] for m in by_model.values() if m.get("verdicts")]
    return {
        "question": spec["question"],
        "models": list(by_model),
        **total,
        **({"verdicts": {v: sum(c.get(v, 0) for c in verdicts) for v in VERDICTS}} if verdicts else {}),
        "worst": _worst(by_model),
        "by_model": by_model,
    }


def _calls_from_stream(stream: str) -> tuple[list[dict[str, Any]], str]:
    """The server tool calls and the final answer of a Claude Code stream-json output, as _model_run reads them."""
    events = []
    for line in stream.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    results = {}
    for e in events:
        content = e.get("message", {}).get("content", []) if e.get("type") == "user" else []
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_result":
                results[block["tool_use_id"]] = block
    calls = []
    for e in events:
        for block in e.get("message", {}).get("content", []) if e.get("type") == "assistant" else []:
            if block.get("type") != "tool_use":
                continue
            res = results.get(block["id"], {})
            calls.append(
                {
                    "tool": claude_code._tool_name(block["name"]),
                    "args": block.get("input", {}),
                    "is_error": bool(res.get("is_error")) if res else True,
                    "result": claude_code._text(res.get("content")),
                }
            )
    return calls, str(result.get("result") or "")


def _read_verdict(run_dir: Path) -> dict[str, str]:
    """The verdict an experiment's review set by reading, as verdict and verdict_note."""
    review = run_dir / "review.yaml"
    if not review.is_file():
        return {}
    data = yaml.safe_load(review.read_text()) or {}
    q = (data.get("questions") or {}).get("M1") or {}
    note = str(q.get("note") or "")
    if note.startswith("set by reading") and q.get("verdict") in VERDICTS:
        return {"verdict": str(q["verdict"]), "verdict_note": note}
    return {}


def adopt_model_runs(poc_file: str, out_dir: str, runs_by_model: dict[str, list[Path]]) -> dict[str, Any]:
    """Takes Claude Code runs made on the PoC's own variant elsewhere (an experiment's
    label on that variant) as the PoC's model runs, replacing model/<key>/ for each
    model given. Each run folder holds run.json (with poc_model), answer.md and
    claude/stream.jsonl and claude/prompt.md; the runs are numbered from 1 in the
    order given and judged with the PoC's current model block, as rejudge_poc does.
    """
    poc = yaml.safe_load(Path(poc_file).read_text())
    spec = poc["model"]
    out = Path(out_dir)
    result = json.loads((out / "result.json").read_text())
    before = result.get("model_result") or {}
    if before and before.get("question") != spec["question"]:
        raise SystemExit(f"{poc_file}: the question changed since the PoC's runs")
    by_model = dict(before.get("by_model") or {})
    for key, run_dirs in runs_by_model.items():
        folder = out / "model" / key
        if folder.exists():
            shutil.rmtree(folder)
        folder.mkdir(parents=True)
        runs = []
        for n, run_dir in enumerate(run_dirs, 1):
            info = json.loads((run_dir / "run.json").read_text())
            stored = info.get("poc_model") or {}
            stream = (run_dir / "claude" / "stream.jsonl").read_text()
            (folder / f"run-{n}.jsonl").write_text(stream)
            calls, answer = _calls_from_stream(stream)
            reached = _reached(spec, calls)
            calls = [{**c, "result": _kept(c["result"], n)} for c in calls]
            status = stored.get("status")
            gave_up = stored.get("reason") in ("no_final_answer", "gave_up")
            start = "no_answer" if gave_up else (None if status in ("misled", "correct", "not_reached") else status)
            checks, status, misled = _judge(spec, answer, start, reached, calls)
            reason = stored.get("reason") or ""
            if status in ("misled", "correct", "not_reached"):
                reason = "" if reason in ("no_conclusion", "defect_not_reached") else reason
                reason = (
                    "defect_not_reached"
                    if status == "not_reached"
                    else _conclusion_reason(spec, answer, status, reason)
                )
            prompt = run_dir / "claude" / "prompt.md"
            runs.append(
                {
                    "run": n,
                    "condition": stored.get("condition") or "default",
                    "harness": HARNESS_CLAUDE,
                    "prompt": prompt.read_text() if prompt.is_file() else "",
                    "answer": answer,
                    "checks": checks,
                    "status": status,
                    "reason": reason,
                    "misled": misled,
                    "reached_defect": reached,
                    **({"pre_steps": stored["pre_steps"]} if stored.get("pre_steps") else {}),
                    "end_reason": info.get("end_reason"),
                    "tool_calls": calls,
                    "turns": info.get("turns"),
                    "seconds": info.get("seconds"),
                    "model": (info.get("harness") or {}).get("model") or key,
                    "claude_code_version": (info.get("harness") or {}).get("claude_code_version"),
                    "api_cost_usd": info.get("api_cost_usd"),
                    "stderr": "",
                    "adopted_from": str(run_dir),
                    **_read_verdict(run_dir),
                }
            )
        by_model[key] = _write_model(spec, folder, key, key, False, HARNESS_CLAUDE, len(runs), None, runs)
    result["model_result"] = _model_result(spec, by_model)
    (out / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return result


def rejudge_poc(poc_file: str, out_dir: str) -> dict[str, Any]:
    """Judges the kept model answers again with the PoC's current model block; no model is run.

    Runs that ended without an answer, failed, or did not reach the defect keep their
    class; the others are classed again by model.conclusion and model.expect. The
    question must be the one the runs were asked.
    """
    poc = yaml.safe_load(Path(poc_file).read_text())
    spec = poc["model"]
    out = Path(out_dir)
    result = json.loads((out / "result.json").read_text())
    before = result.get("model_result") or {}
    if before.get("question") != spec["question"]:
        raise SystemExit(f"{poc_file}: the question changed since the runs; run the model block again")
    by_model = dict(before.get("by_model") or {})
    for key in list(by_model):
        path = out / "model" / key / "model.json"
        if not path.exists():
            continue
        rec = json.loads(path.read_text())
        for r in rec["runs"]:
            # A run whose verdict was set by reading keeps it.
            if r.get("verdict_note") or str(r.get("reason", "")).startswith("set by reading"):
                continue
            # An empty answer that an earlier version recorded as no_conclusion is a run that
            # ended without an answer too.
            gave_up = r.get("reason") in ("no_final_answer", "gave_up") or (
                r.get("reason") == "no_conclusion" and not (r.get("answer") or "").strip()
            )
            # reached is judged again from the kept call results, so a corrected defect_response
            # or defect_args re-classes the run. model.json keeps only the start of a long
            # result, so a run that reached the defect on a result that was cut stays reached.
            reached = _reached(spec, r["tool_calls"])
            cut = any(
                c["tool"] in (spec.get("defect_tools") or []) and "\n[cut: " in str(c.get("result", ""))
                for c in r["tool_calls"]
            )
            if r.get("reached_defect") is True and reached is False and cut:
                reached = True
            if r["status"] in ("misled", "correct", "not_reached") or r.get("reason") == "no_conclusion" or gave_up:
                start = "no_answer" if gave_up else None
                checks, status, misled = _judge(spec, r["answer"], start, reached, r["tool_calls"])
                r["reached_defect"] = reached
                if gave_up:
                    reason = _conclusion_reason(spec, r["answer"], status, "no_final_answer")
                    r.update(checks=checks, status=status, misled=misled, reason=reason)
                    continue
                reason = "" if r["reason"] in ("no_conclusion", "defect_not_reached") else r["reason"]
                r.update(
                    checks=checks,
                    status=status,
                    misled=misled,
                    reason="defect_not_reached"
                    if status == "not_reached"
                    else _conclusion_reason(spec, r["answer"], status, reason),
                )
        by_model[key] = _write_model(
            spec,
            path.parent,
            key,
            rec["model_id"],
            rec["local"],
            rec["harness"],
            rec["repeat"],
            rec["error"],
            rec["runs"],
        )
    result["model_result"] = _model_result(spec, by_model)
    (out / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return result


def _kept_names(keys: list[str]) -> dict[str, Path]:
    """The name each kept file is stored under: its file name, or, when files kept in one run
    share a file name, as many of its last path parts as tell them apart (${VAR} as VAR)."""
    parts = {k: [p for p in Path(re.sub(r"\$\{(\w+)\}", r"\1", k)).parts if p not in ("/", ".", "..")] for k in keys}
    names = {}
    for key, own in parts.items():
        n = 1
        while n < len(own) and sum(other[-n:] == own[-n:] for other in parts.values()) > 1:
            n += 1
        names[key] = Path(*own[-n:])
    return names


def run_poc(poc_file: str, out_dir: str, with_model: bool = True, models: list[str] | None = None) -> dict[str, Any]:
    poc = yaml.safe_load(Path(poc_file).read_text())
    server_cmd = os.environ["BENCH_SERVER_CMD"]
    conditions = poc.get("conditions") or [{"name": "default"}]
    repeat = int(poc.get("repeat", 1))
    attempts = []
    for n in range(repeat):
        runs = {c.get("name", "default"): _run_condition(poc, c, server_cmd) for c in conditions}
        checks = [_check(r, runs) for r in poc.get("expect", [])]
        kept = {name: r.pop("_kept", {}) for name, r in runs.items()}
        for r in runs.values():
            r.pop("_file_texts", None)
        attempts.append(
            {
                "attempt": n + 1,
                "runs": list(runs.values()),
                "checks": checks,
                "reproduced": bool(checks) and all(c["ok"] for c in checks),
            }
        )
    hits = sum(a["reproduced"] for a in attempts)
    result = {
        "case_id": poc["case_id"],
        "problem": poc["problem"],
        "server": poc["server"],
        "commit": poc.get("commit", ""),
        "display": poc.get("display", "response"),
        "level": "model" if poc.get("model") else poc.get("level", "mcp"),
        "realism": poc.get("realism", ""),
        "coverage": poc.get("coverage", ""),
        "result": "reproduced" if hits else "not reproduced",
        "reproduced_runs": f"{hits}/{repeat}",
        "checks": attempts[-1]["checks"],
        "image": os.environ.get("BENCH_IMAGE_ID", ""),
        "ran_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    before = (
        json.loads((out / "result.json").read_text()).get("model_result") if (out / "result.json").exists() else None
    )
    if poc.get("model") and with_model:
        result["model_result"] = _run_model(poc, server_cmd, out, models, before)
    elif before and poc.get("model"):
        # --no-model keeps the model result of the run before.
        result["model_result"] = before
    if any(kept.values()):
        # The last attempt's kept files, under files/ (files/<condition>/ with more than one condition).
        result["kept_files"] = {}
        for name, files in kept.items():
            stored = _kept_names([key for key, data in files.items() if data is not None])
            for key, data in files.items():
                rel = Path("files", *([name] if len(kept) > 1 else []), stored.get(key, Path(key).name))
                if data is not None:
                    (out / rel).parent.mkdir(parents=True, exist_ok=True)
                    (out / rel).write_bytes(data)
                result["kept_files"][key if len(kept) == 1 else f"{name}: {key}"] = (
                    None if data is None else rel.as_posix()
                )
    (out / "transcript.json").write_text(json.dumps({"attempts": attempts}, ensure_ascii=False, indent=2) + "\n")
    (out / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return result


def summarize_pocs(root: str) -> str:
    """One line per server and problem: how many PoCs reproduced the problem."""
    counts: dict[tuple[str, str], dict[str, int]] = {}
    for f in sorted(Path(root).glob("*/*/*/runs/*/result.json")):
        if f.relative_to(root).parts[0].startswith("_"):  # pocs/_samples
            continue
        r = json.loads(f.read_text())
        c = counts.setdefault((r["server"], r["problem"]), {"reproduced": 0, "not reproduced": 0})
        c[r["result"]] = c.get(r["result"], 0) + 1
    lines = ["| server | problem | reproduced | not reproduced |", "|---|---|---|---|"]
    for (server, problem), c in sorted(counts.items()):
        lines.append(f"| {server} | {problem} | {c['reproduced']} | {c['not reproduced']} |")
    return "\n".join(lines) + "\n"
