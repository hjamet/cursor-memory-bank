#!/usr/bin/env python3
"""
slideflow_watcher_cli.py (v2.30.0) — Agnostic CLI for managing SlideFlow
script wake-up watchers in `<vault>/_agents/slideflow_watchers.json`.

Invariants:
- Strict 1-watcher-per-project/note uniqueness (normalizes `key` and deduplicates by `notePath`).
- Default check frequency is **15 minutes** (inherited from SlideFlow settings). Individual scripts
  may override via script frontmatter (`# --- / # interval_min: <N> / # ---` or
  `# slideflow-interval-min: <N>`) or `--interval-min <N>` (1-1440 min). SOBRIETY RULE: ALWAYS
  keep the 15-minute default when sufficient; do NOT shorten without a strong operational reason.
- Optional cross-PC host targeting (`--target-host`, `--exclude-host self`, or frontmatter
  `target_hosts` / `exclude_hosts`) allows scheduling a one-shot task on the OTHER PC.
- Shares the exact OS cross-process lock `<tmpdir>/slideflow_watchers.lock` + atomic replace
  protocol with SlideFlow (`atomicJsonStore.ts`).
- Embeds script source directly inside `_agents/slideflow_watchers.json` by default so Obsidian Sync
  propagates script updates across all PCs automatically (when "Sync all other types" is enabled).
- Preserves `activeRun` and `conversationsByHost` when an active agent updates/improves its own
  watcher before finishing.
- SAME-CONVERSATION REUSE (DEFAULT ON): SlideFlow automatically resumes each watcher's existing
  conversation on the same PC (when idle, unarchived, same project & model) and rotates to a fresh
  conversation only when too long (> 80 LLM turns per `token_telemetry_cli.py` or >= 2 Antigravity
  compactions). Optional override via `--reuse-conversation false` or frontmatter
  `reuse_conversation: false`, and `--reset-conversation` to force a fresh thread next wake.
- ANTI-FALSE-WAKEUP RULE (NUANCED): if an agent is woken up when there is nothing to do, it MUST
  inspect `get <key>` + trigger output to distinguish (a) a genuine false positive or logic bug
  (fix via `upsert` / `pause` / `remove` and verify exit 0 locally) from (b) a healthy script
  (normal anti-silence `safety_timeout` or legitimate event already resolved in the meantime — do
  NOT modify a healthy script and NEVER over-filter or swallow real Fail-Fast errors).
- Fail-Fast: invalid arguments, invalid frontmatter, missing script files, corrupted JSON, or lock
  timeouts always exit != 0.
"""

from __future__ import annotations

import argparse
import ctypes
import datetime as dt
import json
import os
import re
import socket
import sys
import tempfile
import time
import unicodedata
from pathlib import Path
from typing import Any

VERSION = "2.30.0"
LOCK_NAME = "slideflow_watchers.lock"
WATCHERS_REL_PATH = Path("_agents") / "slideflow_watchers.json"
VALID_RUNTIMES = ("python", "node", "powershell", "bash")
DEFAULT_POLL_INTERVAL_MIN = 15
MIN_INTERVAL_MIN = 1
MAX_INTERVAL_MIN = 1440
LOCK_TIMEOUT_SEC = 15.0
LOCK_STALE_SEC = 20.0
LOCK_DEAD_PID_GRACE_SEC = 1.0

FRONTMATTER_INTERVAL_KEYS = {
    "interval_min",
    "check_interval_min",
    "poll_interval_min",
    "slideflow_interval_min",
    "interval",
}
FRONTMATTER_TARGET_HOST_KEYS = {
    "target_hosts",
    "target_host",
    "only_hosts",
    "only_host",
    "slideflow_target_hosts",
    "slideflow_target_host",
}
FRONTMATTER_EXCLUDE_HOST_KEYS = {
    "exclude_hosts",
    "exclude_host",
    "skip_hosts",
    "skip_host",
    "slideflow_exclude_hosts",
    "slideflow_exclude_host",
}
FRONTMATTER_REUSE_CONV_KEYS = {
    "reuse_conversation",
    "reuse_conv",
    "slideflow_reuse_conversation",
}


def normalize_host_list(items: list[str] | None, current_host: str | None = None) -> list[str]:
    if not items:
        return []
    out: list[str] = []
    seen: set[str] = set()
    for raw in items:
        for part in str(raw).strip().strip("[]").split(","):
            tok = part.strip().strip('"').strip("'").strip()
            if not tok:
                continue
            if tok.lower() == "none":
                return []
            if tok.lower() == "self" and current_host:
                tok = current_host
            low = tok.lower()
            if low not in seen:
                seen.add(low)
                out.append(tok)
    return out


def parse_interval_minutes(raw: str) -> int | None:
    text = (raw or "").strip().strip('"').strip("'").strip().lower()
    if not text or text in ("default", "auto", "none", "0"):
        return None
    m_hour = re.match(r"^(\d+(?:\.\d+)?)\s*(?:h|hr|hrs|hour|hours)$", text)
    if m_hour:
        mins = int(round(float(m_hour.group(1)) * 60.0))
        if mins < MIN_INTERVAL_MIN or mins > MAX_INTERVAL_MIN:
            raise ValueError(
                f"Interval '{raw}' out of range ({MIN_INTERVAL_MIN}-{MAX_INTERVAL_MIN} min)."
            )
        return mins
    m_min = re.match(r"^(\d+)\s*(?:m|min|mins|minute|minutes)?$", text)
    if m_min:
        mins = int(m_min.group(1))
        if mins < MIN_INTERVAL_MIN or mins > MAX_INTERVAL_MIN:
            raise ValueError(
                f"Interval '{raw}' out of range ({MIN_INTERVAL_MIN}-{MAX_INTERVAL_MIN} min)."
            )
        return mins
    raise ValueError(
        f"Invalid interval '{raw}' (expected integer {MIN_INTERVAL_MIN}-{MAX_INTERVAL_MIN} min, e.g. 15, 5m, 1h, or default)."
    )


def parse_script_frontmatter(script_content: str, current_host: str | None = None) -> dict[str, Any]:
    """Parses optional SlideFlow frontmatter/header directives from script source (Fail-Fast on invalid values)."""
    res: dict[str, Any] = {
        "intervalMin": None,
        "hasInterval": False,
        "targetHosts": None,
        "excludeHosts": None,
        "reuseConversation": None,
    }
    if not script_content or not script_content.strip():
        return res

    lines = script_content.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    in_frontmatter = False
    in_block_doc: str | None = None
    active_list_key: str | None = None

    def _apply(raw_key: str, raw_val: str) -> None:
        nonlocal active_list_key
        key = raw_key.strip().lower().replace("-", "_")
        val = raw_val.strip()
        if key in FRONTMATTER_INTERVAL_KEYS:
            active_list_key = None
            val_low = val.strip().strip('"').strip("'").strip().lower()
            if val_low == "0":
                raise ValueError(
                    f"Frontmatter ({raw_key}): interval '0' out of range ({MIN_INTERVAL_MIN}-{MAX_INTERVAL_MIN} min; use 'default' to inherit 15 min)."
                )
            res["intervalMin"] = parse_interval_minutes(val)
            res["hasInterval"] = True
        elif key in FRONTMATTER_TARGET_HOST_KEYS:
            if not val:
                active_list_key = "target"
                if res["targetHosts"] is None:
                    res["targetHosts"] = []
            else:
                active_list_key = None
                res["targetHosts"] = normalize_host_list([val], current_host)
        elif key in FRONTMATTER_EXCLUDE_HOST_KEYS:
            if not val:
                active_list_key = "exclude"
                if res["excludeHosts"] is None:
                    res["excludeHosts"] = []
            else:
                active_list_key = None
                res["excludeHosts"] = normalize_host_list([val], current_host)
        elif key in FRONTMATTER_REUSE_CONV_KEYS:
            active_list_key = None
            val_low = val.strip().strip('"').strip("'").strip().lower()
            if val_low in ("", "default", "auto"):
                res["reuseConversation"] = None
            elif val_low in ("1", "true", "yes", "on"):
                res["reuseConversation"] = True
            elif val_low in ("0", "false", "no", "off"):
                res["reuseConversation"] = False
            else:
                raise ValueError(
                    f"Frontmatter ({raw_key}): invalid boolean '{val}' (expected true/false)."
                )
        else:
            active_list_key = None

    for idx, raw_line in enumerate(lines[:45]):
        trimmed = raw_line.strip()
        if idx == 0 and trimmed.startswith("#!"):
            continue
        if idx <= 2 and re.match(r"^#\s*-\*-\s*coding[:=]", trimmed, re.IGNORECASE):
            continue

        if in_block_doc is None:
            if trimmed.startswith('"""'):
                if len(trimmed) >= 6 and trimmed.endswith('"""'):
                    inner = trimmed[3:-3].strip()
                    m_single = re.match(r"^@?slideflow[-_ ]?interval[-_ ]?min\s*[:=]\s*(.+)$", inner, re.IGNORECASE)
                    if m_single:
                        _apply("interval_min", m_single.group(1))
                    continue
                in_block_doc = "py3d"
                if trimmed[3:].strip() == "---":
                    in_frontmatter = True
                continue
            if trimmed.startswith("'''"):
                if len(trimmed) >= 6 and trimmed.endswith("'''"):
                    continue
                in_block_doc = "py3s"
                if trimmed[3:].strip() == "---":
                    in_frontmatter = True
                continue
            if trimmed.startswith("/*"):
                if "*/" in trimmed:
                    continue
                in_block_doc = "cblock"
                if re.sub(r"^\*+\s*", "", trimmed[2:]).strip() == "---":
                    in_frontmatter = True
                continue
            if trimmed.startswith("<#"):
                if "#>" in trimmed:
                    continue
                in_block_doc = "psblock"
                if trimmed[2:].strip() == "---":
                    in_frontmatter = True
                continue
        else:
            closes = (
                (in_block_doc == "py3d" and trimmed.endswith('"""'))
                or (in_block_doc == "py3s" and trimmed.endswith("'''"))
                or (in_block_doc == "cblock" and trimmed.endswith("*/"))
                or (in_block_doc == "psblock" and trimmed.endswith("#>"))
            )
            if closes:
                if in_frontmatter:
                    break
                in_block_doc = None
                continue

        is_comment_line = (
            in_block_doc is not None
            or trimmed == ""
            or trimmed.startswith("#")
            or trimmed.startswith("//")
            or trimmed.startswith("*")
        )
        if not is_comment_line:
            break

        cleaned = trimmed
        if cleaned.startswith("#"):
            cleaned = re.sub(r"^#+\s?", "", cleaned).strip()
        elif cleaned.startswith("//"):
            cleaned = re.sub(r"^//+\s?", "", cleaned).strip()
        elif in_block_doc == "cblock" and cleaned.startswith("*"):
            cleaned = re.sub(r"^\*+\s?", "", cleaned).strip()

        if cleaned == "---":
            if not in_frontmatter:
                in_frontmatter = True
                active_list_key = None
                continue
            break

        if in_frontmatter:
            if not cleaned:
                continue
            if active_list_key and cleaned.startswith("- "):
                item = cleaned[2:].strip().strip('"').strip("'").strip()
                if item:
                    if active_list_key == "target":
                        res["targetHosts"] = normalize_host_list((res["targetHosts"] or []) + [item], current_host)
                    else:
                        res["excludeHosts"] = normalize_host_list((res["excludeHosts"] or []) + [item], current_host)
                continue
            kv = re.match(r"^([a-zA-Z0-9_-]+)\s*:\s*(.*)$", cleaned)
            if kv:
                _apply(kv.group(1), kv.group(2))
            continue

        if not cleaned:
            continue
        m_int = re.match(r"^@?slideflow[-_ ]?interval[-_ ]?min\s*[:=]\s*(.+)$", cleaned, re.IGNORECASE)
        if m_int:
            _apply("interval_min", m_int.group(1))
            continue
        m_tgt = re.match(r"^@?slideflow[-_ ]?target[-_ ]?hosts?\s*[:=]\s*(.+)$", cleaned, re.IGNORECASE)
        if m_tgt:
            _apply("target_hosts", m_tgt.group(1))
            continue
        m_exc = re.match(r"^@?slideflow[-_ ]?exclude[-_ ]?hosts?\s*[:=]\s*(.+)$", cleaned, re.IGNORECASE)
        if m_exc:
            _apply("exclude_hosts", m_exc.group(1))
            continue
        m_reuse = re.match(r"^@?slideflow[-_ ]?reuse[-_ ]?conv(?:ersation)?\s*[:=]\s*(.+)$", cleaned, re.IGNORECASE)
        if m_reuse:
            _apply("reuse_conversation", m_reuse.group(1))
            continue
        m_cmp = re.match(r"^@?slideflow\s*:\s*(.+)$", cleaned, re.IGNORECASE)
        if m_cmp:
            for pair in re.split(r"[;,]", m_cmp.group(1)):
                mp = re.match(r"^([a-zA-Z0-9_-]+)\s*[:=]\s*(.+)$", pair.strip())
                if mp:
                    _apply(mp.group(1), mp.group(2))

    return res


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def normalize_key(raw: str) -> str:
    text = unicodedata.normalize("NFKD", (raw or "").strip())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower()
    if text.endswith(".md"):
        text = text[:-3]
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text


def normalize_note_path(raw: str | None) -> str:
    if not raw:
        return ""
    norm = raw.strip().replace("\\", "/").lstrip("/")
    return norm


def is_pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        from ctypes import wintypes

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        STILL_ACTIVE = 259
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        kernel32.GetExitCodeProcess.restype = wintypes.BOOL
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL

        handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
        if not handle:
            err = ctypes.get_last_error()
            return err == 5  # ERROR_ACCESS_DENIED => alive
        try:
            exit_code = wintypes.DWORD()
            if kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                return exit_code.value == STILL_ACTIVE
            return False
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except PermissionError:
        return True
    except OSError:
        return False


def acquire_lock(lock_path: Path) -> None:
    deadline = time.monotonic() + LOCK_TIMEOUT_SEC
    while True:
        try:
            fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            try:
                payload = f"{os.getpid()} {int(time.time() * 1000)}".encode("utf-8")
                os.write(fd, payload)
            finally:
                os.close(fd)
            return
        except FileExistsError:
            try:
                st = lock_path.stat()
                age = time.time() - st.st_mtime
                stale = age > LOCK_STALE_SEC
                if not stale and age > LOCK_DEAD_PID_GRACE_SEC:
                    try:
                        txt = lock_path.read_text(encoding="utf-8", errors="ignore").strip()
                        pid = int((txt.split() or ["0"])[0])
                        if pid > 0 and not is_pid_alive(pid):
                            stale = True
                    except (OSError, ValueError):
                        pass
                if stale:
                    try:
                        lock_path.unlink()
                    except FileNotFoundError:
                        pass
                    continue
            except FileNotFoundError:
                continue
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Timeout ({LOCK_TIMEOUT_SEC}s) waiting for lock: {lock_path}")
            time.sleep(0.02)
        except PermissionError:
            if time.monotonic() >= deadline:
                raise TimeoutError(f"PermissionError waiting for lock: {lock_path}")
            time.sleep(0.02)


def release_lock(lock_path: Path) -> None:
    for attempt in range(12):
        try:
            lock_path.unlink()
            return
        except FileNotFoundError:
            return
        except PermissionError:
            if attempt == 11:
                raise
            time.sleep(min(0.05, 0.01 * (attempt + 1)))


def write_json_atomic(target: Path, data: dict[str, Any]) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    tmp_dir = Path(tempfile.gettempdir())

    def _write_and_replace(directory: Path) -> None:
        tmp_path = directory / f".sf_{target.name}.{os.getpid()}.{int(time.time() * 1000)}.tmp"
        try:
            with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
                fh.flush()
                os.fsync(fh.fileno())
            for attempt in range(15):
                try:
                    os.replace(tmp_path, target)
                    return
                except PermissionError:
                    if attempt == 14:
                        raise
                    time.sleep(min(0.1, 0.015 + attempt * 0.006))
        except Exception:
            try:
                tmp_path.unlink()
            except OSError:
                pass
            raise

    try:
        _write_and_replace(tmp_dir)
    except OSError as exc:
        if exc.errno != 18:  # EXDEV
            raise
        _write_and_replace(target.parent)


def read_store(target: Path) -> dict[str, Any]:
    if not target.exists():
        return {"version": 1, "watchers": {}}
    raw = target.read_text(encoding="utf-8")
    parsed = json.loads(raw)
    if not isinstance(parsed, dict) or not isinstance(parsed.get("watchers"), dict):
        raise ValueError(f"Invalid watchers registry structure in {target}")
    return {"version": int(parsed.get("version", 1)), "watchers": dict(parsed["watchers"])}


def resolve_vault_root(explicit_vault: str | None) -> Path:
    if explicit_vault:
        p = Path(explicit_vault).expanduser().resolve()
        if not p.is_dir():
            raise FileNotFoundError(f"Vault directory not found: {p}")
        return p
    env_vault = os.environ.get("SLIDEFLOW_VAULT_PATH", "").strip()
    if env_vault:
        p = Path(env_vault).expanduser().resolve()
        if p.is_dir():
            return p
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if (parent / ".obsidian").is_dir():
            return parent
    cwd = Path.cwd().resolve()
    for parent in [cwd, *cwd.parents]:
        if (parent / ".obsidian").is_dir():
            return parent
    raise FileNotFoundError(
        "Unable to locate Obsidian vault root (no .obsidian folder found). Pass --vault <path>."
    )


def find_existing_key(watchers: dict[str, Any], raw_key: str | None, note_path: str | None) -> str | None:
    norm_note = normalize_note_path(note_path).lower()
    if norm_note:
        for k, entry in watchers.items():
            if isinstance(entry, dict) and normalize_note_path(entry.get("notePath")).lower() == norm_note:
                return k
    norm_key = normalize_key(raw_key or "")
    if norm_key and norm_key in watchers:
        return norm_key
    if raw_key:
        raw_low = raw_key.strip().lower()
        for k, entry in watchers.items():
            if k.lower() == raw_low:
                return k
            if isinstance(entry, dict):
                if (entry.get("label") or "").strip().lower() == raw_low:
                    return k
                if normalize_note_path(entry.get("notePath")).lower() == normalize_note_path(raw_key).lower():
                    return k
    return None


def parse_bool(raw: str) -> bool:
    low = raw.strip().lower()
    if low in ("1", "true", "yes", "on"):
        return True
    if low in ("0", "false", "no", "off"):
        return False
    raise argparse.ArgumentTypeError(f"Invalid boolean value: {raw}")


def run_with_lock(vault: Path, fn):
    lock_path = Path(tempfile.gettempdir()) / LOCK_NAME
    target = vault / WATCHERS_REL_PATH
    acquire_lock(lock_path)
    try:
        return fn(target)
    finally:
        release_lock(lock_path)


def cmd_upsert(args: argparse.Namespace, vault: Path) -> None:
    if args.script_file and args.script_code:
        raise ValueError("Pass only one of --script-file, --script-code, or --external-script.")
    if args.external_script and (args.script_file or args.script_code):
        raise ValueError("Pass only one of --script-file, --script-code, or --external-script.")
    if args.handoff and args.handoff_file:
        raise ValueError("Pass only one of --handoff or --handoff-file.")

    note_path = normalize_note_path(args.note)
    derived_key = normalize_key(args.key or Path(note_path).stem or args.label or "")
    if not derived_key:
        raise ValueError("Provide at least --key, --note, or --label.")

    script_content: str | None = None
    external_script_path: str | None = None
    if args.script_file:
        sf = Path(args.script_file).expanduser().resolve()
        if not sf.is_file():
            raise FileNotFoundError(f"Script file not found: {sf}")
        script_content = sf.read_text(encoding="utf-8")
    elif args.script_code is not None:
        script_content = args.script_code
    elif args.external_script is not None:
        external_script_path = args.external_script.strip()

    handoff_message: str | None = None
    if args.handoff_file:
        hf = Path(args.handoff_file).expanduser().resolve()
        if not hf.is_file():
            raise FileNotFoundError(f"Handoff file not found: {hf}")
        handoff_message = hf.read_text(encoding="utf-8").strip()
    elif args.handoff is not None:
        handoff_message = args.handoff.strip()

    parsed_args: list[str] | None = None
    if args.args_json is not None:
        loaded = json.loads(args.args_json)
        if not isinstance(loaded, list) or not all(isinstance(x, str) for x in loaded):
            raise ValueError("--args-json must be a JSON array of strings.")
        parsed_args = loaded

    host = socket.gethostname()
    parsed_frontmatter: dict[str, Any] | None = None
    if script_content is not None:
        parsed_frontmatter = parse_script_frontmatter(script_content, current_host=host)

    explicit_interval_set = args.interval_min is not None
    explicit_interval_val: int | None = None
    if explicit_interval_set:
        explicit_interval_val = parse_interval_minutes(args.interval_min)

    explicit_target_hosts: list[str] | None = None
    if args.target_host is not None:
        explicit_target_hosts = normalize_host_list(args.target_host, current_host=host)

    explicit_exclude_hosts: list[str] | None = None
    if args.exclude_host is not None:
        explicit_exclude_hosts = normalize_host_list(args.exclude_host, current_host=host)

    def _mutate(target: Path) -> dict[str, Any]:
        store = read_store(target)
        watchers = store["watchers"]
        existing_key = find_existing_key(watchers, args.key or derived_key, note_path)
        canonical_key = existing_key or derived_key
        prev = watchers.get(canonical_key) if existing_key else None

        if prev is None and script_content is None and not external_script_path:
            raise ValueError(
                "Creating a new watcher requires --script-file, --script-code, or --external-script."
            )

        now = dt.datetime.now(dt.timezone.utc)
        now_iso = now.isoformat().replace("+00:00", "Z")

        entry: dict[str, Any] = dict(prev) if isinstance(prev, dict) else {}
        entry["key"] = canonical_key
        entry["label"] = (args.label or entry.get("label") or (Path(note_path).stem if note_path else canonical_key)).strip()
        if note_path:
            entry["notePath"] = note_path
        elif "notePath" not in entry:
            entry["notePath"] = ""

        entry["enabled"] = args.enabled if args.enabled is not None else entry.get("enabled", True)
        entry["runtime"] = args.runtime or entry.get("runtime") or "python"
        if entry["runtime"] not in VALID_RUNTIMES:
            raise ValueError(f"Unsupported runtime '{entry['runtime']}'. Use one of {VALID_RUNTIMES}.")

        if script_content is not None:
            entry["scriptContent"] = script_content
            entry["scriptPath"] = ""
        elif external_script_path is not None:
            entry["scriptPath"] = external_script_path
            entry["scriptContent"] = ""

        if parsed_args is not None:
            entry["args"] = parsed_args
        elif "args" not in entry:
            entry["args"] = []

        if args.cwd is not None:
            entry["cwd"] = args.cwd.strip()
        elif "cwd" not in entry:
            entry["cwd"] = ""

        if handoff_message is not None:
            entry["handoffMessage"] = handoff_message
        elif "handoffMessage" not in entry:
            entry["handoffMessage"] = ""

        if args.model is not None:
            entry["model"] = args.model.strip()
        elif "model" not in entry:
            entry["model"] = ""

        # Check interval override (default: None -> inherits SlideFlow 15-min default)
        if explicit_interval_set:
            entry["checkIntervalMin"] = explicit_interval_val
        elif parsed_frontmatter is not None:
            entry["checkIntervalMin"] = parsed_frontmatter["intervalMin"]
        elif "checkIntervalMin" not in entry:
            entry["checkIntervalMin"] = None

        # Host targeting (cross-PC tasks: --target-host / --exclude-host self or script frontmatter)
        if explicit_target_hosts is not None:
            entry["targetHosts"] = explicit_target_hosts
        elif parsed_frontmatter is not None and parsed_frontmatter["targetHosts"] is not None:
            entry["targetHosts"] = parsed_frontmatter["targetHosts"]
        elif "targetHosts" not in entry:
            entry["targetHosts"] = []

        if explicit_exclude_hosts is not None:
            entry["excludeHosts"] = explicit_exclude_hosts
        elif parsed_frontmatter is not None and parsed_frontmatter["excludeHosts"] is not None:
            entry["excludeHosts"] = parsed_frontmatter["excludeHosts"]
        elif "excludeHosts" not in entry:
            entry["excludeHosts"] = []

        # Same-conversation reuse preference (default True unless overridden by CLI or frontmatter)
        if args.reuse_conversation is not None:
            entry["reuseConversation"] = bool(args.reuse_conversation)
        elif parsed_frontmatter is not None and parsed_frontmatter["reuseConversation"] is not None:
            entry["reuseConversation"] = bool(parsed_frontmatter["reuseConversation"])

        if args.reset_conversation:
            by_host = entry.get("conversationsByHost")
            if isinstance(by_host, dict):
                by_host.pop(host, None)
                entry["conversationsByHost"] = by_host
            entry["lastConversationRotatedReason"] = "réinitialisé manuellement (--reset-conversation)"

        if args.timeout_sec is not None:
            if args.timeout_sec < 5 or args.timeout_sec > 600:
                raise ValueError("--timeout-sec must be between 5 and 600.")
            entry["timeoutSec"] = int(args.timeout_sec)

        # Safety wake deadline (prevents a buggy silent script from sleeping forever)
        if args.safety_at is not None:
            val = args.safety_at.strip()
            if val == "" or val.lower() == "none":
                entry["safetyWakeAt"] = None
                entry["safetyMaxSilenceMinutes"] = None
            else:
                parsed_dt = dt.datetime.fromisoformat(val.replace("Z", "+00:00"))
                if parsed_dt.tzinfo is None:
                    parsed_dt = parsed_dt.astimezone()
                parsed_utc = parsed_dt.astimezone(dt.timezone.utc)
                if parsed_utc <= now:
                    raise ValueError(
                        f"--safety-at must be in the future (got {parsed_utc.isoformat()}, now is {now_iso})."
                    )
                entry["safetyWakeAt"] = parsed_utc.isoformat().replace("+00:00", "Z")
                # One-shot explicit deadline: do not turn a close one-off timestamp into a short recurring loop
                entry["safetyMaxSilenceMinutes"] = None
        elif args.safety_hours is not None:
            if args.safety_hours <= 0:
                entry["safetyWakeAt"] = None
                entry["safetyMaxSilenceMinutes"] = None
            else:
                if args.safety_hours < 0.25:
                    raise ValueError("--safety-hours must be >= 0.25 (15 min) or <= 0 to disable.")
                mins = int(round(args.safety_hours * 60.0))
                entry["safetyMaxSilenceMinutes"] = mins
                entry["safetyWakeAt"] = (now + dt.timedelta(minutes=mins)).isoformat().replace("+00:00", "Z")
        elif prev is None:
            # Default 24h circadian safety horizon if omitted on initial creation
            entry["safetyMaxSilenceMinutes"] = 1440
            entry["safetyWakeAt"] = (now + dt.timedelta(hours=24)).isoformat().replace("+00:00", "Z")
        elif entry.get("safetyMaxSilenceMinutes"):
            # Refresh rolling safety window whenever an agent updates its watcher
            mins = int(entry["safetyMaxSilenceMinutes"])
            entry["safetyWakeAt"] = (now + dt.timedelta(minutes=mins)).isoformat().replace("+00:00", "Z")

        entry.setdefault("createdAt", now_iso)
        entry["updatedAt"] = now_iso
        entry["updatedByHost"] = host
        # Preserve activeRun so an agent updating its own watcher never unlocks anti-reentrancy early!
        entry.setdefault("activeRun", None)

        watchers[canonical_key] = entry
        write_json_atomic(target, store)
        return {
            "action": "updated" if prev is not None else "created",
            "key": canonical_key,
            "deduplicatedFrom": derived_key if existing_key and existing_key != derived_key else None,
            "watcher": entry,
        }

    result = run_with_lock(vault, _mutate)
    print(json.dumps(result, indent=2, ensure_ascii=False))


def cmd_list(args: argparse.Namespace, vault: Path) -> None:
    target = vault / WATCHERS_REL_PATH
    store = read_store(target)
    if args.json:
        print(json.dumps(store, indent=2, ensure_ascii=False))
        return
    watchers = store["watchers"]
    if not watchers:
        print("No SlideFlow script watchers registered.")
        return
    current_host = socket.gethostname()
    for key, w in watchers.items():
        state = "ENABLED" if w.get("enabled", True) else "PAUSED"
        run = w.get("activeRun")
        run_txt = f" | ACTIVE on {run.get('host')} ({run.get('jobId')})" if isinstance(run, dict) else ""
        iv = w.get("checkIntervalMin")
        iv_txt = f"{iv}m(custom)" if iv else f"{DEFAULT_POLL_INTERVAL_MIN}m(default)"
        hosts_parts: list[str] = []
        if w.get("targetHosts"):
            hosts_parts.append("only=" + ",".join(w["targetHosts"]))
        if w.get("excludeHosts"):
            hosts_parts.append("exclude=" + ",".join(w["excludeHosts"]))
        hosts_txt = f" | hosts={';'.join(hosts_parts)}" if hosts_parts else ""
        by_host = w.get("conversationsByHost") if isinstance(w.get("conversationsByHost"), dict) else {}
        host_conv = by_host.get(current_host) if isinstance(by_host.get(current_host), dict) else None
        if w.get("reuseConversation") is False:
            conv_txt = " | reuse=off"
        elif host_conv and host_conv.get("conversationId"):
            cid_short = str(host_conv["conversationId"])[:8]
            w_cnt = int(host_conv.get("wakeCount") or 1)
            conv_txt = f" | conv={cid_short}(#{w_cnt})"
        else:
            conv_txt = ""
        print(
            f"- {key} [{state}] ({w.get('label', key)}) | runtime={w.get('runtime')} | "
            f"interval={iv_txt}{hosts_txt}{conv_txt} | lastExit={w.get('lastCheckExitCode')} | safety={w.get('safetyWakeAt')}{run_txt}"
        )


def cmd_get(args: argparse.Namespace, vault: Path) -> None:
    target = vault / WATCHERS_REL_PATH
    store = read_store(target)
    key = find_existing_key(store["watchers"], args.target, args.target)
    if not key:
        raise KeyError(f"Watcher not found: {args.target}")
    print(json.dumps(store["watchers"][key], indent=2, ensure_ascii=False))


def cmd_set_enabled(args: argparse.Namespace, vault: Path, enabled: bool) -> None:
    def _mutate(target: Path) -> dict[str, Any]:
        store = read_store(target)
        key = find_existing_key(store["watchers"], args.target, args.target)
        if not key:
            raise KeyError(f"Watcher not found: {args.target}")
        store["watchers"][key]["enabled"] = enabled
        store["watchers"][key]["updatedAt"] = utc_now_iso()
        store["watchers"][key]["updatedByHost"] = socket.gethostname()
        write_json_atomic(target, store)
        return {"key": key, "enabled": enabled}

    print(json.dumps(run_with_lock(vault, _mutate), indent=2, ensure_ascii=False))


def cmd_remove(args: argparse.Namespace, vault: Path) -> None:
    def _mutate(target: Path) -> dict[str, Any]:
        store = read_store(target)
        key = find_existing_key(store["watchers"], args.target, args.target)
        if not key:
            raise KeyError(f"Watcher not found: {args.target}")
        removed = store["watchers"].pop(key)
        write_json_atomic(target, store)
        return {"removed": key, "label": removed.get("label")}

    print(json.dumps(run_with_lock(vault, _mutate), indent=2, ensure_ascii=False))


def cmd_unlock(args: argparse.Namespace, vault: Path) -> None:
    def _mutate(target: Path) -> dict[str, Any]:
        store = read_store(target)
        key = find_existing_key(store["watchers"], args.target, args.target)
        if not key:
            raise KeyError(f"Watcher not found: {args.target}")
        prev = store["watchers"][key].get("activeRun")
        store["watchers"][key]["activeRun"] = None
        write_json_atomic(target, store)
        return {"unlocked": key, "previousActiveRun": prev}

    print(json.dumps(run_with_lock(vault, _mutate), indent=2, ensure_ascii=False))


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description=f"SlideFlow Script Watcher CLI v{VERSION} (agnostic per-project wake-ups)"
    )
    parser.add_argument("--vault", default=None, help="Obsidian vault root path (auto-detected if omitted)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_up = sub.add_parser("upsert", help="Create or update the single watcher for a project/note")
    p_up.add_argument("--key", default=None, help="Canonical project/watcher key (slugified)")
    p_up.add_argument("--label", default=None, help="Human-readable project/watcher title")
    p_up.add_argument("--note", default=None, help="Optional vault-relative note path (enforces 1 watcher per note)")
    p_up.add_argument("--runtime", choices=VALID_RUNTIMES, default=None, help="Script runtime (default: python)")
    p_up.add_argument("--script-file", default=None, help="Read & embed script source from file (synced multi-PC)")
    p_up.add_argument("--script-code", default=None, help="Inline script source to embed (synced multi-PC)")
    p_up.add_argument("--external-script", default=None, help="Portable external script path (~ / {{VAULT}})")
    p_up.add_argument("--args-json", default=None, help="Optional JSON array of CLI arguments")
    p_up.add_argument("--cwd", default=None, help="Optional working directory (~ / {{VAULT}}, default vault)")
    p_up.add_argument("--handoff", default=None, help="Handoff instructions for the next woken /one-shot agent")
    p_up.add_argument("--handoff-file", default=None, help="Read handoff instructions from a UTF-8 file")
    p_up.add_argument("--safety-hours", type=float, default=None, help="Safety wake horizon in hours (<=0 disables)")
    p_up.add_argument("--safety-at", default=None, help="Explicit ISO timestamp for safety wake ('none' disables)")
    p_up.add_argument(
        "--interval-min",
        default=None,
        help="Optional check interval override (1-1440 min, e.g. 5m, 1h, or 'default'/'0' to reset). RECOMMENDATION: keep the 15m default unless truly needed; can also be declared in script frontmatter (# --- / # interval_min: <N> / # ---).",
    )
    p_up.add_argument(
        "--target-host",
        action="append",
        default=None,
        help="Restrict watcher to specific PC hostname/username (repeatable; 'none' clears).",
    )
    p_up.add_argument(
        "--exclude-host",
        action="append",
        default=None,
        help="Skip watcher on specific PC hostname/username (repeatable; use 'self' for this PC to target the OTHER PC; 'none' clears).",
    )
    p_up.add_argument("--model", default=None, help="Optional Antigravity model override")
    p_up.add_argument(
        "--reuse-conversation",
        type=parse_bool,
        default=None,
        help="Reuse the same conversation on this PC by default (true/false; default true, auto-rotates when too long).",
    )
    p_up.add_argument(
        "--reset-conversation",
        action="store_true",
        help="Clear the saved conversation ID for this PC so the next wake starts a fresh thread.",
    )
    p_up.add_argument("--timeout-sec", type=int, default=None, help="Script execution timeout in seconds (5-600)")
    p_up.add_argument("--enabled", type=parse_bool, default=None, help="Enable or pause watcher (true/false)")

    p_ls = sub.add_parser("list", help="List registered watchers")
    p_ls.add_argument("--json", action="store_true", help="Output raw JSON")

    p_get = sub.add_parser("get", help="Show details of one watcher")
    p_get.add_argument("target", help="Watcher key, label, or notePath")

    p_pause = sub.add_parser("pause", help="Pause a watcher")
    p_pause.add_argument("target", help="Watcher key, label, or notePath")

    p_resume = sub.add_parser("resume", help="Resume a paused watcher")
    p_resume.add_argument("target", help="Watcher key, label, or notePath")

    p_rm = sub.add_parser("remove", help="Remove a watcher")
    p_rm.add_argument("target", help="Watcher key, label, or notePath")

    p_ul = sub.add_parser("unlock", help="Clear a stale activeRun lock on a watcher")
    p_ul.add_argument("target", help="Watcher key, label, or notePath")

    args = parser.parse_args()
    vault = resolve_vault_root(args.vault)

    if args.command == "upsert":
        cmd_upsert(args, vault)
    elif args.command == "list":
        cmd_list(args, vault)
    elif args.command == "get":
        cmd_get(args, vault)
    elif args.command == "pause":
        cmd_set_enabled(args, vault, False)
    elif args.command == "resume":
        cmd_set_enabled(args, vault, True)
    elif args.command == "remove":
        cmd_remove(args, vault)
    elif args.command == "unlock":
        cmd_unlock(args, vault)
    return 0


if __name__ == "__main__":
    sys.exit(main())
