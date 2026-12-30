#!/usr/bin/env python3
"""Local receipts and guarded file writes for opt-in maintenance. No host calls or task decisions."""
from __future__ import annotations

import argparse
from datetime import datetime
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys

from checker_support import (atomic_write_bytes, configure_utf8_stdio, direct_destination,
                             direct_exists, require_supported_python)


HOSTS = ("codex", "dsh")
SCHEDULE = re.compile(r"(?:(?:4|6|12)h|(?:[01]\d|2[0-3]):[0-5]\d)", re.ASCII)
TOKEN = re.compile("[a-f0-9]{32}")
JOB = re.compile(r"[\w.:@-]{1,200}")
INDEX_MARKER = "- 管理子项目 [".encode()
NOTE_LIMIT = 8 * 1024 * 1024


def require(valid, reason="Invalid maintenance receipt. Check the original host."):
    if not valid:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def notebook(root):
    candidates = [root / name for name in (".agent-loop", "agent-loop")
                  if direct_exists(root / name, directory=True)]
    require(len(candidates) <= 1, "Ambiguous notebook roots")
    return candidates[0] if candidates else root / ".agent-loop"


def identity(root):
    # A reused pathname must not inherit a previous occupant's grant.
    info = root.stat()
    book = notebook(root)
    target = book.stat()
    return digest(str((str(book), info.st_dev, info.st_ino, target.st_dev, target.st_ino)).encode())


def registrations(root, names):
    """Check only approved targets. The dashboard parser itself never follows a link."""
    from board_project import managed_links, markdown_targets, notes, public_link_text, split_definitions
    for name, text, _ in notes(notebook(root) / "memory", []):
        text, definitions = split_definitions(text, public_link_text)
        links = {v.strip("<>") for v in markdown_targets(public_link_text(text), definitions)}
        for path, target, _ in managed_links(text, name, root, links):
            key = path.relative_to(root).as_posix()
            if key in names:
                try:
                    direct_destination(target.parent)
                    if direct_exists(target):
                        yield key
                except (OSError, ValueError, RuntimeError):
                    continue


def receipt_path(root):
    folder = notebook(root) / ".local/maintain"
    direct_destination(folder)
    return folder / "receipt.json"


def scope_key(entry, grant):
    return digest(json.dumps([grant["nonce"], entry["project"], entry["host"], grant["children"]],
                             sort_keys=True).encode())[:32]


def grants(entry):
    yield entry
    if "pending" in entry:
        yield entry["pending"]


def review_time(stamp):
    value = datetime.fromisoformat(stamp)
    require(value.tzinfo is not None)
    return value


def load(root):
    path = receipt_path(root)
    if not direct_exists(path):
        return None
    require(path.stat().st_size <= 1024 * 1024)
    entry = json.loads(path.read_bytes())
    require(isinstance(entry, dict) and entry.get("project") == identity(root))
    require(entry["host"] in HOSTS and entry["state"] in ("active", "paused", "pending"))
    for grant in grants(entry):
        require(TOKEN.fullmatch(grant["nonce"]) and SCHEDULE.fullmatch(grant["time"])
                and isinstance(grant["children"], dict) and grant["key"] == scope_key(entry, grant))
        require(isinstance(grant["suspended"], list)
                and set(grant["suspended"]).issubset(grant["children"]))
    require(entry["state"] == "pending" or JOB.fullmatch(entry["id"]))
    if "pending" in entry:
        request = entry["pending"]
        require(TOKEN.fullmatch(request["ticket"]))
        require(request["action"] in ("create", "update", "resume", "pause")
                and request["target"] == ("paused" if request["action"] == "pause" else "active"))
    require(entry["state"] != "pending" or "pending" in entry)
    if "run" in entry:
        run = entry["run"]
        require(entry["state"] == "active" and TOKEN.fullmatch(run["run"]))
        require(isinstance(run["projects"], list) and set(run["projects"]) <= {".", *entry["children"]}
                and isinstance(run["updated"], list) and set(run["updated"]).issubset(run["projects"]))
    require(isinstance(entry.get("reviewed", {}), dict))
    for stamp in entry.get("reviewed", {}).values():
        review_time(stamp)
    summary(entry)
    return entry


def summary(entry):
    if not entry:
        return {"state": "unconfigured"}
    grant = entry.get("pending", entry)
    suspended = set(grant["suspended"])
    children = set(grant["children"]) - suspended
    result = dict(state="pending" if "pending" in entry else entry["state"], host=entry["host"],
                  time=grant["time"], scope="managed" if children else "project",
                  managedCount=len(children))
    if suspended:
        result["suspendedCount"] = len(suspended)
    if entry.get("pauseRequested"):
        result.update(state="pending", pauseRequested=True)
    if "lastRun" in entry:
        last = entry["lastRun"]
        stamp = review_time(last["at"])
        result["lastRun"] = dict(at=stamp.isoformat(timespec="seconds"))
        if last.get("initial") is True:
            result["lastRun"]["initial"] = True
        interrupted = last.get("interrupted") is True
        for field in (("updated",) if interrupted else ("inspected", "updated", "skipped")):
            require(type(last[field]) is int and last[field] >= 0)
            result["lastRun"][field] = last[field]
        if interrupted:
            result["lastRun"]["interrupted"] = True
        else:
            require(last["updated"] <= last["inspected"])
    return result


BAD_RECORD = (KeyError, TypeError, ValueError, OSError, RuntimeError, OverflowError, subprocess.TimeoutExpired)


def maintenance_snapshot(root):
    """Export only safe, local display fields. No children, keys, task IDs or native queries."""
    try:
        return summary(load(root))
    except BAD_RECORD:
        return {"state": "unknown"}


def enrolled(root, name):
    child = root / name
    require(child.is_relative_to(root) and name != "." and child.relative_to(root).as_posix() == name)
    direct_destination(child)
    # Do not reach through an intermediate project to compete with its own grant.
    for parent in child.parents:
        if parent == root:
            break
        require(not notebook(parent).exists(), "Use the nearest project's schedule")
    return identity(child)


def eligible(root, entry, selected=None):
    """A revoked or broken link stays suspended until explicitly authorized again."""
    allowed = ["."]
    names = ({selected} if selected else set(entry["children"])) - set(entry.get("suspended", [])) - {"."}
    if not names:
        return allowed
    current = set(registrations(root, names))
    for name in sorted(names):
        try:
            # Pausing a child's own schedule must not silently hand it to a parent.
            if name in current and enrolled(root, name) == entry["children"][name]:
                if not load(root / name):
                    allowed.append(name)
                continue
        except BAD_RECORD:
            pass
        entry.setdefault("suspended", []).append(name)
    if selected and selected in entry.get("suspended", []):
        save(root, entry)
    return allowed


def scope(root, args):
    names = set(args.include)
    require(not names or names.issubset(set(registrations(root, names))), "Not a registered direct project")
    return {name: enrolled(root, name) for name in sorted(names)}


def prepare(root, args, entry):
    on = args.mode == "on"
    change_scope = bool(args.include or args.project_only)
    # An earlier host action may settle after the user asks us to stop.
    if entry and args.mode == "off" and (entry["state"] != "paused" or "pending" in entry):
        entry["pauseRequested"] = True
        run = entry.pop("run", None)
        if run:
            entry["lastRun"] = dict(at=datetime.now().astimezone().isoformat(),
                                    interrupted=True, updated=len(set(run["updated"])))
            if run.get("initial"):
                entry["lastRun"]["initial"] = True
        if "pending" in entry:
            entry["pending"]["pauseRequested"] = True
            save(root, entry)
    if entry and change_scope:
        # Apply withdrawals to the live grant and any outstanding reply immediately.
        # Cancelling an unsuccessful host update cannot restore withdrawn access.
        keep = set(args.include)
        if args.mode == "restrict":
            require(keep <= set().union(*(g["children"] for g in grants(entry))),
                    "Withdrawal cannot add a project")
        changed = False
        for grant in grants(entry):
            removed = set(grant["children"]) - keep - set(grant["suspended"])
            if removed:
                grant["suspended"] = sorted(removed.union(grant["suspended"]))
                changed = True
        # Withdrawal must survive an unavailable retained project or a failed host update.
        if changed:
            save(root, entry)
        if args.mode == "restrict":
            return dict(action="restricted", **summary(entry))
        retained = scope(root, args)
    if entry and "pending" in entry:
        return dict(action="pending", **summary(entry))
    if not entry and not on:
        return dict(action="none", state="unconfigured")
    if not entry:
        children = scope(root, args)
        entry = dict(project=identity(root), host=args.host, nonce=secrets.token_hex(16),
                     state="pending", time=args.time or "6h", children=children, suspended=[])
        entry["key"] = scope_key(entry, entry)
        action = "create"
    else:
        children = retained if change_scope else entry["children"]
        if entry["state"] == ("active" if on else "paused") and not entry.get("pauseRequested"):
            if (children == entry["children"] and not (change_scope and entry.get("suspended"))
                    and (not args.time or args.time == entry["time"])):
                return dict(action="reuse", id=entry["id"], **summary(entry))
            if "run" in entry:
                return dict(action="busy", **summary(entry))
            action = "update"
        else:
            action = "resume" if on else "pause"
    rotate = action == "resume" or (action == "update" and change_scope)
    request = dict(action=action, ticket=secrets.token_hex(16), time=args.time or entry["time"],
                   target="active" if on else "paused", children=children,
                   nonce=secrets.token_hex(16) if rotate else entry["nonce"],
                   suspended=[] if change_scope else entry["suspended"])
    request["key"] = scope_key(entry, request)
    entry.pop("initialDigest", None)
    entry["pending"] = request
    save(root, entry)
    return dict(**request, host=entry["host"], id=entry.get("id"))


def save(root, entry):
    data = json.dumps(entry, ensure_ascii=False, sort_keys=True).encode()
    require(len(data) <= 1024 * 1024, "Receipt too large")
    atomic_write_bytes(receipt_path(root), data)


def reconcile(root, args, entry):
    request = entry.get("pending")
    require(request and request["ticket"] == args.ticket, "No matching outstanding reservation")
    if args.command == "cancel":
        if entry["state"] == "pending":
            receipt_path(root).unlink()
            return summary(None)
    else:
        require(args.state == request["target"] and args.time == request["time"]
                and JOB.fullmatch(args.id) and args.id == entry.get("id", args.id),
                "The observed job does not match the reservation")
        entry.update(state=args.state, time=args.time, id=args.id,
                     children=request["children"], key=request["key"], nonce=request["nonce"],
                     suspended=request["suspended"])
        entry.pop("run", None)
        if not request.get("pauseRequested"):
            entry.pop("pauseRequested", None)
        if "reviewed" in entry:
            entry["reviewed"] = {k: v for k, v in entry["reviewed"].items() if k == "." or k in entry["children"]}
    if entry["state"] == "paused":
        entry.pop("pauseRequested", None)
    del entry["pending"]
    result = summary(entry)
    # Only the caller confirming a new activation gets a one-use immediate pass.
    if (args.command == "confirm" and request["action"] in ("create", "resume")
            and result["state"] == "active"):
        result["initial"] = secrets.token_hex(16)
        entry["initialDigest"] = digest(result["initial"].encode())
    save(root, entry)
    return result


def note_path(root, entry, name):
    rel = Path(name)
    require(not rel.is_absolute() and rel.as_posix() == name and len(rel.parts) >= 3
            and rel.suffix == ".md" and not rel.name.startswith(".") and ":" not in name
            and rel.parent.name in ("goals", "memory") and ".." not in rel.parts, "Expected a relative project note")
    owner = rel.parents[2]
    require(owner.as_posix() in entry["run"]["projects"]
            and owner.as_posix() in eligible(root, entry, owner.as_posix()),
            "Unapproved or changed project")
    path = root / rel
    protected = {"projects.md", "index.md", "agents.md", "agents.override.md", "claude.md", "skill.md"}
    require(path.parent.parent == notebook(root / owner) and path.name.casefold() not in protected,
            "Wrong notebook or protected project index")
    direct_destination(path.parent)
    require(direct_exists(path) and path.stat().st_size <= NOTE_LIMIT, "Expected an existing regular note")
    return path


def check_metadata(path):
    """Do not replace files with permissions or metadata we cannot carry over."""
    if os.name == "nt":
        return
    info = path.stat()
    require(info.st_uid == os.geteuid() and info.st_gid == path.parent.stat().st_gid
            and not (info.st_mode & 0o7000), "Check file ownership and permissions")
    if sys.platform == "darwin":
        # macOS Python lacks os.listxattr. Reject custom attributes and ACL entries.
        meta = subprocess.run(["/bin/ls", "-lend@", path], env={"LC_ALL": "C", "PATH": os.defpath},
                              capture_output=True, timeout=5)
        require(meta.returncode == 0 and all(re.fullmatch(rb"\s*com\.apple\.provenance\s+\d+\s*", row)
                for row in meta.stdout.splitlines()[1:]), "Skip notes with special permissions or attributes")
    elif hasattr(os, "listxattr"):
        require(not os.listxattr(path), "Skip notes with extended attributes")


def edit(root, args, entry):
    path = note_path(root, entry, args.file)
    data = path.read_bytes()
    require(INDEX_MARKER not in data and "\0" not in data.decode("utf-8-sig"), "Protected index or invalid note")
    # Identical note contents cannot transfer a snapshot to a different project or run.
    def fingerprint(content):
        return digest((args.run + "\0" + args.file + "\0").encode() + content)

    current = fingerprint(data)
    if args.command == "snapshot":
        return dict(digest=current)

    def unchanged():
        check_metadata(path)
        require(load(root) == entry and note_path(root, entry, args.file) == path
                and path.stat().st_mode == mode and fingerprint(path.read_bytes()) == args.expected,
                "Record changed. Read the original again.")

    require(current == args.expected, "Stale edit")
    mode = path.stat().st_mode
    require(mode & 0o222 and os.access(path, os.W_OK), "Read-only note")
    body = args.body
    if data.startswith(b"\xef\xbb\xbf") and not body.startswith(b"\xef\xbb\xbf"):
        body = b"\xef\xbb\xbf" + body
    if b"\r\n" in data and b"\n" not in data.replace(b"\r\n", b""):
        body = body.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    require(len(body) <= NOTE_LIMIT and body.decode("utf-8-sig").strip() and b"\0" not in body
            and INDEX_MARKER not in body, "Expected a nonempty UTF-8 note, not an index")
    if body == data:
        return dict(written=False)
    atomic_write_bytes(path, body, before_replace=unchanged, mode=mode)
    project = path.parents[2].relative_to(root).as_posix()
    if project not in entry["run"]["updated"]:
        entry["run"]["updated"].append(project)
        save(root, entry)
    return dict(written=True, digest=fingerprint(body))


def execute(root, args):
    entry = load(root)
    if args.command == "status":
        if entry:
            entry.pop("initialDigest", None)
        return {**(entry or {}), **summary(entry)}
    if entry and entry["host"] != args.host:
        require(args.command == "prepare", "Use the original host")
        return dict(action="other-host", **summary(entry))
    if args.command == "prepare":
        return prepare(root, args, entry)
    require(entry, "No local registration")
    if args.command in ("confirm", "cancel"):
        return reconcile(root, args, entry)
    require("pending" not in entry and not entry.get("pauseRequested") and entry["state"] == "active",
            "No confirmed active schedule")
    if args.command == "begin":
        if args.initial is not None:
            require(entry.get("initialDigest") == digest(args.initial.encode()), "No unused activation pass")
        else:
            require(args.key == entry["key"], "Unrecognized scheduled delivery")
        if entry.get("run"):
            return dict(action="busy")
        reviewed = entry.get("reviewed", {})
        projects = sorted(eligible(root, entry), key=lambda name:
                          review_time(reviewed[name]).timestamp() if name in reviewed else float("-inf"))
        run = dict(run=secrets.token_hex(16), projects=projects, updated=[])
        # A scheduled pass that arrives first also consumes the one-off opportunity.
        entry.pop("initialDigest", None)
        if args.initial is not None:
            run["initial"] = True
        entry["run"] = run
        save(root, entry)
        return dict(action="inspect", skipped=1 + len(entry["children"]) - len(projects), **run)
    run = entry.get("run")
    require(run and run["run"] == args.run, "Missing, stale or interrupted pass")
    if args.command in ("snapshot", "replace"):
        return edit(root, args, entry)
    checked = set(args.checked)
    require(set(run["updated"]) <= checked <= set(run["projects"])
            and set(args.reviewed).issubset(checked),
            "Use --checked for every changed project. Reserve --reviewed for completed reviews.")
    now = datetime.now().astimezone().isoformat()
    for name in args.reviewed:
        entry.setdefault("reviewed", {})[name] = now
    entry["lastRun"] = dict(at=now, inspected=len(checked), updated=len(run["updated"]),
                            skipped=1 + len(entry["children"]) - len(checked))
    if run.get("initial"):
        entry["lastRun"]["initial"] = True
    del entry["run"]
    save(root, entry)
    return summary(entry)


def locked(root, args):
    if args.command == "status":
        return execute(root, args)
    folder = receipt_path(root).parent
    guard = folder / "writing.lock"
    if (args.mode in ("off", "restrict") and not direct_exists(guard)
            and not direct_exists(folder / "receipt.json")):
        return dict(action="none", state="unconfigured")
    if not folder.exists():
        require(args.command == "prepare" and args.mode == "on", "No local registration")
        identity(root)
        scope(root, args)
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    # The OS releases this short critical section even when a CLI process is killed.
    # A reservation or in-progress review survives until explicitly reconciled.
    direct_exists(guard)
    with guard.open("a+b") as lock:
        try:
            if os.name == "nt":
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            if error.errno in {errno.EACCES, errno.EAGAIN} and args.command in ("prepare", "begin"):
                return dict(action="busy")
            raise
        ignore = folder / ".gitignore"
        if direct_exists(ignore):
            require(ignore.stat().st_size <= 3 and ignore.read_bytes() in (b"*", b"*\n", b"*\r\n"),
                    "Check receipt privacy. Do not overwrite custom ignore rules.")
        elif direct_exists(folder / "receipt.json") or (args.command == "prepare" and args.mode == "on"):
            if direct_exists(folder / "receipt.json"):
                load(root)
            with ignore.open("x", encoding="utf-8") as output:
                output.write("*\n")
        return execute(root, args)


def arguments():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("command", choices=("status", "prepare", "confirm", "cancel", "begin",
                                            "snapshot", "replace", "finish"))
    parser.add_argument("mode", nargs="?", choices=("on", "off", "restrict"))
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--host", choices=HOSTS, required=True)
    parser.add_argument("--project-only", action="store_true")
    for key in ("time", "ticket", "id", "state", "key", "initial", "file", "expected", "run"):
        parser.add_argument("--" + key)
    for key in ("include", "checked", "reviewed"):
        parser.add_argument("--" + key, action="append", default=[])
    single = [x.partition("=")[0] for x in sys.argv[1:] if x.startswith("--")
              and x.partition("=")[0] not in ("--include", "--checked", "--reviewed")]
    require(len(set(single)) == len(single), "Repeated maintenance option")
    args = parser.parse_args()
    require((args.command == "prepare") == bool(args.mode), "Use prepare on, off or restrict")
    require(sum(k is not None for k in (args.key, args.initial)) == int(args.command == "begin"),
            "Only begin takes exactly one of --key or --initial")
    fields = {"status": (), "prepare": (), "begin": (), "cancel": ("ticket",),
              "confirm": ("ticket", "id", "time", "state"), "snapshot": ("run", "file"),
              "replace": ("run", "file", "expected"), "finish": ("run",)}
    for option in set().union(*fields.values()):
        if option == "time" and args.mode == "on":
            continue
        require((getattr(args, option) is not None) == (option in fields[args.command]), "Check --" + option)
    require(args.time is None or SCHEDULE.fullmatch(args.time), "Use 4h, 6h, 12h or local HH:MM")
    require(not (args.checked or args.reviewed) or args.command == "finish", "Only finish reports coverage")
    if args.include or args.project_only:
        require(args.mode in ("on", "restrict") and not (args.include and args.project_only),
                "Specify one scope for prepare on or restrict")
    else:
        require(args.mode != "restrict", "Specify the remaining scope")
    if args.command == "replace":
        args.body = sys.stdin.buffer.read(NOTE_LIMIT + 1)
    return args


def main():
    configure_utf8_stdio()
    require_supported_python()
    try:
        args = arguments()
        root = direct_destination(args.root.absolute())
        require(root.is_dir(), "Expected an existing project")
        result = locked(root, args)
        print(json.dumps(result, ensure_ascii=False))
    except BAD_RECORD as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
