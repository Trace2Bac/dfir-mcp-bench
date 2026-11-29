"""A stand-in for the `docker` CLI, for mcp-dfir's forensics container.

mcp-dfir runs every forensic command in a container of its forensics image
(docker_manager.py, through python_on_whales, which runs the `docker` binary on
PATH): it inspects the container by name, creates it with `container run`
(--detach, the case's four folders as volumes, --network none; python_on_whales
first runs `image inspect` to decide whether to pull) or starts it,
runs each command with `container exec` and reads its stdout and stderr line by
line, and stops it when the server exits. The bench runs the server inside a
container already, without a Docker daemon, so this program answers those
calls instead and changes nothing in the server:

- The forensics image is a root filesystem in the bench image (SIDECAR_ROOT),
  rebuilt from mcp-dfir's own Dockerfile (servers/mcp-dfir/Dockerfile).
- `container exec` runs the command in that root filesystem with proot, the
  volumes bound at their container paths, in the image's working directory
  and with its environment (as `docker exec` does: the server's environment
  is not passed in), with no stdin. stdout, stderr and the exit status are the command's own;
  a command the image does not have prints Docker's message on stdout and
  exits 127, as `docker exec` does.
- The container's state (created, running, its volumes) is kept in a JSON file
  per name under $MCP_DFIR_DOCKER_STATE, the stand-in for the daemon's state.

What it cannot reproduce without privileges: ":ro" volumes are bound
writable (proot has no read-only binds), and --network none is approximated by
pointing the proxy variables at a closed local port, so a program that honours
them (Volatility 3's symbol download, urllib) cannot reach a host.

BENCH_SIDECAR_STUBS, when set, is a folder bound at /bench-stubs in the
container and put first on its PATH, for PoCs that replace one of the image's
programs with a stub; it is not set unless a PoC sets it.

Every call is appended to calls.log in the state folder.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

SIDECAR_ROOT = Path("/opt/mcp-dfir-sidecar/rootfs")
SIDECAR_CONFIG = Path("/opt/mcp-dfir-sidecar/config.json")
IMAGE = "androsh7/forensics-docker:0.1.2"
# The published image's id (its config digest), reported by `image inspect`.
IMAGE_ID = "sha256:319cdb303b56e98c62647bfd3b6ccbd75b9097afd67a53c6f4595a18b64ec952"
PROOT = "/usr/local/bin/proot"
STATE = Path(os.environ.get("MCP_DFIR_DOCKER_STATE", "/tmp/mcp-dfir-docker"))
CLOSED_PROXY = "http://127.0.0.1:9"


def _log(argv: list[str]) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / "calls.log", "a", encoding="utf-8") as f:
        f.write(json.dumps(argv) + "\n")


def _no_such(name: str) -> None:
    sys.stderr.write(f"Error response from daemon: No such container: {name}\n")
    sys.exit(1)


def _records() -> list[dict]:
    if not STATE.is_dir():
        return []
    return [json.loads(p.read_text()) for p in sorted(STATE.glob("container-*.json"))]


def _find(ref: str) -> dict | None:
    for rec in _records():
        if ref in (rec["Name"], rec["Id"]) or (len(ref) >= 12 and rec["Id"].startswith(ref)):
            return rec
    return None


def _save(rec: dict) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / f"container-{rec['Id']}.json").write_text(json.dumps(rec))


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S.000000000Z", time.gmtime())


def _image_config() -> dict:
    return json.loads(SIDECAR_CONFIG.read_text())


def _inspect(rec: dict) -> dict:
    cfg = _image_config()
    return {
        "Id": rec["Id"],
        "Created": rec["Created"],
        "Path": cfg["Entrypoint"][0],
        "Args": cfg["Entrypoint"][1:],
        "State": {
            "Status": "running" if rec["Running"] else "exited",
            "Running": rec["Running"],
            "Paused": False,
            "Restarting": False,
            "OOMKilled": False,
            "Dead": False,
            "Pid": os.getpid() if rec["Running"] else 0,
            "ExitCode": 0 if rec["Running"] else 137,
            "Error": "",
            "StartedAt": rec["StartedAt"],
            "FinishedAt": rec.get("FinishedAt", "0001-01-01T00:00:00Z"),
        },
        "Image": rec["Image"],
        "Name": "/" + rec["Name"],
        "RestartCount": 0,
        "Platform": "linux",
        "Mounts": [
            {"Type": "bind", "Source": src, "Destination": dst, "Mode": mode, "RW": mode != "ro"}
            for src, dst, mode in rec["Volumes"]
        ],
        "Config": {
            "Hostname": rec["Id"][:12],
            "User": cfg["User"],
            "Env": cfg["Env"],
            "Cmd": None,
            "Image": rec["Image"],
            "WorkingDir": cfg["WorkingDir"],
            "Entrypoint": cfg["Entrypoint"],
        },
        "HostConfig": {"NetworkMode": rec["Network"]},
    }


def _split_volume(spec: str) -> tuple[str, str, str]:
    parts = spec.split(":")
    if len(parts) == 2:
        return parts[0], parts[1], "rw"
    return ":".join(parts[:-2]), parts[-2], parts[-1]


def cmd_inspect(args: list[str]) -> None:
    refs = [a for a in args if not a.startswith("-")]
    out = []
    for ref in refs:
        rec = _find(ref)
        if rec is None:
            _no_such(ref)
        out.append(_inspect(rec))
    print(json.dumps(out, indent=4))


def cmd_image(args: list[str]) -> None:
    """`image inspect`, which python_on_whales calls before `container run` to
    decide whether to pull: the image is present (it is the root filesystem)."""
    if not args or args[0] != "inspect":
        sys.stderr.write(f"docker stand-in: 'image {args[0] if args else ''}' is not supported\n")
        sys.exit(1)
    cfg = _image_config()
    out = []
    for ref in [a for a in args[1:] if not a.startswith("-")]:
        if ref not in (IMAGE, IMAGE_ID):
            sys.stderr.write(f"Error response from daemon: No such image: {ref}\n")
            sys.exit(1)
        out.append(
            {
                "Id": IMAGE_ID,
                "RepoTags": [IMAGE],
                "RepoDigests": [],
                "Created": "2026-04-11T19:42:27.177542628Z",
                "Architecture": os.uname().machine,
                "Os": "linux",
                "Config": {
                    "User": cfg["User"],
                    "Env": cfg["Env"],
                    "Entrypoint": cfg["Entrypoint"],
                    "WorkingDir": cfg["WorkingDir"],
                },
            }
        )
    print(json.dumps(out, indent=4))


def cmd_run(args: list[str]) -> None:
    name, network, volumes = None, "default", []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--name", "--volume", "-v", "--network", "--net"):
            val = args[i + 1]
            i += 2
        elif a.startswith("--") and "=" in a:
            a, val = a.split("=", 1)
            i += 1
        elif a.startswith("-"):
            i += 1
            continue
        else:
            break
        if a == "--name":
            name = val
        elif a in ("--volume", "-v"):
            volumes.append(_split_volume(val))
        elif a in ("--network", "--net"):
            network = val
    image = args[i] if i < len(args) else ""
    if image != IMAGE:
        sys.stderr.write(f"Unable to find image '{image}' locally (this stand-in has only {IMAGE})\n")
        sys.exit(125)
    if name and _find(name):
        sys.stderr.write(f'docker: Error response from daemon: Conflict. The container name "/{name}" is already in use.\n')
        sys.exit(125)
    cid = hashlib.sha256(f"{name}{time.time_ns()}".encode()).hexdigest()
    rec = {
        "Id": cid,
        "Name": name or cid[:12],
        "Image": IMAGE,
        "Network": network,
        "Volumes": volumes,
        "Created": _now(),
        "StartedAt": _now(),
        "Running": True,
    }
    _save(rec)
    print(cid)


def _set_running(args: list[str], running: bool) -> None:
    refs = [a for a in args if not a.startswith("-") and not a.isdigit()]
    for ref in refs:
        rec = _find(ref)
        if rec is None:
            _no_such(ref)
        rec["Running"] = running
        if running:
            rec["StartedAt"] = _now()
        else:
            rec["FinishedAt"] = _now()
        _save(rec)
        print(ref)


def cmd_rm(args: list[str]) -> None:
    for ref in [a for a in args if not a.startswith("-")]:
        rec = _find(ref)
        if rec is None:
            _no_such(ref)
        (STATE / f"container-{rec['Id']}.json").unlink()
        print(ref)


def _in_root(path: str) -> Path | None:
    """*path* inside the image, its links followed within the image; None if it is missing."""
    parts = [p for p in path.split("/") if p]
    seen, done = 0, []
    while parts:
        part = parts.pop(0)
        if part == "..":
            done = done[:-1]
            continue
        if part == ".":
            continue
        host = SIDECAR_ROOT.joinpath(*done, part)
        if host.is_symlink():
            seen += 1
            if seen > 40:
                return None
            target = os.readlink(host)
            parts = [p for p in target.split("/") if p] + parts
            if target.startswith("/"):
                done = []
            continue
        if not host.exists():
            return None
        done.append(part)
    return SIDECAR_ROOT.joinpath(*done)


def _which(cmd: str, path: str) -> bool:
    dirs = [""] if "/" in cmd else path.split(":")
    for d in dirs:
        p = _in_root(f"{d}/{cmd}")
        if p is not None and p.is_file() and os.access(p, os.X_OK):
            return True
    return False


def cmd_exec(args: list[str]) -> None:
    i = 0
    workdir, extra_env = None, {}
    while i < len(args) and args[i].startswith("-"):
        a = args[i]
        if a in ("--workdir", "-w"):
            workdir = args[i + 1]
            i += 2
        elif a in ("--env", "-e"):
            k, _, v = args[i + 1].partition("=")
            extra_env[k] = v
            i += 2
        elif a in ("--user", "-u", "--env-file", "--detach-keys"):
            i += 2
        else:
            i += 1
    ref, command = args[i], args[i + 1 :]
    rec = _find(ref)
    if rec is None:
        _no_such(ref)
    if not rec["Running"]:
        sys.stderr.write(f"Error response from daemon: container {rec['Id']} is not running\n")
        sys.exit(1)
    cfg = _image_config()
    env = dict(e.split("=", 1) for e in cfg["Env"])
    env.update(HOSTNAME=rec["Id"][:12], HOME=cfg["Home"])
    env.update(extra_env)
    for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "all_proxy"):
        env[k] = CLOSED_PROXY
    binds = ["-b", "/proc", "-b", "/dev", "-b", "/sys"]
    for src, dst, _mode in rec["Volumes"]:
        binds += ["-b", f"{os.path.realpath(src)}:{dst}"]
    stubs = os.environ.get("BENCH_SIDECAR_STUBS")
    if stubs:
        binds += ["-b", f"{stubs}:/bench-stubs"]
        env["PATH"] = "/bench-stubs:" + env["PATH"]
    if not command or not _which(command[0], env["PATH"]):
        print(
            "OCI runtime exec failed: exec failed: unable to start container process: "
            f'exec: "{command[0] if command else ""}": executable file not found in $PATH',
            flush=True,
        )
        sys.exit(127)
    # `docker exec` without --interactive gives the command no stdin; the
    # server's stdin is its MCP stream, which the command must not read.
    null = os.open(os.devnull, os.O_RDONLY)
    os.dup2(null, 0)
    argv = [PROOT, "-r", str(SIDECAR_ROOT), *binds, "-w", workdir or cfg["WorkingDir"] or "/", *command]
    os.execve(PROOT, argv, env)


def main() -> None:
    argv = sys.argv[1:]
    _log(argv)
    # Global options python_on_whales may put first (--config, --context, ...).
    while argv and argv[0].startswith("-"):
        argv = argv[2:] if argv[0] in ("--config", "--context", "--host", "-H", "--log-level") else argv[1:]
    if argv and argv[0] == "container":
        argv = argv[1:]
    if not argv:
        sys.exit(0)
    verb, rest = argv[0], argv[1:]
    handlers = {
        "inspect": cmd_inspect,
        "run": cmd_run,
        "exec": cmd_exec,
        "start": lambda a: _set_running(a, True),
        "stop": lambda a: _set_running(a, False),
        "kill": lambda a: _set_running(a, False),
        "rm": cmd_rm,
        "remove": cmd_rm,
        "image": cmd_image,
    }
    if verb not in handlers:
        sys.stderr.write(f"docker stand-in: '{verb}' is not supported\n")
        sys.exit(1)
    handlers[verb](rest)


if __name__ == "__main__":
    if shutil.which(PROOT) is None:
        sys.stderr.write("docker stand-in: proot is not installed\n")
        sys.exit(1)
    main()
