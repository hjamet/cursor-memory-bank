#!/usr/bin/env python3
"""
gdoc_companion_cli.py — Zero-dependency Google Docs Companion CLI for Antigravity.

Reuses SlideFlow's existing full-Drive OAuth credentials (`https://www.googleapis.com/auth/drive`),
which natively authorize both Google Drive API v3 and Google Docs API v1 on the same GCP project:
  - `inspect`: read document headings, end index, inline image count, and open comments
  - `insert-image`: upload temporary Drive image (~1-2s), embed privately via Docs API v1
    `insertInlineImage` (auto-sized to page content width), then immediately DELETE temp file in `finally`
  - `comments`: list open (or all) Google Docs comments
  - `resolve-comment`: resolve treated comments via Drive API v3 (`action: "resolve"`) so they disappear
    immediately from the live document margin
  - `delete-comment`: permanently delete comments via Drive API v3 (`DELETE`)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_COMPANION_DOC_ID = "1homob4URQNtC13XFSJ2fl-3_wzqHLDjsqrV-hQgsUUs"
DEFAULT_COMPANION_DOC_NAME = "Compagnon Visuel Gemini"
TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
DRIVE_API_BASE = "https://www.googleapis.com/drive/v3"
DRIVE_UPLOAD_BASE = "https://www.googleapis.com/upload/drive/v3"
DOCS_API_BASE = "https://docs.googleapis.com/v1"
HTTP_TIMEOUT_SEC = 30


def _ensure_utf8_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


def _default_vault_path() -> Path:
    # Expected location: <vault>/_agents/scripts-for-skills/gdoc_companion_cli.py
    here = Path(__file__).resolve()
    candidate = here.parents[2]
    if (candidate / ".obsidian").is_dir():
        return candidate
    cwd = Path.cwd()
    if (cwd / ".obsidian").is_dir():
        return cwd
    raise RuntimeError(
        f"Unable to auto-locate Obsidian vault from {here}; pass --vault explicitly."
    )


def _load_slideflow_oauth(vault_path: Path) -> Tuple[str, str, str]:
    data_path = vault_path / ".obsidian" / "plugins" / "slideflow" / "data.json"
    if not data_path.is_file():
        raise FileNotFoundError(
            f"SlideFlow config not found at {data_path}. Connect Google Drive in SlideFlow first."
        )
    with data_path.open("r", encoding="utf-8") as fh:
        cfg = json.load(fh)
    client_id = str(cfg.get("dreamInboxClientId") or "").strip()
    client_secret = str(cfg.get("dreamInboxClientSecret") or "").strip()
    refresh_token = str(cfg.get("dreamInboxRefreshToken") or "").strip()
    if not client_id or not client_secret or not refresh_token:
        raise RuntimeError(
            f"Incomplete Google Drive OAuth credentials in {data_path}."
        )
    return client_id, client_secret, refresh_token


def _fetch_access_token(client_id: str, client_secret: str, refresh_token: str) -> str:
    payload = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        TOKEN_ENDPOINT,
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(
            f"OAuth token refresh failed (HTTP {exc.code}): {err_body}"
        ) from exc
    token = str(data.get("access_token") or "").strip()
    if not token:
        raise RuntimeError("OAuth token refresh response missing access_token.")
    return token


def _http_json(
    method: str,
    url: str,
    token: str,
    body_obj: Optional[Any] = None,
    raw_body: Optional[bytes] = None,
    content_type: Optional[str] = None,
) -> Any:
    headers = {"Authorization": f"Bearer {token}"}
    data: Optional[bytes] = None
    if body_obj is not None:
        data = json.dumps(body_obj).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    elif raw_body is not None:
        data = raw_body
        if content_type:
            headers["Content-Type"] = content_type

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as resp:
            raw = resp.read()
            if not raw:
                return {}
            return json.loads(raw.decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(
            f"Google API {method} {url} failed (HTTP {exc.code}): {err_body}"
        ) from exc


def _resolve_doc_id(token: str, doc_id: Optional[str], doc_name: Optional[str]) -> str:
    if doc_id:
        return doc_id.strip()
    name = (doc_name or "").strip()
    if not name:
        return DEFAULT_COMPANION_DOC_ID
    escaped = name.replace("\\", "\\\\").replace("'", "\\'")
    q = urllib.parse.quote(
        f"name = '{escaped}' and mimeType = 'application/vnd.google-apps.document' and trashed = false"
    )
    res = _http_json(
        "GET",
        f"{DRIVE_API_BASE}/files?q={q}&fields=files(id,name,modifiedTime)&orderBy=modifiedTime+desc&pageSize=5",
        token,
    )
    files = res.get("files") or []
    if not files:
        raise FileNotFoundError(f"Google Doc '{name}' not found on Google Drive.")
    return str(files[0]["id"])


def _detect_image_mime(img_path: Path) -> Tuple[str, str]:
    header = img_path.read_bytes()[:16]
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png", ".png"
    if header.startswith(b"\xff\xd8\xff"):
        return "image/jpeg", ".jpg"
    if header.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif", ".gif"
    raise ValueError(
        f"Unsupported image format for Google Docs insertInlineImage: {img_path} "
        "(expected PNG, JPEG, or GIF)."
    )


def _extract_paragraphs(doc: Dict[str, Any]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for el in doc.get("body", {}).get("content", []):
        para = el.get("paragraph")
        if not para:
            continue
        text = "".join(
            r.get("textRun", {}).get("content", "")
            for r in para.get("elements", [])
        ).rstrip("\n")
        style = para.get("paragraphStyle", {}).get("namedStyleType", "NORMAL_TEXT")
        out.append(
            {
                "startIndex": int(el.get("startIndex", 1)),
                "endIndex": int(el.get("endIndex", 2)),
                "style": style,
                "text": text,
            }
        )
    return out


def _heading_rank(style: str) -> Optional[int]:
    if style == "TITLE":
        return 0
    if style.startswith("HEADING_"):
        try:
            return int(style.split("_", 1)[1])
        except ValueError:
            return None
    return None


def _compute_content_width_pt(doc: Dict[str, Any]) -> float:
    ds = doc.get("documentStyle") or {}
    page_w = float((ds.get("pageSize") or {}).get("width", {}).get("magnitude") or 595.28)
    margin_l = float((ds.get("marginLeft") or {}).get("magnitude") or 72.0)
    margin_r = float((ds.get("marginRight") or {}).get("magnitude") or 72.0)
    usable = page_w - margin_l - margin_r
    if usable <= 0:
        raise RuntimeError(
            f"Invalid document page geometry: page_w={page_w}, margins=({margin_l}, {margin_r})"
        )
    return round(usable, 2)


def _find_insertion_index(
    doc: Dict[str, Any],
    after_heading: Optional[str],
    replace_placeholder: Optional[str],
) -> Tuple[int, Optional[Tuple[int, int]]]:
    """
    Returns (insert_index, optional_delete_range_before_insert).
    Valid body insertion indices lie strictly below the final body endIndex.
    """
    body_content = doc.get("body", {}).get("content", [])
    if not body_content:
        raise RuntimeError("Google Doc body has no structural elements.")
    doc_end_index = int(body_content[-1].get("endIndex", 2))
    max_insert_index = max(1, doc_end_index - 1)
    paragraphs = _extract_paragraphs(doc)

    if replace_placeholder:
        needle = replace_placeholder.strip().lower()
        for p in paragraphs:
            if needle in p["text"].lower():
                # Keep paragraph's trailing newline so surrounding structure stays valid
                del_start = p["startIndex"]
                del_end = max(del_start, p["endIndex"] - 1)
                return del_start, (del_start, del_end) if del_end > del_start else None
        raise ValueError(f"Placeholder text not found in document: {replace_placeholder!r}")

    if after_heading:
        needle = after_heading.strip().lower()
        match_idx: Optional[int] = None
        match_rank: Optional[int] = None
        for idx, p in enumerate(paragraphs):
            if needle in p["text"].lower():
                match_idx = idx
                match_rank = _heading_rank(p["style"])
                break
        if match_idx is None:
            raise ValueError(f"Heading/section not found in document: {after_heading!r}")
        # Walk to the end of that section (before the next heading of equal or higher rank)
        target_end = paragraphs[match_idx]["endIndex"]
        for p in paragraphs[match_idx + 1 :]:
            rank = _heading_rank(p["style"])
            if rank is not None and (match_rank is None or rank <= match_rank):
                break
            target_end = p["endIndex"]
        return min(max_insert_index, max(1, target_end - 1)), None

    return max_insert_index, None


def _upload_temp_public_image(token: str, img_path: Path, mime_type: str, ext: str) -> str:
    boundary = f"slideflow_gdoc_{uuid.uuid4().hex}"
    meta = json.dumps({"name": f"_tmp_gdoc_inline_{uuid.uuid4().hex[:12]}{ext}"}).encode("utf-8")
    img_bytes = img_path.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f"Content-Type: application/json; charset=UTF-8\r\n\r\n"
    ).encode("utf-8") + meta + (
        f"\r\n--{boundary}\r\n"
        f"Content-Type: {mime_type}\r\n\r\n"
    ).encode("utf-8") + img_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

    created = _http_json(
        "POST",
        f"{DRIVE_UPLOAD_BASE}/files?uploadType=multipart&fields=id",
        token,
        raw_body=body,
        content_type=f"multipart/related; boundary={boundary}",
    )
    file_id = str(created.get("id") or "").strip()
    if not file_id:
        raise RuntimeError(f"Drive temporary image upload failed: {created}")

    _http_json(
        "POST",
        f"{DRIVE_API_BASE}/files/{urllib.parse.quote(file_id)}/permissions?fields=id",
        token,
        body_obj={"type": "anyone", "role": "reader"},
    )
    return file_id


def _delete_drive_file_permanently(token: str, file_id: str) -> None:
    _http_json(
        "DELETE",
        f"{DRIVE_API_BASE}/files/{urllib.parse.quote(file_id)}",
        token,
    )


def _list_comments(token: str, doc_id: str, include_resolved: bool) -> List[Dict[str, Any]]:
    fields = urllib.parse.quote(
        "comments(id,content,author(displayName),createdTime,modifiedTime,resolved,deleted,quotedFileContent)"
    )
    res = _http_json(
        "GET",
        f"{DRIVE_API_BASE}/files/{urllib.parse.quote(doc_id)}/comments?includeDeleted=false&pageSize=100&fields={fields}",
        token,
    )
    comments = res.get("comments") or []
    out: List[Dict[str, Any]] = []
    for c in comments:
        if c.get("deleted"):
            continue
        if not include_resolved and c.get("resolved"):
            continue
        out.append(c)
    return out


def cmd_inspect(args: argparse.Namespace, token: str) -> int:
    doc_id = _resolve_doc_id(token, args.doc_id, args.doc_name)
    doc = _http_json("GET", f"{DOCS_API_BASE}/documents/{urllib.parse.quote(doc_id)}", token)
    paragraphs = _extract_paragraphs(doc)
    headings = [p for p in paragraphs if _heading_rank(p["style"]) is not None]
    open_comments = _list_comments(token, doc_id, include_resolved=False)
    body_content = doc.get("body", {}).get("content", [])
    result = {
        "documentId": doc.get("documentId"),
        "title": doc.get("title"),
        "contentWidthPt": _compute_content_width_pt(doc),
        "bodyEndIndex": int(body_content[-1].get("endIndex", 1)) if body_content else 1,
        "inlineObjectCount": len(doc.get("inlineObjects") or {}),
        "headings": headings,
        "openComments": open_comments,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def cmd_insert_image(args: argparse.Namespace, token: str) -> int:
    img_path = Path(args.image).resolve()
    if not img_path.is_file():
        raise FileNotFoundError(f"Image file not found: {img_path}")
    mime_type, ext = _detect_image_mime(img_path)

    doc_id = _resolve_doc_id(token, args.doc_id, args.doc_name)
    doc = _http_json("GET", f"{DOCS_API_BASE}/documents/{urllib.parse.quote(doc_id)}", token)
    before_count = len(doc.get("inlineObjects") or {})
    width_pt = float(args.width_pt) if args.width_pt is not None else _compute_content_width_pt(doc)
    insert_idx, delete_range = _find_insertion_index(
        doc, args.after_heading, args.replace_placeholder
    )

    tmp_file_id: Optional[str] = None
    tmp_deleted = False
    try:
        tmp_file_id = _upload_temp_public_image(token, img_path, mime_type, ext)
        img_uri = f"https://drive.google.com/uc?export=view&id={urllib.parse.quote(tmp_file_id)}"

        requests: List[Dict[str, Any]] = []
        if delete_range is not None:
            requests.append(
                {
                    "deleteContentRange": {
                        "range": {
                            "startIndex": delete_range[0],
                            "endIndex": delete_range[1],
                        }
                    }
                }
            )

        caption = (args.caption or "").strip()
        if delete_range is not None:
            if caption:
                requests.append(
                    {
                        "insertText": {
                            "location": {"index": insert_idx},
                            "text": f"\n{caption}",
                        }
                    }
                )
            requests.append(
                {
                    "insertInlineImage": {
                        "location": {"index": insert_idx},
                        "uri": img_uri,
                        "objectSize": {
                            "width": {"magnitude": width_pt, "unit": "PT"},
                        },
                    }
                }
            )
        else:
            trailing_text = f"\n\n{caption}" if caption else "\n"
            requests.append(
                {
                    "insertText": {
                        "location": {"index": insert_idx},
                        "text": trailing_text,
                    }
                }
            )
            requests.append(
                {
                    "insertInlineImage": {
                        "location": {"index": insert_idx + 1},
                        "uri": img_uri,
                        "objectSize": {
                            "width": {"magnitude": width_pt, "unit": "PT"},
                        },
                    }
                }
            )

        batch_resp = _http_json(
            "POST",
            f"{DOCS_API_BASE}/documents/{urllib.parse.quote(doc_id)}:batchUpdate",
            token,
            body_obj={"requests": requests},
        )
    finally:
        if tmp_file_id:
            _delete_drive_file_permanently(token, tmp_file_id)
            tmp_deleted = True

    # Verify embedded inline object exists in the Google Doc after temp deletion
    doc_after = _http_json(
        "GET",
        f"{DOCS_API_BASE}/documents/{urllib.parse.quote(doc_id)}?fields=documentId,title,inlineObjects",
        token,
    )
    after_count = len(doc_after.get("inlineObjects") or {})
    if after_count <= before_count:
        raise RuntimeError(
            f"Verification failed: inlineObjects did not increase ({before_count} -> {after_count})."
        )

    result = {
        "status": "inserted",
        "documentId": doc_id,
        "title": doc_after.get("title"),
        "image": str(img_path),
        "mimeType": mime_type,
        "widthPt": width_pt,
        "insertIndex": insert_idx,
        "replacedPlaceholder": delete_range is not None,
        "inlineObjectsBefore": before_count,
        "inlineObjectsAfter": after_count,
        "tempDriveFileId": tmp_file_id,
        "tempDriveFileDeleted": tmp_deleted,
        "replyCount": len(batch_resp.get("replies") or []),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def cmd_comments(args: argparse.Namespace, token: str) -> int:
    doc_id = _resolve_doc_id(token, args.doc_id, args.doc_name)
    comments = _list_comments(token, doc_id, include_resolved=args.all)
    print(json.dumps({"documentId": doc_id, "count": len(comments), "comments": comments}, indent=2, ensure_ascii=False))
    return 0


def cmd_resolve_comment(args: argparse.Namespace, token: str) -> int:
    doc_id = _resolve_doc_id(token, args.doc_id, args.doc_name)
    target_ids: List[str] = list(args.comment_id or [])
    if args.all_open:
        open_comments = _list_comments(token, doc_id, include_resolved=False)
        target_ids.extend(str(c["id"]) for c in open_comments if c.get("id"))
    # Deduplicate preserving order
    target_ids = list(dict.fromkeys(cid.strip() for cid in target_ids if cid.strip()))
    if not target_ids:
        raise ValueError("Specify at least one --comment-id or pass --all-open.")

    reply_text = (args.reply or "Traité.").strip()
    resolved: List[Dict[str, Any]] = []
    for cid in target_ids:
        rep = _http_json(
            "POST",
            f"{DRIVE_API_BASE}/files/{urllib.parse.quote(doc_id)}/comments/{urllib.parse.quote(cid)}/replies?fields=id,action,content,createdTime",
            token,
            body_obj={"action": "resolve", "content": reply_text},
        )
        resolved.append({"commentId": cid, "reply": rep})

    remaining_open = _list_comments(token, doc_id, include_resolved=False)
    print(
        json.dumps(
            {
                "status": "resolved",
                "documentId": doc_id,
                "resolvedCount": len(resolved),
                "resolved": resolved,
                "remainingOpenCount": len(remaining_open),
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def cmd_delete_comment(args: argparse.Namespace, token: str) -> int:
    doc_id = _resolve_doc_id(token, args.doc_id, args.doc_name)
    target_ids: List[str] = list(args.comment_id or [])
    if args.all_open:
        open_comments = _list_comments(token, doc_id, include_resolved=False)
        target_ids.extend(str(c["id"]) for c in open_comments if c.get("id"))
    target_ids = list(dict.fromkeys(cid.strip() for cid in target_ids if cid.strip()))
    if not target_ids:
        raise ValueError("Specify at least one --comment-id or pass --all-open.")

    for cid in target_ids:
        _http_json(
            "DELETE",
            f"{DRIVE_API_BASE}/files/{urllib.parse.quote(doc_id)}/comments/{urllib.parse.quote(cid)}",
            token,
        )

    remaining_open = _list_comments(token, doc_id, include_resolved=False)
    print(
        json.dumps(
            {
                "status": "deleted",
                "documentId": doc_id,
                "deletedIds": target_ids,
                "remainingOpenCount": len(remaining_open),
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Google Docs Companion CLI (images & comment cleanup via Drive v3 + Docs v1)."
    )
    p.add_argument("--vault", default=None, help="Path to Obsidian vault (auto-detected by default).")
    p.add_argument("--doc-id", default=None, help=f"Target Google Doc ID (default: {DEFAULT_COMPANION_DOC_ID}).")
    p.add_argument("--doc-name", default=None, help="Resolve target Google Doc by exact Drive name instead of ID.")

    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("inspect", help="Inspect document headings, end index, inline images, and open comments.")

    p_img = sub.add_parser("insert-image", help="Embed a local PNG/JPEG/GIF into the Google Doc.")
    p_img.add_argument("--image", required=True, help="Local path to PNG/JPEG/GIF file.")
    p_img.add_argument("--caption", default="", help="Optional caption inserted below the image.")
    p_img.add_argument("--after-heading", default=None, help="Insert at end of the section matching this heading substring.")
    p_img.add_argument("--replace-placeholder", default=None, help="Replace the paragraph containing this substring with the image.")
    p_img.add_argument("--width-pt", type=float, default=None, help="Image width in points (default: full document content width).")

    p_com = sub.add_parser("comments", help="List comments on the Google Doc.")
    p_com.add_argument("--all", action="store_true", help="Include already-resolved comments.")

    p_res = sub.add_parser("resolve-comment", help="Resolve one or all open comments so they disappear from the margin.")
    p_res.add_argument("--comment-id", action="append", default=[], help="Comment ID to resolve (repeatable).")
    p_res.add_argument("--all-open", action="store_true", help="Resolve all currently open comments.")
    p_res.add_argument("--reply", default="Traité par Antigravity.", help="Optional closing reply text.")

    p_del = sub.add_parser("delete-comment", help="Permanently delete one or all open comments.")
    p_del.add_argument("--comment-id", action="append", default=[], help="Comment ID to delete (repeatable).")
    p_del.add_argument("--all-open", action="store_true", help="Delete all currently open comments.")

    return p


def main() -> int:
    _ensure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args()
    vault_path = Path(args.vault).resolve() if args.vault else _default_vault_path()
    client_id, client_secret, refresh_token = _load_slideflow_oauth(vault_path)
    token = _fetch_access_token(client_id, client_secret, refresh_token)

    if args.command == "inspect":
        return cmd_inspect(args, token)
    if args.command == "insert-image":
        return cmd_insert_image(args, token)
    if args.command == "comments":
        return cmd_comments(args, token)
    if args.command == "resolve-comment":
        return cmd_resolve_comment(args, token)
    if args.command == "delete-comment":
        return cmd_delete_comment(args, token)
    raise ValueError(f"Unknown command: {args.command}")


if __name__ == "__main__":
    sys.exit(main())
