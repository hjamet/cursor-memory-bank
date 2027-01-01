#!/usr/bin/env python3
"""
unread_baseline_hook.py — Capture automatique zéro-outil des baselines pré-édition
dans `_agents/unread_baselines.json` pour SlideFlow (Antigravity + Claude Code).

Invariants (Solution B Dirty-Only + Rasoir d'Ockham) :
- Zéro appel d'outil manuel requis par les agents : fonctionne de façon transparente
  sur PreToolUse / PostToolUse (Antigravity `_agents/hooks.json` + `~/.gemini/config/hooks.json`
  et Claude Code `~/.claude/settings.json`).
- Zéro daemon permanent, zéro cache fantôme, zéro faux positif sur les éditions d'Henri
  dans Obsidian (PC 1, PC 2 ou mobile), 100 % fonctionnel même Obsidian fermé & Multi-PC.
- PreToolUse : avant toute écriture/édition (`edit_file`, `write_file`, `Edit`, `Write`,
  ou `run_command` ciblant un `.md` du coffre), capture l'état exact sur disque (ou `""`
  pour une nouvelle note) uniquement si la note n'est pas déjà sale (préserve le diff
  cumulatif et `seenSlides`).
- PostToolUse : purge immédiatement l'entrée (0 octet) si le fichier final (hors frontmatter)
  est identique à la baseline (ex. édition uniquement du frontmatter YAML, no-op ou échec
  d'édition sur une note propre).
- Verrouillage inter-processus dans `%TEMP%` (zéro fichier temporaire dans le coffre sync).
"""

from __future__ import annotations

import errno
import hashlib
import importlib.util
import json
import os
import re
import sys
import tempfile
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

BASELINES_REL_PATH = "_agents/unread_baselines.json"
EXCLUDED_PREFIXES = (
    "_agents/",
    ".obsidian/",
    ".git/",
    ".trash/",
    "templates/",
    ".pytest_cache/",
    ".playwright-mcp/",
    "virtual:",
    "scratch:",
    "~/",
)
EXCLUDED_EXACT_LOWER = {
    "🎯 projets.md",
}

FILE_EDIT_TOOLS = {
    "edit_file",
    "write_file",
    "replace_file_content",
    "multi_replace_file_content",
    "write_to_file",
    "edit",
    "write",
    "multiedit",
}

SHELL_TOOLS = {
    "run_command",
    "bash",
}

SELF_MANAGED_SCRIPTS = (
    "project_memory_cli.py",
    "unread_baseline_hook.py",
    "oral_positive_diffs.py",
    "latex_to_markdown.py",
    "pdf_to_markdown.py",
)

PATH_ARG_KEYS = (
    "Path",
    "TargetFile",
    "AbsolutePath",
    "path",
    "file_path",
    "target_file",
)

MD_PATH_REGEX = re.compile(
    r"""(?:"([^"\r\n]+?\.(?:md|pdf))"|'([^'\r\n]+?\.(?:md|pdf))'|([^\s"'`<>|;&()]+\.(?:md|pdf)))""",
    re.IGNORECASE,
)

UNVALIDATED_HEADING_RE = re.compile(
    r"\[(?:À\s+VALIDER|A\s+VALIDER|RECONÇUE\s*/\s*DURCIE|RECONCUE\s*/\s*DURCIE|À\s+RELIRE|A\s+RELIRE|TO\s+VALIDATE|PENDING\s+REVIEW)\]",
    re.IGNORECASE,
)
HEADING_LINE_RE = re.compile(r"^(#{1,6})\s+(.+)$")
FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def strip_unvalidated_sections(text: str) -> str:
    """
    Removes any Markdown heading section whose title carries an explicit unvalidated
    review tag (`[À VALIDER]`, `[RECONÇUE / DURCIE]`, etc.), along with its body and
    nested sub-headings, so unvalidated items are NEVER baked into a freshly captured
    SlideFlow baseline and always appear as positive `<ins>` diffs until Henri validates them.
    """
    if not text or not UNVALIDATED_HEADING_RE.search(text):
        return text

    lines = text.replace("\r\n", "\n").split("\n")
    out: List[str] = []
    skip_level: Optional[int] = None
    in_fence_char = ""
    in_fence_len = 0

    for line in lines:
        if not in_fence_char:
            m_open = FENCE_OPEN_RE.match(line)
            if m_open and not (m_open.group(1)[0] == "`" and "`" in m_open.group(2)):
                in_fence_char = m_open.group(1)[0]
                in_fence_len = len(m_open.group(1))
                if skip_level is None:
                    out.append(line)
                continue
        else:
            if re.match(rf"^ {{0,3}}{re.escape(in_fence_char)}{{{in_fence_len},}}[ \t]*$", line):
                in_fence_char = ""
                in_fence_len = 0
            if skip_level is None:
                out.append(line)
            continue

        m_head = HEADING_LINE_RE.match(line)
        if m_head:
            lvl = len(m_head.group(1))
            title = m_head.group(2)
            if skip_level is not None and lvl <= skip_level:
                skip_level = None
            if skip_level is None:
                if UNVALIDATED_HEADING_RE.search(title):
                    skip_level = lvl
                    continue
                out.append(line)
            continue

        if skip_level is None:
            out.append(line)

    return "\n".join(out)


def get_vault_root() -> Path:
    env_dir = os.environ.get("VOICENOTES_DIR")
    if env_dir:
        return Path(env_dir).resolve()
    # Script lives at <VaultRoot>/_agents/scripts-for-skills/unread_baseline_hook.py
    script_based = Path(__file__).resolve().parents[2]
    if (script_based / "_agents").is_dir():
        return script_based
    return (Path.home() / "Documents" / "VoiceNotes").resolve()


def strip_frontmatter(text: str) -> str:
    return re.sub(r"\A---\r?\n[\s\S]*?\r?\n---\r?\n*", "", text.lstrip())


def is_trackable_rel_path(rel_path: str) -> bool:
    if not rel_path:
        return False
    norm = rel_path.replace("\\", "/").lstrip("/")
    lower = norm.lower()
    if not (lower.endswith(".md") or lower.endswith(".pdf")):
        return False
    if Path(norm).is_absolute() or ":" in norm:
        return False
    if lower in EXCLUDED_EXACT_LOWER:
        return False
    basename = norm.rsplit("/", 1)[-1]
    if basename.startswith("🤖"):
        return False
    for pref in EXCLUDED_PREFIXES:
        if lower.startswith(pref):
            return False
    return True


def _get_slideflow_pdf_cache_dir() -> Path:
    if sys.platform == "win32":
        local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return (Path(local_app) / "SlideFlow" / "pdf_cache").resolve()
    xdg = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return (Path(xdg) / "slideflow-pdf").resolve()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_pdf_markdown_for_baseline(abs_path: Path, vault_root: Path) -> Tuple[Optional[str], Optional[str]]:
    """
    Returns `(markdown, sha256)` for a vault PDF using SlideFlow's shared off-vault conversion
    cache (`conversions/<sha256>.json`), invoking `.obsidian/plugins/slideflow/pdf_to_markdown.py`
    in-process on cache miss so PDF diffs work automatically across agents & PCs.
    """
    if not abs_path.is_file():
        return None, None
    sha = _sha256_file(abs_path)
    cache_dir = _get_slideflow_pdf_cache_dir()
    conv_dir = cache_dir / "conversions"
    assets_dir = cache_dir / "assets"
    conv_path = conv_dir / f"{sha}.json"

    converter_script = (vault_root / ".obsidian" / "plugins" / "slideflow" / "pdf_to_markdown.py").resolve()
    expected_ver: Optional[str] = None
    if converter_script.is_file():
        try:
            head = converter_script.read_text(encoding="utf-8", errors="ignore")[:256]
            m_ver = re.search(r"SLIDEFLOW_PDF_CONVERTER_VERSION=([^\r\n]+)", head)
            if m_ver:
                expected_ver = m_ver.group(1).strip()
        except OSError:
            pass

    if conv_path.is_file():
        try:
            cached = json.loads(conv_path.read_text(encoding="utf-8"))
            if (
                isinstance(cached, dict)
                and isinstance(cached.get("markdown"), str)
                and (not expected_ver or cached.get("version") == expected_ver)
            ):
                return cached["markdown"], sha
        except (OSError, json.JSONDecodeError):
            pass

    if not converter_script.is_file():
        return None, sha

    spec = importlib.util.spec_from_file_location("_sf_pdf_to_markdown", str(converter_script))
    if spec is None or spec.loader is None:
        return None, sha
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res = mod.convert_pdf_to_markdown(abs_path, assets_dir)
    md = res.get("markdown") if isinstance(res, dict) else None
    if not isinstance(md, str):
        return None, sha

    # Populate shared SlideFlow cache atomically so opening in SlideFlow is instant
    record = {
        "version": res.get("version", ""),
        "sha256": sha,
        "title": res.get("title", abs_path.stem),
        "pageCount": res.get("pageCount", 1),
        "markdown": md,
        "linePages": res.get("linePages", []),
        "assets": res.get("assets", []),
    }
    try:
        conv_dir.mkdir(parents=True, exist_ok=True)
        tmp_conv = Path(tempfile.gettempdir()) / f".sf_pdf_conv_{sha[:12]}_{os.getpid()}_{time.time_ns()}.tmp"
        _write_and_fsync_temp(tmp_conv, json.dumps(record, ensure_ascii=False))
        try:
            _replace_with_windows_retry(tmp_conv, conv_path)
        except OSError:
            tmp_conv.unlink(missing_ok=True)
    except OSError:
        pass
    return md, sha


def resolve_trackable_target(
    raw_path: str, vault_root: Path, cwd: Optional[str] = None
) -> Optional[Tuple[str, Path]]:
    if not raw_path or not isinstance(raw_path, str):
        return None
    cleaned = raw_path.strip().strip('"').strip("'")
    if not cleaned or cleaned.startswith(("virtual:", "scratch:", "http://", "https://")):
        return None

    try:
        if cleaned.startswith("~/") or cleaned == "~":
            cand = Path(cleaned).expanduser()
        else:
            cand = Path(cleaned)
            if not cand.is_absolute():
                base = Path(cwd) if cwd else vault_root
                cand_cwd = base / cand
                if cand_cwd.exists() or str(base).lower().startswith(str(vault_root).lower()):
                    cand = cand_cwd
                else:
                    cand = vault_root / cand
        resolved = cand.resolve()
    except OSError:
        return None

    try:
        rel_posix = resolved.relative_to(vault_root).as_posix()
    except ValueError:
        res_posix = resolved.as_posix()
        vr_posix = vault_root.as_posix()
        if res_posix.lower().startswith(vr_posix.lower() + "/"):
            rel_posix = res_posix[len(vr_posix) + 1 :]
        else:
            return None

    if not is_trackable_rel_path(rel_posix):
        return None
    return rel_posix, resolved


def _is_pid_alive(pid: int) -> bool:
    """
    Safe cross-platform PID liveness probe.
    On Windows, NEVER call `os.kill(pid, 0)` (0 == CTRL_C_EVENT, which sends Ctrl+C
    to the console process group!). Use Win32 OpenProcess + GetExitCodeProcess instead.
    """
    if pid <= 0:
        return False
    if sys.platform == "win32":
        import ctypes

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        STILL_ACTIVE = 259
        ERROR_ACCESS_DENIED = 5
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
        if not handle:
            return ctypes.get_last_error() == ERROR_ACCESS_DENIED
        try:
            exit_code = ctypes.c_ulong(0)
            if not kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                return True
            return exit_code.value == STILL_ACTIVE
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except PermissionError:
        return True
    except OSError:
        return False


def _try_reap_stale_lock(lock_path: Path, stale_s: float) -> bool:
    try:
        st = lock_path.stat()
    except OSError:
        return True  # disappeared concurrently
    age = time.time() - st.st_mtime
    if age > stale_s:
        try:
            lock_path.unlink(missing_ok=True)
        except OSError:
            pass
        return True
    if age > 1.0:
        try:
            raw = lock_path.read_text(encoding="ascii", errors="ignore").strip()
            pid_str = raw.split()[0] if raw else ""
            if pid_str.isdigit() and not _is_pid_alive(int(pid_str)):
                lock_path.unlink(missing_ok=True)
                return True
        except OSError:
            pass
    return False


def _unlink_with_retry(path: Path, max_attempts: int = 12) -> None:
    for attempt in range(max_attempts):
        try:
            path.unlink(missing_ok=True)
            return
        except PermissionError:
            if attempt + 1 >= max_attempts:
                return
            time.sleep(min(0.05, 0.01 * (attempt + 1)))
        except OSError:
            return


@contextmanager
def baselines_lock(timeout_s: float = 15.0, stale_s: float = 20.0) -> Iterator[None]:
    """
    Shared cross-process OS lockfile in %TEMP% (`slideflow_unread_baselines.lock`),
    matching SlideFlow's TypeScript `BaselinesStore` lock path identically.
    """
    lock_path = Path(tempfile.gettempdir()) / "slideflow_unread_baselines.lock"
    deadline = time.monotonic() + timeout_s
    fd: Optional[int] = None

    while True:
        try:
            fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_RDWR)
            try:
                os.write(fd, f"{os.getpid()} {int(time.time() * 1000)}".encode("ascii"))
            finally:
                os.close(fd)
                fd = None
            break
        except (FileExistsError, PermissionError):
            if _try_reap_stale_lock(lock_path, stale_s):
                continue
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Timeout ({timeout_s}s) acquiring lock {lock_path}")
            time.sleep(0.015)

    try:
        yield
    finally:
        _unlink_with_retry(lock_path)


def load_baselines(baselines_path: Path, retries: int = 6) -> Dict[str, Any]:
    """
    Resilient atomic-compatible JSON reader for `_agents/unread_baselines.json`.
    Retries briefly on transient Windows handle contention (`PermissionError`) or
    transient empty/partial reads, then fails fast on genuine corruption.
    """
    if not baselines_path.exists():
        return {"version": 1, "notes": {}}

    last_err: Optional[Exception] = None
    for attempt in range(max(1, retries)):
        try:
            raw = baselines_path.read_text(encoding="utf-8")
            if not raw.strip():
                raise json.JSONDecodeError("Empty baselines file during concurrent write", raw, 0)
            data = json.loads(raw)
            if not isinstance(data, dict) or not isinstance(data.get("notes"), dict):
                raise ValueError(f"Format invalide dans {baselines_path}: clé 'notes' attendue.")
            data.setdefault("version", 1)
            return data
        except FileNotFoundError:
            return {"version": 1, "notes": {}}
        except (PermissionError, json.JSONDecodeError) as e:
            last_err = e
            if attempt + 1 < retries:
                time.sleep(min(0.08, 0.02 * (attempt + 1)))
                continue
            raise
    if last_err is not None:
        raise last_err
    return {"version": 1, "notes": {}}


def _write_and_fsync_temp(tmp_path: Path, payload_text: str) -> None:
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(payload_text)
        f.flush()
        os.fsync(f.fileno())


def _replace_with_windows_retry(tmp_path: Path, dst_path: Path, max_attempts: int = 15) -> None:
    for attempt in range(max_attempts):
        try:
            os.replace(tmp_path, dst_path)
            return
        except PermissionError:
            if attempt + 1 >= max_attempts:
                raise
            time.sleep(min(0.10, 0.015 * (attempt + 1)))


def save_baselines(baselines_path: Path, data: Dict[str, Any]) -> None:
    """
    Crash-safe atomic write with zero `.tmp` churn inside Obsidian Sync:
    writes + fsyncs in `%TEMP%` (same volume as vault on Windows) and atomically
    swaps via `os.replace` with Windows `PermissionError` retries; falls back to
    same-directory temp file only on cross-device `EXDEV`.
    """
    baselines_path.parent.mkdir(parents=True, exist_ok=True)
    payload_text = json.dumps(data, indent=2, ensure_ascii=False)
    nonce = f"{os.getpid()}.{time.time_ns()}.{uuid.uuid4().hex[:6]}"
    tmp_dir = Path(tempfile.gettempdir())
    tmp_path = tmp_dir / f".sf_{baselines_path.name}.{nonce}.tmp"

    try:
        _write_and_fsync_temp(tmp_path, payload_text)
        try:
            _replace_with_windows_retry(tmp_path, baselines_path)
            return
        except OSError as e:
            if e.errno != errno.EXDEV:
                raise
            # Cross-volume fallback: write temp adjacent to target and atomically replace
            tmp_path.unlink(missing_ok=True)
            tmp_path = baselines_path.with_name(f".{baselines_path.name}.{nonce}.tmp")
            _write_and_fsync_temp(tmp_path, payload_text)
            _replace_with_windows_retry(tmp_path, baselines_path)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def extract_targets_from_payload(
    payload: Dict[str, Any], vault_root: Path
) -> Tuple[str, str, List[Tuple[str, Path]], bool]:
    """
    Returns (event_name, tool_name, [(rel_path, abs_path), ...], allow_new_file).
    Supports both Antigravity (`hookEventName` + `toolCall`) and Claude Code
    (`hook_event_name` + `tool_name` + `tool_input`).
    """
    cwd = payload.get("cwd")
    if isinstance(payload.get("toolCall"), dict):
        event_name = str(payload.get("hookEventName") or "PreToolUse")
        tc = payload["toolCall"]
        tool_name = str(tc.get("name") or "")
        args = tc.get("args") if isinstance(tc.get("args"), dict) else {}
    else:
        event_name = str(payload.get("hook_event_name") or "PreToolUse")
        tool_name = str(payload.get("tool_name") or "")
        args = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}

    tool_lower = tool_name.lower()
    targets: List[Tuple[str, Path]] = []
    seen_rel: set[str] = set()

    if tool_lower in FILE_EDIT_TOOLS:
        for key in PATH_ARG_KEYS:
            val = args.get(key)
            if isinstance(val, str) and val.strip():
                resolved = resolve_trackable_target(val, vault_root, cwd)
                if resolved and resolved[0] not in seen_rel:
                    seen_rel.add(resolved[0])
                    targets.append(resolved)
        return event_name, tool_name, targets, True

    if tool_lower in SHELL_TOOLS:
        cmd = str(args.get("CommandLine") or args.get("command") or "")
        cmd_lower = cmd.lower()
        if not cmd or (".md" not in cmd_lower and ".pdf" not in cmd_lower):
            return event_name, tool_name, [], False
        if any(s in cmd_lower for s in SELF_MANAGED_SCRIPTS):
            return event_name, tool_name, [], False
        for m in MD_PATH_REGEX.finditer(cmd):
            raw_cand = m.group(1) or m.group(2) or m.group(3) or ""
            resolved = resolve_trackable_target(raw_cand, vault_root, cwd)
            if resolved and resolved[0] not in seen_rel:
                seen_rel.add(resolved[0])
                targets.append(resolved)
        return event_name, tool_name, targets, True

    return event_name, tool_name, [], False


def handle_pre_tool_use(
    vault_root: Path,
    tool_name: str,
    targets: List[Tuple[str, Path]],
    allow_new_file: bool,
) -> None:
    if not targets:
        return
    baselines_path = (vault_root / BASELINES_REL_PATH).resolve()
    now_iso = datetime.now(timezone.utc).isoformat()

    with baselines_lock():
        data = load_baselines(baselines_path)
        notes = data["notes"]
        changed = False

        for rel_path, abs_path in targets:
            if rel_path in notes:
                continue
            is_pdf = rel_path.lower().endswith(".pdf")
            pdf_sha: Optional[str] = None
            if abs_path.is_file():
                if is_pdf:
                    pdf_md, pdf_sha = _read_pdf_markdown_for_baseline(abs_path, vault_root)
                    if pdf_md is None:
                        continue
                    baseline_text = pdf_md
                else:
                    baseline_text = abs_path.read_text(encoding="utf-8", errors="replace")
            elif allow_new_file:
                baseline_text = ""
            else:
                continue

            entry_obj: Dict[str, Any] = {
                "baseline": baseline_text,
                "updatedAt": now_iso,
                "updatedBy": "agent",
                "summary": f"Auto-captured before {tool_name}",
                "seenSlides": {},
            }
            if is_pdf and pdf_sha:
                entry_obj["pdfSha256"] = pdf_sha
            notes[rel_path] = entry_obj
            changed = True

        if changed:
            save_baselines(baselines_path, data)


def handle_post_tool_use(
    vault_root: Path, targets: List[Tuple[str, Path]]
) -> None:
    if not targets:
        return
    baselines_path = (vault_root / BASELINES_REL_PATH).resolve()
    if not baselines_path.exists():
        return

    with baselines_lock():
        data = load_baselines(baselines_path)
        notes = data["notes"]
        changed = False

        for rel_path, abs_path in targets:
            entry = notes.get(rel_path)
            if not entry:
                continue
            baseline_text = entry.get("baseline", "")
            if not abs_path.is_file():
                if baseline_text == "":
                    del notes[rel_path]
                    changed = True
                continue
            is_pdf = rel_path.lower().endswith(".pdf")
            if is_pdf:
                prev_sha = entry.get("pdfSha256")
                cur_sha = _sha256_file(abs_path)
                if prev_sha and cur_sha == prev_sha:
                    del notes[rel_path]
                    changed = True
                    continue
                disk_md, _ = _read_pdf_markdown_for_baseline(abs_path, vault_root)
                if disk_md is None:
                    continue
                disk_text = disk_md
            else:
                disk_text = abs_path.read_text(encoding="utf-8", errors="replace")
            if strip_frontmatter(disk_text).strip() == strip_frontmatter(baseline_text).strip():
                del notes[rel_path]
                changed = True
                continue
            # Ensure freshly captured baselines never swallow explicit `[À VALIDER]` sections
            if not is_pdf and not entry.get("seenSlides") and entry.get("updatedBy") == "agent":
                cleaned_baseline = strip_unvalidated_sections(baseline_text)
                if cleaned_baseline != baseline_text:
                    entry["baseline"] = cleaned_baseline
                    changed = True

        if changed:
            save_baselines(baselines_path, data)


_ORAL_DIFFS_MOD_CACHE: Any = None
_ORAL_DIFFS_MOD_LOADED = False


def _load_oral_diffs_module(vault_root: Path) -> Any:
    global _ORAL_DIFFS_MOD_CACHE, _ORAL_DIFFS_MOD_LOADED
    if _ORAL_DIFFS_MOD_LOADED:
        return _ORAL_DIFFS_MOD_CACHE
    _ORAL_DIFFS_MOD_LOADED = True
    candidates = [
        Path(__file__).resolve().with_name("oral_positive_diffs.py"),
        (vault_root / ".obsidian" / "plugins" / "slideflow" / "oral_positive_diffs.py").resolve(),
    ]
    script_path = next((p for p in candidates if p.is_file()), None)
    if script_path is None:
        return None
    spec = importlib.util.spec_from_file_location("_sf_oral_positive_diffs", str(script_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Impossible de charger le module {script_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _ORAL_DIFFS_MOD_CACHE = mod
    return mod


def _sync_oral_positive_diffs(
    vault_root: Path, event_name: str, targets: List[Tuple[str, Path]]
) -> None:
    md_targets = [(rel, abs_p) for rel, abs_p in targets if rel.lower().endswith(".md")]
    if not md_targets:
        return
    oral_mod = _load_oral_diffs_module(vault_root)
    if oral_mod is None:
        return
    for rel_path, abs_path in md_targets:
        if event_name == "PreToolUse":
            oral_mod.capture_pre_edit(vault_root, rel_path, abs_path)
        elif event_name == "PostToolUse":
            oral_mod.record_post_edit(vault_root, rel_path, abs_path)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    raw_bytes = sys.stdin.buffer.read()
    raw_stdin = raw_bytes.decode("utf-8-sig", errors="replace")
    if not raw_stdin.strip():
        print(json.dumps({"decision": "allow"}))
        return 0

    payload = json.loads(raw_stdin)
    is_antigravity = isinstance(payload.get("toolCall"), dict) or "hookEventName" in payload
    vault_root = get_vault_root()
    event_name, tool_name, targets, allow_new_file = extract_targets_from_payload(
        payload, vault_root
    )

    if event_name == "PreToolUse":
        handle_pre_tool_use(vault_root, tool_name, targets, allow_new_file)
        _sync_oral_positive_diffs(vault_root, "PreToolUse", targets)
        print(json.dumps({"decision": "allow"} if is_antigravity else {}))
        return 0

    if event_name == "PostToolUse":
        handle_post_tool_use(vault_root, targets)
        _sync_oral_positive_diffs(vault_root, "PostToolUse", targets)
        print("{}")
        return 0

    print(json.dumps({"decision": "allow"} if is_antigravity else {}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
