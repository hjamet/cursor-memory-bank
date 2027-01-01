#!/usr/bin/env python3
# SLIDEFLOW_ORAL_DIFFS_VERSION=2.36.1
"""
oral_positive_diffs.py (v2.36.1) — Single source of truth for SlideFlow's
Oral Positive Diffs feed (`_agents/Oral Positive Diffs.md`), automatically mirrored to Google Drive
by Gemini Sync for voice/oral consultation.

Invariants:
- Positive diffs ONLY: added blocks and the new side of rewritten blocks (zero deletions, zero HTML tags).
- Autonomous accumulation: new diffs from any agent run are ADDED alongside previously unread notes and
  sections so Henri sees both older unread updates and brand-new changes together.
- In-place section overwrite on rewrite: because each unread note keeps its pre-edit baseline until
  explicitly marked read, rewriting an already-unread section cleanly replaces that section's diff
  without duplicating it and without disturbing any other section or note.
- Oral-only clearing/marking as read: `mark-read` clears a specific section, specific note(s), or all
  unread diffs ONLY when Henri confirms orally (or triggers a manual clear).
- Cross-process lock in %TEMP% (`slideflow_oral_diffs.lock`) + atomic fsync/replace; zero Vault churn
  when content is unchanged.
- Fail-Fast: invalid CLI arguments, corrupted state JSON, or ambiguous note targets raise explicit errors.
"""

from __future__ import annotations

import argparse
import ctypes
import difflib
import errno
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import unicodedata
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

VERSION = "2.36.1"
DEFAULT_OUTPUT_REL = "_agents/Oral Positive Diffs.md"
STATE_REL = "_agents/oral_positive_diffs_state.json"
SLIDEFLOW_DATA_REL = ".obsidian/plugins/slideflow/data.json"
ACTIVE_JOBS_REL = "_agents/slideflow_active_jobs.json"
LOCK_NAME = "slideflow_oral_diffs.lock"
PRE_CAPTURE_DIR_NAME = "slideflow_oral_pre"
# Official Google Docs hard limit: 1.02 million characters (https://support.google.com/drive/answer/37603).
# Render within 50% headroom so Drive text/plain -> Google Doc conversion never fails HTTP 400.
GOOGLE_DOCS_MAX_CHARS = 1_020_000
MAX_RENDERED_CHARS = GOOGLE_DOCS_MAX_CHARS // 2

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

HEADING_LINE_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HR_RE = re.compile(r"^ {0,3}(?:\*\s*\*\s*\*[\*\s]*|-\s*-\s*-[-\s]*|_\s*_\s*_[_\s]*)$")
LIST_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
WIKILINK_ALIAS_RE = re.compile(r"\[\[([^\]|]+)\|([^\]]+)\]\]")
WIKILINK_PLAIN_RE = re.compile(r"\[\[([^\]]+)\]\]")
HIGHLIGHT_MARK_RE = re.compile(r"==([\s\S]*?)==")
HTML_MARK_RE = re.compile(r"</?mark(?:\s[^>]*)?>", re.IGNORECASE)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def format_local_ts(iso_str: Optional[str]) -> str:
    if not iso_str:
        return "jamais"
    try:
        dt_obj = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        local_dt = dt_obj.astimezone()
        return local_dt.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return str(iso_str)[:16]


def resolve_vault_root(explicit: Optional[str] = None) -> Path:
    if explicit and explicit.strip():
        return Path(explicit.strip()).expanduser().resolve()
    env_dir = os.environ.get("SLIDEFLOW_VAULT_PATH") or os.environ.get("VOICENOTES_DIR")
    if env_dir and env_dir.strip():
        return Path(env_dir.strip()).expanduser().resolve()
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "_agents").is_dir() and (parent / ".obsidian").is_dir():
            return parent
    for parent in here.parents:
        if (parent / "_agents").is_dir():
            return parent
    raise RuntimeError("Impossible de localiser la racine du coffre Obsidian (passer --vault).")


def normalize_rel_path(rel_path: str) -> str:
    return rel_path.replace("\\", "/").lstrip("/")


def read_slideflow_oral_settings(vault_root: Path) -> Tuple[bool, str]:
    data_path = vault_root / SLIDEFLOW_DATA_REL
    if not data_path.is_file():
        return True, DEFAULT_OUTPUT_REL
    raw = data_path.read_text(encoding="utf-8").strip()
    if not raw:
        return True, DEFAULT_OUTPUT_REL
    parsed = json.loads(raw)
    if not isinstance(parsed, dict):
        raise ValueError(f"Format invalide dans {data_path}: objet JSON attendu.")
    enabled = parsed.get("oralDiffsEnabled", True) is not False
    out_raw = parsed.get("oralDiffsFilePath")
    out_rel = normalize_rel_path(out_raw.strip()) if isinstance(out_raw, str) and out_raw.strip() else DEFAULT_OUTPUT_REL
    if not out_rel.lower().endswith(".md"):
        out_rel = DEFAULT_OUTPUT_REL
    return enabled, out_rel


def is_trackable_oral_rel_path(rel_path: str, output_rel: str = DEFAULT_OUTPUT_REL) -> bool:
    if not rel_path:
        return False
    norm = normalize_rel_path(rel_path)
    lower = norm.lower()
    if not lower.endswith(".md"):
        return False
    if Path(norm).is_absolute() or ":" in norm:
        return False
    if lower == normalize_rel_path(output_rel).lower():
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


def _is_pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if sys.platform == "win32":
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
        return True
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
def oral_diffs_lock(timeout_s: float = 15.0, stale_s: float = 20.0) -> Iterator[None]:
    lock_path = Path(tempfile.gettempdir()) / LOCK_NAME
    deadline = time.monotonic() + timeout_s
    while True:
        try:
            fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_RDWR)
            try:
                os.write(fd, f"{os.getpid()} {int(time.time() * 1000)}".encode("ascii"))
            finally:
                os.close(fd)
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


def _write_and_fsync_temp(tmp_path: Path, text: str) -> None:
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())


def _replace_with_windows_retry(tmp_path: Path, dst_path: Path, max_attempts: int = 15) -> None:
    for attempt in range(max_attempts):
        try:
            os.replace(tmp_path, dst_path)
            return
        except PermissionError:
            if attempt + 1 >= max_attempts:
                raise
            time.sleep(min(0.10, 0.015 * (attempt + 1)))


def atomic_write_text_if_changed(dst_path: Path, content: str) -> bool:
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    if dst_path.is_file():
        try:
            existing = dst_path.read_text(encoding="utf-8")
            if existing == content:
                return False
        except OSError:
            pass
    nonce = f"{os.getpid()}.{time.time_ns()}.{uuid.uuid4().hex[:6]}"
    tmp_path = Path(tempfile.gettempdir()) / f".sf_oral_{dst_path.name}.{nonce}.tmp"
    try:
        _write_and_fsync_temp(tmp_path, content)
        try:
            _replace_with_windows_retry(tmp_path, dst_path)
            return True
        except OSError as exc:
            if exc.errno != errno.EXDEV:
                raise
            tmp_path.unlink(missing_ok=True)
            tmp_path = dst_path.with_name(f".{dst_path.name}.{nonce}.tmp")
            _write_and_fsync_temp(tmp_path, content)
            _replace_with_windows_retry(tmp_path, dst_path)
            return True
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def load_state_unlocked(state_path: Path, retries: int = 6) -> Dict[str, Any]:
    if not state_path.exists():
        return {"version": 1, "lastClearedAt": None, "lastUpdatedAt": None, "notes": {}}
    last_err: Optional[Exception] = None
    for attempt in range(max(1, retries)):
        try:
            raw = state_path.read_text(encoding="utf-8")
            if not raw.strip():
                raise json.JSONDecodeError("Empty oral diffs state during concurrent write", raw, 0)
            data = json.loads(raw)
            if not isinstance(data, dict) or not isinstance(data.get("notes"), dict):
                raise ValueError(f"Format invalide dans {state_path}: dict avec 'notes' attendu.")
            data.setdefault("version", 1)
            data.setdefault("lastClearedAt", None)
            data.setdefault("lastUpdatedAt", None)
            return data
        except FileNotFoundError:
            return {"version": 1, "lastClearedAt": None, "lastUpdatedAt": None, "notes": {}}
        except (PermissionError, json.JSONDecodeError) as exc:
            last_err = exc
            if attempt + 1 < retries:
                time.sleep(min(0.08, 0.02 * (attempt + 1)))
                continue
            raise
    if last_err is not None:
        raise last_err
    return {"version": 1, "lastClearedAt": None, "lastUpdatedAt": None, "notes": {}}


def save_state_unlocked(state_path: Path, data: Dict[str, Any]) -> None:
    payload = json.dumps(data, indent=2, ensure_ascii=False)
    atomic_write_text_if_changed(state_path, payload)


def strip_frontmatter(md: str) -> str:
    norm = md.replace("\r\n", "\n")
    return re.sub(r"\A---\n[\s\S]*?\n---(?:\n|$)", "", norm.lstrip("\ufeff"))


def strip_wikilinks_to_plain(text: str) -> str:
    out = WIKILINK_ALIAS_RE.sub(r"\2", text)
    out = WIKILINK_PLAIN_RE.sub(r"\1", out)
    return out


def normalize_title(title: str) -> str:
    plain = strip_wikilinks_to_plain(title)
    plain = unicodedata.normalize("NFKC", plain).lower()
    plain = re.sub(r"^[0-9.\s\-:#]+", "", plain)
    plain = re.sub(r"[^\w\s]", " ", plain, flags=re.UNICODE)
    plain = plain.replace("_", " ")
    plain = re.sub(r"\s+", " ", plain).strip()
    return plain


def strip_highlights_for_compare(text: str) -> str:
    cleaned = HIGHLIGHT_MARK_RE.sub(r"\1", text)
    cleaned = HTML_MARK_RE.sub("", cleaned)
    return re.sub(r"[ \t]+", " ", cleaned).strip()


def split_markdown_into_own_sections(md: str) -> List[Dict[str, Any]]:
    body = strip_frontmatter(md)
    lines = body.split("\n")
    slices: List[Dict[str, Any]] = []
    cur_level = 0
    cur_title = ""
    cur_heading_line = ""
    cur_lines: List[str] = []

    in_fence_char = ""
    in_fence_len = 0

    def flush() -> None:
        own_text = "\n".join(cur_lines).strip()
        if cur_level == 0 and not own_text:
            return
        slices.append({
            "level": cur_level,
            "title": cur_title,
            "displayTitle": strip_wikilinks_to_plain(cur_title).strip() if cur_title else "(Introduction)",
            "normTitle": normalize_title(cur_title) if cur_title else "__intro__",
            "headingLine": cur_heading_line,
            "bodyLines": list(cur_lines),
            "rawSection": (cur_heading_line + "\n" + "\n".join(cur_lines)).strip() if cur_heading_line else own_text,
        })

    for line in lines:
        if not in_fence_char:
            m_open = FENCE_OPEN_RE.match(line)
            if m_open and not (m_open.group(1)[0] == "`" and "`" in m_open.group(2)):
                in_fence_char = m_open.group(1)[0]
                in_fence_len = len(m_open.group(1))
                cur_lines.append(line)
                continue
        else:
            if re.match(rf"^ {{0,3}}{re.escape(in_fence_char)}{{{in_fence_len},}}[ \t]*$", line):
                in_fence_char = ""
                in_fence_len = 0
            cur_lines.append(line)
            continue

        m_head = HEADING_LINE_RE.match(line)
        if m_head:
            flush()
            cur_level = len(m_head.group(1))
            cur_title = m_head.group(2).strip()
            cur_heading_line = line
            cur_lines = []
        else:
            cur_lines.append(line)

    flush()
    return slices


def split_section_into_blocks(lines: List[str]) -> List[str]:
    blocks: List[str] = []
    buf: List[str] = []
    in_fence_char = ""
    in_fence_len = 0

    def flush_buf() -> None:
        if buf:
            blk = "\n".join(buf).strip()
            if blk and not HR_RE.match(blk):
                blocks.append(blk)
            buf.clear()

    for line in lines:
        if in_fence_char:
            buf.append(line)
            if re.match(rf"^ {{0,3}}{re.escape(in_fence_char)}{{{in_fence_len},}}[ \t]*$", line):
                in_fence_char = ""
                in_fence_len = 0
                flush_buf()
            continue

        m_open = FENCE_OPEN_RE.match(line)
        if m_open and not (m_open.group(1)[0] == "`" and "`" in m_open.group(2)):
            flush_buf()
            in_fence_char = m_open.group(1)[0]
            in_fence_len = len(m_open.group(1))
            buf.append(line)
            continue

        stripped = line.strip()
        if not stripped:
            flush_buf()
            continue

        if HR_RE.match(stripped):
            flush_buf()
            continue

        # Each list item is an atomic block (matching SlideFlow diffEngine.ts)
        if LIST_ITEM_RE.match(line):
            flush_buf()
            blocks.append(line.rstrip())
            continue

        # Table rows grouped together
        if stripped.startswith("|") and stripped.endswith("|"):
            if buf and not (buf[0].strip().startswith("|") and buf[0].strip().endswith("|")):
                flush_buf()
            buf.append(line)
            continue

        if buf and buf[0].strip().startswith("|") and buf[0].strip().endswith("|"):
            flush_buf()

        buf.append(line)

    flush_buf()
    return blocks


def _significant_words(text: str) -> set[str]:
    cleaned = re.sub(r"[^\w\s]", " ", strip_wikilinks_to_plain(text).lower(), flags=re.UNICODE)
    return {w for w in cleaned.split() if len(w) >= 4}


def _dice_similarity(a: str, b: str) -> float:
    sa = _significant_words(a)
    sb = _significant_words(b)
    if not sa or not sb:
        return 0.0
    return (2.0 * len(sa & sb)) / (len(sa) + len(sb))


def _has_positive_token_addition(old_text: str, new_text: str) -> bool:
    """
    Returns True iff new_text introduces at least one newly added or rewritten word/token
    compared to old_text (False for pure deletions of lines, clauses, or words).
    """
    o_norm = strip_highlights_for_compare(old_text)
    n_norm = strip_highlights_for_compare(new_text)
    if not n_norm or o_norm == n_norm:
        return False
    o_tokens = re.findall(r"\S+", o_norm)
    n_tokens = re.findall(r"\S+", n_norm)
    sm = difflib.SequenceMatcher(a=o_tokens, b=n_tokens, autojunk=False)
    for tag, _, _, _, _ in sm.get_opcodes():
        if tag in ("insert", "replace"):
            return True
    return False


def _extract_positive_from_replaced_block(old_block: str, new_block: str) -> Optional[str]:
    """
    Given a replace pair (old_block, new_block), filters out pure line/word deletions.
    For multi-line blocks where only some lines were added/modified, returns only the
    newly added/modified lines (or the full new block for single-line/table/code rewrites).
    """
    if not _has_positive_token_addition(old_block, new_block):
        return None
    if new_block.startswith("```") or new_block.startswith("~~~") or (
        new_block.startswith("|") and new_block.endswith("|")
    ):
        return new_block
    o_lines = old_block.splitlines()
    n_lines = new_block.splitlines()
    if len(o_lines) <= 1 and len(n_lines) <= 1:
        return new_block
    o_keys = [strip_highlights_for_compare(l) for l in o_lines]
    n_keys = [strip_highlights_for_compare(l) for l in n_lines]
    sm = difflib.SequenceMatcher(a=o_keys, b=n_keys, autojunk=False)
    kept: List[str] = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "insert":
            kept.extend(n_lines[j1:j2])
        elif tag == "replace":
            old_chunk = "\n".join(o_lines[i1:i2])
            new_chunk = "\n".join(n_lines[j1:j2])
            if _has_positive_token_addition(old_chunk, new_chunk):
                kept.extend(n_lines[j1:j2])
    out = "\n".join(kept).strip()
    return out if out else None


def extract_positive_section_diffs(baseline_md: str, current_md: str) -> List[Dict[str, Any]]:
    """
    Returns ordered list of sections with strictly POSITIVE diffs (added or rewritten blocks).
    Sections with only deletions or no content changes are excluded completely.
    """
    old_slices = split_markdown_into_own_sections(baseline_md)
    new_slices = split_markdown_into_own_sections(current_md)

    used_old: set[int] = set()
    matched_old_for_new: Dict[int, int] = {}

    # Pass 1: exact (level, normTitle) match
    for ni, ns in enumerate(new_slices):
        for oi, os_ in enumerate(old_slices):
            if oi in used_old:
                continue
            if os_["level"] == ns["level"] and os_["normTitle"] == ns["normTitle"]:
                matched_old_for_new[ni] = oi
                used_old.add(oi)
                break

    # Pass 2: exact normTitle match across heading level changes
    for ni, ns in enumerate(new_slices):
        if ni in matched_old_for_new:
            continue
        for oi, os_ in enumerate(old_slices):
            if oi in used_old:
                continue
            if os_["normTitle"] == ns["normTitle"]:
                matched_old_for_new[ni] = oi
                used_old.add(oi)
                break

    # Pass 3: best-first greedy body+title word similarity for renamed headings
    candidates: List[Tuple[float, int, int]] = []
    for ni, ns in enumerate(new_slices):
        if ni in matched_old_for_new:
            continue
        n_body = "\n".join(ns["bodyLines"])
        for oi, os_ in enumerate(old_slices):
            if oi in used_old:
                continue
            o_body = "\n".join(os_["bodyLines"])
            t_sim = _dice_similarity(os_["displayTitle"], ns["displayTitle"])
            b_sim = _dice_similarity(o_body, n_body)
            score = 0.45 * t_sim + 0.55 * b_sim if (o_body.strip() and n_body.strip()) else t_sim
            if score >= 0.48:
                candidates.append((score, ni, oi))
    candidates.sort(key=lambda x: x[0], reverse=True)
    for _, ni, oi in candidates:
        if ni in matched_old_for_new or oi in used_old:
            continue
        matched_old_for_new[ni] = oi
        used_old.add(oi)

    key_counts: Dict[str, int] = {}
    results: List[Dict[str, Any]] = []

    for ni, ns in enumerate(new_slices):
        base_key = f"h{ns['level']}:{ns['normTitle']}"
        key_counts[base_key] = key_counts.get(base_key, 0) + 1
        sec_key = base_key if key_counts[base_key] == 1 else f"{base_key}#{key_counts[base_key]}"

        new_blocks = split_section_into_blocks(ns["bodyLines"])
        oi = matched_old_for_new.get(ni)

        positive_blocks: List[str] = []
        heading_added = False

        if oi is None:
            # Brand-new section: skip bare empty-body H1/parent wrappers unless they carry a link or body
            positive_blocks = list(new_blocks)
            if not positive_blocks:
                heading_added = bool(ns["level"] >= 2 and "[[" in ns["title"])
        else:
            os_ = old_slices[oi]
            old_blocks = split_section_into_blocks(os_["bodyLines"])
            old_keys = [strip_highlights_for_compare(b) for b in old_blocks]
            new_keys = [strip_highlights_for_compare(b) for b in new_blocks]
            sm = difflib.SequenceMatcher(a=old_keys, b=new_keys, autojunk=False)
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag == "insert":
                    positive_blocks.extend(new_blocks[j1:j2])
                elif tag == "replace":
                    # Emit ONLY truly added/rewritten blocks (skip pure line/word deletions!)
                    old_sub_blocks = old_blocks[i1:i2]
                    old_sub_keys = old_keys[i1:i2]
                    for idx, blk in enumerate(new_blocks[j1:j2]):
                        n_key = new_keys[j1 + idx]
                        if idx < len(old_sub_keys):
                            if n_key == old_sub_keys[idx]:
                                continue
                            pos_part = _extract_positive_from_replaced_block(old_sub_blocks[idx], blk)
                            if pos_part:
                                positive_blocks.append(pos_part)
                        else:
                            # Extra new block in replace range: check against whole old slice to avoid pure subset
                            if _has_positive_token_addition("\n".join(old_sub_blocks), blk):
                                positive_blocks.append(blk)

            old_t_clean = strip_highlights_for_compare(os_["displayTitle"])
            new_t_clean = strip_highlights_for_compare(ns["displayTitle"])
            if new_t_clean and new_t_clean != old_t_clean and not positive_blocks and not new_blocks:
                heading_added = True

        if not positive_blocks and not heading_added:
            continue

        pos_md = "\n\n".join(positive_blocks).strip()
        if not pos_md and heading_added:
            pos_md = f"*(Nouvelle section ajoutée : {ns['displayTitle']})*"

        results.append({
            "sectionKey": sec_key,
            "level": ns["level"],
            "heading": ns["displayTitle"],
            "rawTitle": ns["title"],
            "normTitle": ns["normTitle"],
            "positiveMarkdown": pos_md,
            "order": ni,
        })

    return results


def _pre_capture_path(vault_root: Path, rel_path: str) -> Path:
    h = hashlib.sha256(f"{str(vault_root).lower()}|{normalize_rel_path(rel_path).lower()}".encode("utf-8")).hexdigest()[:24]
    return Path(tempfile.gettempdir()) / PRE_CAPTURE_DIR_NAME / f"{h}.json"


def detect_active_source(vault_root: Path) -> str:
    import socket
    host_slug = re.sub(r"[^a-z0-9_-]+", "_", (socket.gethostname() or "host").strip().lower()).strip("_") or "host"
    host_jobs_path = vault_root / f"_agents/slideflow_active_jobs.{host_slug}.json"
    jobs_path = host_jobs_path if host_jobs_path.is_file() else (vault_root / ACTIVE_JOBS_REL)
    if not jobs_path.is_file():
        return "autonomous"
    try:
        raw = jobs_path.read_text(encoding="utf-8").strip()
        if not raw:
            return "autonomous"
        data = json.loads(raw)
        jobs = data.get("jobs") if isinstance(data, dict) else None
        if not isinstance(jobs, list):
            return "autonomous"
        conv_id = (os.environ.get("ANTIGRAVITY_CONVERSATION_ID") or "").strip()
        running = [j for j in jobs if isinstance(j, dict) and j.get("status") == "running"]
        if conv_id:
            for j in running:
                if str(j.get("conversationId") or "").strip() == conv_id:
                    src = str(j.get("source") or "").strip()
                    if src:
                        return src
        sources = {str(j.get("source") or "").strip() for j in running if j.get("source")}
        if len(sources) == 1:
            return next(iter(sources))
        if "dream_inbox" in sources:
            return "dream_inbox"
        if "script_watcher" in sources:
            return "script_watcher"
    except Exception:
        pass
    return "autonomous"


def compute_diff_id(note_path: str, section_key: str, heading: str, positive_markdown: str) -> str:
    """
    Deterministic content-anchored short unique ID (`diff_<10hex>`) bound to the exact
    `(notePath, sectionKey, heading, positiveMarkdown)` tuple. Any subsequent edit to the
    section changes the ID so stale `[DIFF_VALIDATIONS]` entries never silently clear new edits.
    """
    canonical = "\x1f".join([
        normalize_rel_path(note_path).lower(),
        str(section_key or "").strip().lower(),
        str(heading or "").strip(),
        str(positive_markdown or "").replace("\r\n", "\n").strip(),
    ])
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:10]
    return f"diff_{digest}"


def _ensure_section_diff_id(note_path: str, sec: Dict[str, Any]) -> str:
    computed = compute_diff_id(
        note_path,
        str(sec.get("sectionKey") or ""),
        str(sec.get("heading") or "(Introduction)"),
        str(sec.get("positiveMarkdown") or ""),
    )
    sec["diffId"] = computed
    return computed


def _render_note_header_lines(note: Dict[str, Any], sec_list: List[Dict[str, Any]]) -> List[str]:
    n_title = note.get("noteTitle") or Path(note.get("notePath") or "").stem
    n_path = note.get("notePath") or ""
    n_upd = format_local_ts(note.get("updatedAt"))
    sources = sorted({str(s.get("source") or "autonomous") for s in sec_list})
    src_str = ", ".join(sources)
    return [
        "",
        f"## {n_title}",
        f"*Note : {n_path} · Dernière modif : {n_upd} · Origine : {src_str}*",
    ]


def _render_full_section_lines(n_path: str, sec: Dict[str, Any], max_body_chars: Optional[int] = None) -> List[str]:
    heading = str(sec.get("heading") or "(Introduction)").strip()
    pos_md = str(sec.get("positiveMarkdown") or "").strip()
    diff_id = _ensure_section_diff_id(n_path, sec)
    out = ["", f"### {heading} [ID: {diff_id}]"]
    if pos_md:
        if max_body_chars is not None and len(pos_md) > max_body_chars:
            notice = (
                f"\n\n*(… tronqué pour respecter la limite Google Docs de {GOOGLE_DOCS_MAX_CHARS:,} caractères — "
                f"lire la note complète sur Drive ; l'identifiant [ID: {diff_id}] reste valide pour [DIFF_VALIDATIONS])*"
            )
            keep = max(0, max_body_chars - len(notice))
            clipped = pos_md[:keep].rstrip()
            out.append((clipped + notice).strip())
        else:
            out.append(pos_md)
    return out


def render_oral_positive_diffs_markdown(state: Dict[str, Any]) -> str:
    notes_map: Dict[str, Any] = state.get("notes") or {}
    sorted_notes = sorted(
        notes_map.values(),
        key=lambda n: str(n.get("updatedAt") or ""),
        reverse=True,
    )
    total_notes = len(sorted_notes)
    total_sections = sum(len((n.get("sections") or {})) for n in sorted_notes)
    updated_label = format_local_ts(state.get("lastUpdatedAt") or utc_now_iso())
    cleared_label = format_local_ts(state.get("lastClearedAt"))

    header_lines: List[str] = [
        "# Diffs Positives Non Lues (Oral / Gemini)",
        "",
        (
            f"> Dernière mise à jour : {updated_label} · Dernier marquage lu : {cleared_label} · "
            f"{total_notes} note(s) · {total_sections} section(s) · "
            f"Identifiants ancrés sur le contenu (`[ID: diff_...]`) pour validation déterministe `[DIFF_VALIDATIONS]`"
        ),
        "",
    ]

    if total_notes == 0:
        header_lines.append("Aucune nouvelle diff positive non lue pour le moment.")
        header_lines.append("")
        return "\n".join(header_lines)

    sommaire_lines: List[str] = ["## Sommaire"]
    prepared_notes: List[Tuple[Dict[str, Any], List[Dict[str, Any]]]] = []
    for note in sorted_notes:
        n_path = note.get("notePath") or ""
        sec_list = sorted(
            (note.get("sections") or {}).values(),
            key=lambda s: (int(s.get("order", 0)), str(s.get("sectionKey") or "")),
        )
        for sec in sec_list:
            _ensure_section_diff_id(n_path, sec)
        prepared_notes.append((note, sec_list))
        n_title = note.get("noteTitle") or Path(n_path).stem
        n_upd = format_local_ts(note.get("updatedAt"))
        sommaire_lines.append(f"- **{n_title}** ({n_path}) — {len(sec_list)} section(s) · {n_upd}")

    sommaire_lines.extend(["", "---"])

    # Fast path: when full verbatim render fits inside MAX_RENDERED_CHARS, emit everything unmodified.
    full_body_lines: List[str] = []
    for note, sec_list in prepared_notes:
        n_path = note.get("notePath") or ""
        full_body_lines.extend(_render_note_header_lines(note, sec_list))
        for sec in sec_list:
            full_body_lines.extend(_render_full_section_lines(n_path, sec))
    full_doc = "\n".join(header_lines + sommaire_lines + full_body_lines + [""])
    if len(full_doc) <= MAX_RENDERED_CHARS:
        return full_doc

    # Budget-protected path: prioritize strictly most recent sections in full verbatim,
    # and list older deferred sections in a compact ID index so every [ID: diff_...] stays validatable.
    all_sec_records: List[Dict[str, Any]] = []
    for note, sec_list in prepared_notes:
        n_path = note.get("notePath") or ""
        n_title = note.get("noteTitle") or Path(n_path).stem
        n_upd = str(note.get("updatedAt") or "")
        note_hdr_cost = len("\n".join(_render_note_header_lines(note, sec_list))) + 1
        for sec in sec_list:
            sec_key = str(sec.get("sectionKey") or "")
            diff_id = str(sec.get("diffId") or _ensure_section_diff_id(n_path, sec))
            heading = str(sec.get("heading") or "(Introduction)").strip()
            sec_upd = str(sec.get("updatedAt") or n_upd)
            full_sec_text = "\n".join(_render_full_section_lines(n_path, sec))
            compact_line = f"- **{n_title}** ({n_path}) · {heading} [ID: {diff_id}] ({format_local_ts(sec_upd)})"
            all_sec_records.append({
                "notePath": n_path,
                "noteUpdatedAt": n_upd,
                "secKey": sec_key,
                "secUpdatedAt": sec_upd,
                "fullLen": len(full_sec_text) + 1,
                "compactLine": compact_line,
                "compactLen": len(compact_line) + 1,
                "noteHdrCost": note_hdr_cost,
            })

    # Rank strictly newest sections first
    ranked = sorted(
        all_sec_records,
        key=lambda r: (r["secUpdatedAt"], r["noteUpdatedAt"], r["notePath"], r["secKey"]),
        reverse=True,
    )

    overflow_banner_reserve = 520
    static_base_len = len("\n".join(header_lines + sommaire_lines)) + overflow_banner_reserve
    all_compact_len = sum(r["compactLen"] for r in ranked)
    compact_header_len = 220

    admitted_keys: set[Tuple[str, str]] = set()
    clipped_budget: Dict[Tuple[str, str], int] = {}
    admitted_notes: set[str] = set()
    used_full_len = 0
    remaining_compact_len = all_compact_len

    for rec in ranked:
        extra_note_hdr = 0 if rec["notePath"] in admitted_notes else rec["noteHdrCost"]
        projected_compact = max(0, remaining_compact_len - rec["compactLen"])
        projected_total = (
            static_base_len
            + used_full_len
            + extra_note_hdr
            + rec["fullLen"]
            + (compact_header_len + projected_compact if projected_compact > 0 else 0)
        )
        if projected_total <= MAX_RENDERED_CHARS:
            admitted_keys.add((rec["notePath"], rec["secKey"]))
            admitted_notes.add(rec["notePath"])
            used_full_len += extra_note_hdr + rec["fullLen"]
            remaining_compact_len = projected_compact
        else:
            # If even the single newest section alone exceeds budget, include a clipped preview of it
            if not admitted_keys:
                avail = (
                    MAX_RENDERED_CHARS
                    - static_base_len
                    - extra_note_hdr
                    - (compact_header_len + projected_compact if projected_compact > 0 else 0)
                    - 250
                )
                if avail > 200:
                    admitted_keys.add((rec["notePath"], rec["secKey"]))
                    admitted_notes.add(rec["notePath"])
                    clipped_budget[(rec["notePath"], rec["secKey"])] = avail
                    remaining_compact_len = projected_compact
            break

    deferred_records = [r for r in ranked if (r["notePath"], r["secKey"]) not in admitted_keys]

    out_lines: List[str] = list(header_lines)
    if deferred_records or clipped_budget:
        out_lines.insert(
            3,
            (
                f"> ⚠️ Fenêtre Google Docs active (plafond {MAX_RENDERED_CHARS:,} car. = 50 % de la limite "
                f"Google Docs de {GOOGLE_DOCS_MAX_CHARS:,} car.) : {len(admitted_keys)}/{total_sections} "
                f"section(s) les plus récentes affichées intégralement, {len(deferred_records)} section(s) "
                f"plus anciennes listées en index d'identifiants en fin de document (toutes conservées dans "
                f"l'état local et validables via `[DIFF_VALIDATIONS]`)."
            ),
        )
    out_lines.extend(sommaire_lines)

    for note, sec_list in prepared_notes:
        n_path = note.get("notePath") or ""
        shown_secs = [s for s in sec_list if (n_path, str(s.get("sectionKey") or "")) in admitted_keys]
        if not shown_secs:
            continue
        out_lines.extend(_render_note_header_lines(note, shown_secs))
        for sec in shown_secs:
            sk = str(sec.get("sectionKey") or "")
            out_lines.extend(_render_full_section_lines(n_path, sec, max_body_chars=clipped_budget.get((n_path, sk))))

    if deferred_records:
        out_lines.extend([
            "",
            "---",
            "",
            "## Index des diffs plus anciennes (hors fenêtre texte Google Docs)",
            "*Conservées intactes dans l'état local : dès que des diffs récentes sont validées via `[DIFF_VALIDATIONS]`, ces sections remontent automatiquement en texte intégral. Leurs identifiants ci-dessous sont déjà utilisables directement dans `[DIFF_VALIDATIONS]`.*",
            "",
        ])
        current_len = len("\n".join(out_lines)) + 120
        omitted_tail = 0
        for idx, rec in enumerate(deferred_records):
            if current_len + rec["compactLen"] <= MAX_RENDERED_CHARS:
                out_lines.append(rec["compactLine"])
                current_len += rec["compactLen"]
            else:
                omitted_tail = len(deferred_records) - idx
                break
        if omitted_tail > 0:
            out_lines.append(
                f"*(… +{omitted_tail} section(s) encore plus anciennes conservées dans l'état local)*"
            )

    out_lines.append("")
    final_md = "\n".join(out_lines)
    if len(final_md) > MAX_RENDERED_CHARS:
        tail_msg = "\n\n*(… fin tronquée pour garantir la compatibilité Google Docs)*\n"
        final_md = final_md[: max(0, MAX_RENDERED_CHARS - len(tail_msg))].rstrip() + tail_msg
    return final_md


def capture_pre_edit(vault_root: Path, rel_path: str, abs_path: Path) -> bool:
    enabled, output_rel = read_slideflow_oral_settings(vault_root)
    if not enabled:
        return False
    norm = normalize_rel_path(rel_path)
    if not is_trackable_oral_rel_path(norm, output_rel):
        return False

    state_path = vault_root / STATE_REL
    # Fast read-only check: if note is already tracked in oral state, keep its original baseline untouched!
    if state_path.is_file():
        try:
            state = load_state_unlocked(state_path)
            if norm in state.get("notes", {}):
                return False
        except Exception:
            pass

    baseline_text = abs_path.read_text(encoding="utf-8", errors="replace") if abs_path.is_file() else ""
    pre_path = _pre_capture_path(vault_root, norm)
    pre_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps({
        "relPath": norm,
        "baseline": baseline_text,
        "capturedAt": utc_now_iso(),
    }, ensure_ascii=False)
    atomic_write_text_if_changed(pre_path, payload)
    return True


def record_post_edit(
    vault_root: Path,
    rel_path: str,
    abs_path: Path,
    source: Optional[str] = None,
) -> Dict[str, Any]:
    enabled, output_rel = read_slideflow_oral_settings(vault_root)
    if not enabled:
        return {"updated": False, "reason": "disabled"}
    norm = normalize_rel_path(rel_path)
    if not is_trackable_oral_rel_path(norm, output_rel):
        return {"updated": False, "reason": "excluded"}

    state_path = vault_root / STATE_REL
    output_path = vault_root / output_rel
    pre_path = _pre_capture_path(vault_root, norm)
    eff_source = (source or "").strip() or detect_active_source(vault_root)

    with oral_diffs_lock():
        state = load_state_unlocked(state_path)
        notes = state["notes"]
        existing_entry = notes.get(norm)

        pre_baseline: Optional[str] = None
        if existing_entry is not None:
            pre_baseline = str(existing_entry.get("baseline") or "")
            _unlink_with_retry(pre_path)
        elif pre_path.is_file():
            try:
                pre_obj = json.loads(pre_path.read_text(encoding="utf-8"))
                if isinstance(pre_obj, dict) and isinstance(pre_obj.get("baseline"), str):
                    pre_baseline = pre_obj["baseline"]
            finally:
                _unlink_with_retry(pre_path)
        else:
            # No pre-capture and not already tracked: do not dump pre-existing untouched note
            return {"updated": False, "reason": "no_pre_capture"}

        if not abs_path.is_file():
            # File deleted -> no positive diffs; purge if it was tracked
            if existing_entry is not None:
                del notes[norm]
                state["lastUpdatedAt"] = utc_now_iso()
                save_state_unlocked(state_path, state)
                atomic_write_text_if_changed(output_path, render_oral_positive_diffs_markdown(state))
                return {"updated": True, "action": "purged_deleted_note", "notePath": norm}
            return {"updated": False, "reason": "deleted_note_no_positive_diff"}

        disk_text = abs_path.read_text(encoding="utf-8", errors="replace")
        if strip_frontmatter(disk_text).strip() == strip_frontmatter(pre_baseline).strip():
            if existing_entry is not None:
                del notes[norm]
                state["lastUpdatedAt"] = utc_now_iso()
                save_state_unlocked(state_path, state)
                atomic_write_text_if_changed(output_path, render_oral_positive_diffs_markdown(state))
                return {"updated": True, "action": "reverted_to_baseline", "notePath": norm}
            return {"updated": False, "reason": "no_body_change"}

        pos_sections = extract_positive_section_diffs(pre_baseline, disk_text)
        if not pos_sections:
            # Pure deletions only -> strictly positive diffs only!
            if existing_entry is not None:
                del notes[norm]
                state["lastUpdatedAt"] = utc_now_iso()
                save_state_unlocked(state_path, state)
                atomic_write_text_if_changed(output_path, render_oral_positive_diffs_markdown(state))
                return {"updated": True, "action": "only_deletions_remaining", "notePath": norm}
            return {"updated": False, "reason": "deletions_only"}

        now_iso = utc_now_iso()
        prev_sections: Dict[str, Any] = (existing_entry.get("sections") or {}) if existing_entry else {}
        merged_sections: Dict[str, Any] = {}
        any_section_changed = existing_entry is None or len(prev_sections) != len(pos_sections)

        for sec in pos_sections:
            sk = sec["sectionKey"]
            prev = prev_sections.get(sk)
            diff_id = compute_diff_id(norm, sk, sec["heading"], sec["positiveMarkdown"])
            if (
                prev
                and prev.get("positiveMarkdown") == sec["positiveMarkdown"]
                and prev.get("heading") == sec["heading"]
                and prev.get("diffId") == diff_id
            ):
                merged_sections[sk] = {
                    **prev,
                    "diffId": diff_id,
                    "order": sec["order"],
                }
            else:
                any_section_changed = True
                merged_sections[sk] = {
                    "sectionKey": sk,
                    "diffId": diff_id,
                    "level": sec["level"],
                    "heading": sec["heading"],
                    "rawTitle": sec["rawTitle"],
                    "normTitle": sec["normTitle"],
                    "positiveMarkdown": sec["positiveMarkdown"],
                    "order": sec["order"],
                    "updatedAt": now_iso,
                    "source": eff_source,
                }

        if not any_section_changed:
            return {"updated": False, "reason": "positive_diffs_unchanged"}

        notes[norm] = {
            "notePath": norm,
            "noteTitle": Path(norm).stem,
            "baseline": pre_baseline,
            "updatedAt": now_iso,
            "sections": merged_sections,
        }
        state["lastUpdatedAt"] = now_iso
        save_state_unlocked(state_path, state)
        md_content = render_oral_positive_diffs_markdown(state)
        atomic_write_text_if_changed(output_path, md_content)
        return {
            "updated": True,
            "action": "accumulated_or_updated",
            "notePath": norm,
            "sectionCount": len(merged_sections),
            "outputPath": output_rel,
        }


def _resolve_note_keys(notes_map: Dict[str, Any], queries: List[str], ignore_missing: bool) -> List[str]:
    matched: List[str] = []
    seen: set[str] = set()
    all_keys = list(notes_map.keys())
    for raw_q in queries:
        q = normalize_rel_path(raw_q.strip())
        if not q:
            continue
        q_low = q.lower()
        q_stem = q_low[:-3] if q_low.endswith(".md") else q_low

        # 1. Exact relative path
        exact = [k for k in all_keys if k.lower() == q_low]
        # 2. Exact stem / basename match
        if not exact:
            exact = [k for k in all_keys if Path(k).stem.lower() == q_stem or Path(k).name.lower() == q_low]
        # 3. Substring match
        if not exact:
            exact = [k for k in all_keys if q_stem in k.lower()]

        if not exact:
            if ignore_missing:
                continue
            raise ValueError(f"Aucune note non lue ne correspond à '{raw_q}' dans {STATE_REL}.")
        if len(exact) > 1:
            raise ValueError(f"Cible ambiguë '{raw_q}' : correspond à {exact}. Préciser le chemin exact.")
        k = exact[0]
        if k not in seen:
            seen.add(k)
            matched.append(k)
    return matched


def _parse_section_key_occurrence(section_key: str) -> int:
    m = re.search(r"#(\d+)$", str(section_key or ""))
    return int(m.group(1)) if m else 1


def _splice_section_into_baseline(
    baseline_md: str,
    disk_md: str,
    target_norm_title: str,
    target_level: Optional[int] = None,
    target_occ: int = 1,
) -> str:
    """
    Replaces, inserts, or removes the matched section from disk_md into baseline_md so that
    ONLY that section becomes clean while all other unread sections remain dirty.
    """
    new_slices = split_markdown_into_own_sections(disk_md)
    occ_seen = 0
    target_new: Optional[Dict[str, Any]] = None
    for s in new_slices:
        if s["normTitle"] == target_norm_title and (target_level is None or s["level"] == target_level):
            occ_seen += 1
            if occ_seen == target_occ:
                target_new = s
                break
    if target_new is None:
        target_new = next((s for s in new_slices if s["normTitle"] == target_norm_title), None)

    old_slices = split_markdown_into_own_sections(baseline_md)
    replaced = False
    rebuilt: List[str] = []
    old_occ_seen = 0
    for os_ in old_slices:
        matches_exact = os_["normTitle"] == target_norm_title and (
            target_level is None or os_["level"] == target_level
        )
        if not replaced and matches_exact:
            old_occ_seen += 1
            if old_occ_seen == target_occ:
                if target_new is not None:
                    rebuilt.append(target_new["rawSection"])
                replaced = True
                continue
        rebuilt.append(os_["rawSection"])
    if not replaced:
        # Fallback if heading level changed between baseline and disk
        for idx, os_ in enumerate(old_slices):
            if os_["normTitle"] == target_norm_title:
                if target_new is not None:
                    rebuilt[idx] = target_new["rawSection"]
                else:
                    rebuilt[idx] = ""
                replaced = True
                break
    if not replaced and target_new is not None:
        rebuilt.append(target_new["rawSection"])
    return "\n\n".join(part for part in rebuilt if part.strip()) + "\n"


def _match_sections_for_queries(
    sec_map: Dict[str, Any],
    section_queries: List[str],
    exact_section: bool,
) -> List[Tuple[str, Dict[str, Any]]]:
    matched_keys: set[str] = set()
    results: List[Tuple[str, Dict[str, Any]]] = []
    for raw_sq in section_queries:
        cleaned_raw = str(raw_sq or "").strip()
        if not cleaned_raw:
            continue
        if cleaned_raw.lower() in ("__intro__", "(introduction)", "root"):
            sq_norm = "__intro__"
        else:
            sq_norm = normalize_title(cleaned_raw)
        if not sq_norm:
            continue

        # Pass 1: exact normTitle or exact sectionKey match
        hits = [
            (sk, sv)
            for sk, sv in sec_map.items()
            if str(sv.get("normTitle") or normalize_title(str(sv.get("heading") or ""))) == sq_norm
            or sk.lower() == cleaned_raw.lower()
        ]
        # Pass 2: substring fallback ONLY when exact_section is False
        if not hits and not exact_section:
            hits = [
                (sk, sv)
                for sk, sv in sec_map.items()
                if sq_norm in normalize_title(str(sv.get("heading") or "")) or sq_norm in sk.lower()
            ]
        for sk, sv in hits:
            if sk not in matched_keys:
                matched_keys.add(sk)
                results.append((sk, sv))
    return results


def _rebuild_note_sections_dict(
    note_path: str,
    remaining: List[Dict[str, Any]],
    old_secs: Dict[str, Any],
    now_iso: str,
) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for s in remaining:
        sk = s["sectionKey"]
        prev = old_secs.get(sk) or {}
        out[sk] = {
            **prev,
            "sectionKey": sk,
            "diffId": compute_diff_id(note_path, sk, s["heading"], s["positiveMarkdown"]),
            "level": s["level"],
            "heading": s["heading"],
            "rawTitle": s["rawTitle"],
            "normTitle": s["normTitle"],
            "positiveMarkdown": s["positiveMarkdown"],
            "order": s["order"],
            "updatedAt": prev.get("updatedAt") or now_iso,
            "source": prev.get("source") or "autonomous",
        }
    return out


def cmd_mark_read(
    vault_root: Path,
    mark_all: bool,
    note_queries: List[str],
    section_queries: List[str],
    ignore_missing: bool,
    exact_section: bool = False,
) -> Dict[str, Any]:
    _, output_rel = read_slideflow_oral_settings(vault_root)
    state_path = vault_root / STATE_REL
    output_path = vault_root / output_rel

    if not mark_all and not note_queries:
        raise ValueError("Spécifier --all ou au moins un --note <chemin_ou_titre>.")

    cleaned_sections = [s.strip() for s in section_queries if s and s.strip()]

    with oral_diffs_lock():
        state = load_state_unlocked(state_path)
        notes = state["notes"]
        now_iso = utc_now_iso()
        cleared_notes: List[str] = []
        cleared_sections: List[str] = []

        if mark_all:
            cleared_notes = sorted(notes.keys())
            state["notes"] = {}
            state["lastClearedAt"] = now_iso
            state["lastUpdatedAt"] = now_iso
        else:
            keys = _resolve_note_keys(notes, note_queries, ignore_missing=ignore_missing)
            for k in keys:
                if cleaned_sections:
                    entry = notes[k]
                    sec_map = entry.get("sections") or {}
                    sec_matches = _match_sections_for_queries(sec_map, cleaned_sections, exact_section=exact_section)
                    if not sec_matches:
                        if ignore_missing:
                            continue
                        raise ValueError(f"Aucune section non lue correspondant à {cleaned_sections} dans {k}.")
                    abs_note = vault_root / k
                    disk_md = abs_note.read_text(encoding="utf-8", errors="replace") if abs_note.is_file() else ""
                    new_base = str(entry.get("baseline") or "")
                    for sk, sv in sec_matches:
                        norm_t = str(sv.get("normTitle") or "") or normalize_title(str(sv.get("rawTitle") or sv.get("heading") or ""))
                        lvl = sv.get("level")
                        occ = _parse_section_key_occurrence(sk)
                        new_base = _splice_section_into_baseline(
                            new_base,
                            disk_md,
                            norm_t,
                            target_level=int(lvl) if isinstance(lvl, int) else None,
                            target_occ=occ,
                        )
                        cleared_sections.append(f"{k} :: {sv.get('heading')}")
                    remaining = extract_positive_section_diffs(new_base, disk_md) if disk_md else []
                    if not remaining:
                        del notes[k]
                        cleared_notes.append(k)
                    else:
                        entry["baseline"] = new_base
                        entry["sections"] = _rebuild_note_sections_dict(k, remaining, entry.get("sections") or {}, now_iso)
                        entry["updatedAt"] = now_iso
                else:
                    del notes[k]
                    cleared_notes.append(k)
            if cleared_notes or cleared_sections:
                state["lastClearedAt"] = now_iso
                state["lastUpdatedAt"] = now_iso

        save_state_unlocked(state_path, state)
        atomic_write_text_if_changed(output_path, render_oral_positive_diffs_markdown(state))
        return {
            "status": "OK",
            "clearedNotes": cleared_notes,
            "clearedSections": cleared_sections,
            "remainingNotes": len(state["notes"]),
            "remainingSections": sum(len((n.get("sections") or {})) for n in state["notes"].values()),
            "outputPath": output_rel,
        }


def cmd_validate_ids(
    vault_root: Path,
    raw_ids: List[str],
) -> Dict[str, Any]:
    """
    Deterministically marks oral diffs as read ONLY when each requested content-anchored
    diffId STILL matches the exact live positive diff of that section. If a section was
    modified after the ID was emitted, its live diffId no longer matches and it stays UNREAD.
    Never modifies `_agents/unread_baselines.json` (SlideFlow visual diffs remain intact).
    """
    _, output_rel = read_slideflow_oral_settings(vault_root)
    state_path = vault_root / STATE_REL
    output_path = vault_root / output_rel

    target_ids: List[str] = []
    seen_req: set[str] = set()
    for chunk in raw_ids:
        for tok in re.split(r"[\s,;]+", str(chunk or "").strip()):
            tid = tok.strip().strip("`").lower()
            if tid and tid not in seen_req:
                seen_req.add(tid)
                target_ids.append(tid)

    if not target_ids:
        return {
            "status": "OK",
            "validatedIds": [],
            "validatedSections": [],
            "clearedNotes": [],
            "staleIds": [],
            "skippedIds": [],
            "remainingNotes": 0,
            "remainingSections": 0,
            "outputPath": output_rel,
        }

    target_set = set(target_ids)

    with oral_diffs_lock():
        state = load_state_unlocked(state_path)
        notes = state["notes"]
        now_iso = utc_now_iso()

        validated_ids: List[str] = []
        validated_sections: List[str] = []
        cleared_notes: List[str] = []
        stale_ids: List[str] = []
        matched_in_state: Dict[str, List[str]] = {}

        for k, entry in list(notes.items()):
            sec_map = entry.get("sections") or {}
            note_hits: List[str] = []
            for sk, sv in sec_map.items():
                cur_id = _ensure_section_diff_id(k, sv).lower()
                if cur_id in target_set and cur_id not in note_hits:
                    note_hits.append(cur_id)
            if note_hits:
                matched_in_state[k] = note_hits

        for k, req_ids_for_note in matched_in_state.items():
            entry = notes.get(k)
            if not entry:
                continue
            abs_note = vault_root / k
            if not abs_note.is_file():
                del notes[k]
                cleared_notes.append(k)
                validated_ids.extend(req_ids_for_note)
                continue

            disk_md = abs_note.read_text(encoding="utf-8", errors="replace")
            base_md = str(entry.get("baseline") or "")
            live_pos = extract_positive_section_diffs(base_md, disk_md)
            live_by_id: Dict[str, Dict[str, Any]] = {}
            for s in live_pos:
                lid = compute_diff_id(k, s["sectionKey"], s["heading"], s["positiveMarkdown"]).lower()
                live_by_id[lid] = s

            new_base = base_md
            spliced_any = False
            for rid in req_ids_for_note:
                live_sec = live_by_id.get(rid)
                if live_sec is None:
                    # Section changed on disk since state capture -> protect newer edit!
                    stale_ids.append(rid)
                    continue
                occ = _parse_section_key_occurrence(live_sec["sectionKey"])
                new_base = _splice_section_into_baseline(
                    new_base,
                    disk_md,
                    live_sec["normTitle"],
                    target_level=int(live_sec["level"]) if isinstance(live_sec.get("level"), int) else None,
                    target_occ=occ,
                )
                spliced_any = True
                validated_ids.append(rid)
                validated_sections.append(f"{k} :: {live_sec['heading']} ({rid})")

            if spliced_any:
                remaining = extract_positive_section_diffs(new_base, disk_md)
                if not remaining:
                    del notes[k]
                    cleared_notes.append(k)
                else:
                    entry["baseline"] = new_base
                    entry["sections"] = _rebuild_note_sections_dict(k, remaining, entry.get("sections") or {}, now_iso)
                    entry["updatedAt"] = now_iso

        handled_set = set(validated_ids) | set(stale_ids)
        skipped_ids = [tid for tid in target_ids if tid not in handled_set]

        if validated_ids:
            state["lastClearedAt"] = now_iso
            state["lastUpdatedAt"] = now_iso
            save_state_unlocked(state_path, state)
            atomic_write_text_if_changed(output_path, render_oral_positive_diffs_markdown(state))

        return {
            "status": "OK",
            "validatedIds": validated_ids,
            "validatedSections": validated_sections,
            "clearedNotes": cleared_notes,
            "staleIds": stale_ids,
            "skippedIds": skipped_ids,
            "remainingNotes": len(state["notes"]),
            "remainingSections": sum(len((n.get("sections") or {})) for n in state["notes"].values()),
            "outputPath": output_rel,
        }


def cmd_rebuild(vault_root: Path) -> Dict[str, Any]:
    enabled, output_rel = read_slideflow_oral_settings(vault_root)
    state_path = vault_root / STATE_REL
    output_path = vault_root / output_rel

    with oral_diffs_lock():
        state = load_state_unlocked(state_path)
        notes = state["notes"]
        now_iso = utc_now_iso()
        for k in list(notes.keys()):
            abs_p = vault_root / k
            if not abs_p.is_file():
                del notes[k]
                continue
            disk_md = abs_p.read_text(encoding="utf-8", errors="replace")
            base_md = str(notes[k].get("baseline") or "")
            pos = extract_positive_section_diffs(base_md, disk_md)
            if not pos:
                del notes[k]
                continue
            notes[k]["sections"] = _rebuild_note_sections_dict(k, pos, notes[k].get("sections") or {}, now_iso)
        state["lastUpdatedAt"] = now_iso
        save_state_unlocked(state_path, state)
        atomic_write_text_if_changed(output_path, render_oral_positive_diffs_markdown(state))
        return {
            "status": "OK",
            "enabled": enabled,
            "outputPath": output_rel,
            "noteCount": len(notes),
            "sectionCount": sum(len((n.get("sections") or {})) for n in notes.values()),
        }


def cmd_ensure(vault_root: Path) -> Dict[str, Any]:
    enabled, output_rel = read_slideflow_oral_settings(vault_root)
    state_path = vault_root / STATE_REL
    output_path = vault_root / output_rel
    if not enabled:
        return {"status": "DISABLED", "outputPath": output_rel}
    with oral_diffs_lock():
        state = load_state_unlocked(state_path)
        upgraded = False
        for k, entry in (state.get("notes") or {}).items():
            for sv in (entry.get("sections") or {}).values():
                if not sv.get("diffId"):
                    _ensure_section_diff_id(k, sv)
                    upgraded = True
        if not state_path.exists() or upgraded:
            save_state_unlocked(state_path, state)
        oversized = False
        if output_path.is_file():
            try:
                oversized = len(output_path.read_text(encoding="utf-8", errors="replace")) > MAX_RENDERED_CHARS
            except OSError:
                oversized = True
        if not output_path.exists() or upgraded or oversized:
            atomic_write_text_if_changed(output_path, render_oral_positive_diffs_markdown(state))
        return {
            "status": "OK",
            "outputPath": output_rel,
            "upgradedDiffIds": upgraded,
            "repairedOversized": oversized,
            "noteCount": len(state["notes"]),
            "sectionCount": sum(len((n.get("sections") or {})) for n in state["notes"].values()),
        }


def cmd_status(vault_root: Path) -> Dict[str, Any]:
    enabled, output_rel = read_slideflow_oral_settings(vault_root)
    state_path = vault_root / STATE_REL
    state = load_state_unlocked(state_path)
    notes_list = sorted(
        (
            {
                "notePath": k,
                "noteTitle": v.get("noteTitle") or Path(k).stem,
                "sectionCount": len(v.get("sections") or {}),
                "sections": [
                    {
                        "diffId": s.get("diffId") or compute_diff_id(k, str(s.get("sectionKey") or ""), str(s.get("heading") or ""), str(s.get("positiveMarkdown") or "")),
                        "heading": s.get("heading"),
                        "sectionKey": s.get("sectionKey"),
                    }
                    for s in sorted((v.get("sections") or {}).values(), key=lambda x: int(x.get("order", 0)))
                ],
                "updatedAt": v.get("updatedAt"),
            }
            for k, v in (state.get("notes") or {}).items()
        ),
        key=lambda x: str(x.get("updatedAt") or ""),
        reverse=True,
    )
    return {
        "version": VERSION,
        "enabled": enabled,
        "outputPath": output_rel,
        "outputExists": (vault_root / output_rel).is_file(),
        "noteCount": len(notes_list),
        "sectionCount": sum(n["sectionCount"] for n in notes_list),
        "lastUpdatedAt": state.get("lastUpdatedAt"),
        "lastClearedAt": state.get("lastClearedAt"),
        "notes": notes_list,
    }


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(
        description="SlideFlow Oral Positive Diffs CLI (single Gemini Sync Markdown file)"
    )
    parser.add_argument("--vault", default=None, help="Optional Obsidian vault root path")
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Show unread oral positive diffs summary")
    p_status.add_argument("--json", action="store_true", help="Emit JSON output")

    sub.add_parser("ensure", help="Ensure single Oral Positive Diffs file exists without clearing")
    sub.add_parser("rebuild", help="Recompute positive diffs for tracked notes and rewrite file")

    p_mark = sub.add_parser("mark-read", help="Mark oral positive diffs as read (SlideFlow sync or manual clear)")
    p_mark.add_argument("--all", action="store_true", dest="mark_all", help="Clear all unread oral diffs")
    p_mark.add_argument("--note", action="append", default=[], help="Note path or title to mark as read (repeatable)")
    p_mark.add_argument("--section", action="append", default=[], help="Optional section title filter (with --note, repeatable)")
    p_mark.add_argument("--exact-section", action="store_true", help="Require exact normalized section title match")
    p_mark.add_argument("--ignore-missing", action="store_true", help="Do not fail if note/section is already clean")

    p_val = sub.add_parser("validate-ids", help="Deterministically mark oral diffs as read by content-anchored diff IDs")
    p_val.add_argument("--id", action="append", default=[], dest="id_list", help="Content-anchored diff ID (repeatable)")
    p_val.add_argument("--ids", default="", dest="ids_csv", help="Comma/whitespace-separated content-anchored diff IDs")

    p_pre = sub.add_parser("capture-pre", help="Capture pre-edit baseline in temp (called by PreToolUse hook)")
    p_pre.add_argument("--path", required=True, help="Vault-relative or absolute .md file path")

    p_post = sub.add_parser("record-post", help="Record post-edit positive diffs (called by PostToolUse hook)")
    p_post.add_argument("--path", required=True, help="Vault-relative or absolute .md file path")
    p_post.add_argument("--source", default=None, help="Optional source tag (dream_inbox, script_watcher, review, autonomous)")

    args = parser.parse_args()
    vault_root = resolve_vault_root(args.vault)

    if args.command == "status":
        res = cmd_status(vault_root)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "ensure":
        res = cmd_ensure(vault_root)
        print(json.dumps(res, ensure_ascii=False))
        return 0

    if args.command == "rebuild":
        res = cmd_rebuild(vault_root)
        print(json.dumps(res, ensure_ascii=False))
        return 0

    if args.command == "mark-read":
        res = cmd_mark_read(
            vault_root,
            mark_all=bool(args.mark_all),
            note_queries=list(args.note or []),
            section_queries=list(args.section or []),
            ignore_missing=bool(args.ignore_missing),
            exact_section=bool(args.exact_section),
        )
        print(json.dumps(res, ensure_ascii=False))
        return 0

    if args.command == "validate-ids":
        combined = list(args.id_list or [])
        if args.ids_csv:
            combined.append(args.ids_csv)
        res = cmd_validate_ids(vault_root, combined)
        print(json.dumps(res, ensure_ascii=False))
        return 0

    if args.command in ("capture-pre", "record-post"):
        cand = Path(args.path)
        abs_p = cand.resolve() if cand.is_absolute() else (vault_root / cand).resolve()
        rel_p = abs_p.relative_to(vault_root).as_posix()
        if args.command == "capture-pre":
            captured = capture_pre_edit(vault_root, rel_p, abs_p)
            print(json.dumps({"captured": captured, "relPath": rel_p}, ensure_ascii=False))
            return 0
        res = record_post_edit(vault_root, rel_p, abs_p, source=args.source)
        print(json.dumps(res, ensure_ascii=False))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
