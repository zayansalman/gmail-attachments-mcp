"""Gmail API operations: search, walk message parts, download attachment bytes."""
from __future__ import annotations

import base64
import re
from collections.abc import Iterator
from pathlib import Path
from typing import TypedDict

from .auth import service
from .config import default_dest_dir


class ThreadSummary(TypedDict):
    thread_id: str
    subject: str
    sender: str
    date: str
    snippet: str
    message_count: int
    attachment_count: int
    attachment_filenames: list[str]


class SavedAttachment(TypedDict):
    path: str
    size_bytes: int
    mime_type: str
    original_filename: str
    from_: str
    subject: str
    date: str


_FILENAME_SAFE_RE = re.compile(r"[^A-Za-z0-9._-]+")


def safe_filename(s: str | None, max_len: int = 80) -> str:
    """Sanitize a string into a safe filename component."""
    return _FILENAME_SAFE_RE.sub("_", (s or "")).strip("_")[:max_len]


def walk_attachment_parts(parts) -> Iterator[dict]:
    """Recursively yield message parts that represent a downloadable attachment."""
    for p in parts or []:
        if p.get("filename") and p.get("body", {}).get("attachmentId"):
            yield p
        if p.get("parts"):
            yield from walk_attachment_parts(p["parts"])


def _headers(msg) -> dict:
    return {h["name"].lower(): h["value"] for h in msg["payload"].get("headers", [])}


def search(query: str, max_results: int = 10) -> list[ThreadSummary]:
    """Search Gmail threads. Returns summaries including attachment filenames."""
    max_results = max(1, min(max_results, 50))
    svc = service()
    res = svc.users().threads().list(userId="me", q=query, maxResults=max_results).execute()
    out: list[ThreadSummary] = []
    for t in res.get("threads", []):
        thread = svc.users().threads().get(userId="me", id=t["id"], format="full").execute()
        first = thread["messages"][0]
        h = _headers(first)
        attachment_filenames: list[str] = []
        for msg in thread["messages"]:
            for part in walk_attachment_parts(msg["payload"].get("parts", [])):
                attachment_filenames.append(part.get("filename", ""))
        out.append({
            "thread_id": t["id"],
            "subject": h.get("subject", ""),
            "sender": h.get("from", ""),
            "date": h.get("date", ""),
            "snippet": first.get("snippet", ""),
            "message_count": len(thread["messages"]),
            "attachment_count": len(attachment_filenames),
            "attachment_filenames": attachment_filenames,
        })
    return out


def download_thread_attachments(
    thread_id: str,
    dest_dir: str | Path | None = None,
    extensions: list[str] | None = None,
) -> list[SavedAttachment]:
    """Download every attachment from a Gmail thread to disk.

    Args:
        thread_id: Gmail thread ID.
        dest_dir: Local directory. Created if missing. Defaults to config.default_dest_dir().
        extensions: Optional file-extension allow-list (case-insensitive), e.g. [".pdf"].
    """
    svc = service()
    dest = Path(dest_dir).expanduser() if dest_dir else default_dest_dir()
    dest.mkdir(parents=True, exist_ok=True)
    allowed = {e.lower().lstrip(".") for e in (extensions or [])}

    thread = svc.users().threads().get(userId="me", id=thread_id, format="full").execute()
    saved: list[SavedAttachment] = []
    for msg in thread["messages"]:
        h = _headers(msg)
        subj = safe_filename(h.get("subject", "no-subject"), 50)
        for part in walk_attachment_parts(msg["payload"].get("parts", [])):
            filename = part["filename"]
            if allowed and filename.rsplit(".", 1)[-1].lower() not in allowed:
                continue
            att = svc.users().messages().attachments().get(
                userId="me", messageId=msg["id"], id=part["body"]["attachmentId"]
            ).execute()
            data = att.get("data", "")
            raw = base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))
            out_path = dest / f"{subj}__{safe_filename(filename, 80)}"
            out_path.write_bytes(raw)
            saved.append({
                "path": str(out_path),
                "size_bytes": len(raw),
                "mime_type": part.get("mimeType", ""),
                "original_filename": filename,
                "from_": h.get("from", ""),
                "subject": h.get("subject", ""),
                "date": h.get("date", ""),
            })
    return saved


def download_latest_matching(
    query: str,
    dest_dir: str | Path | None = None,
    extensions: list[str] | None = None,
) -> dict:
    """Find the single most recent thread matching the query and download its attachments."""
    hits = search(query, max_results=1)
    if not hits:
        return {"matched": None, "saved": []}
    top = hits[0]
    saved = download_thread_attachments(top["thread_id"], dest_dir, extensions)
    return {"matched": top, "saved": saved}
