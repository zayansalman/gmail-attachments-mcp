"""MCP server: exposes Gmail attachment tools via stdio for Claude Code, Claude Desktop, etc."""
from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from . import client
from .auth import GmailAuthError

mcp = FastMCP("gmail-attachments")


def _err(msg: str) -> str:
    return json.dumps({"error": msg}, indent=2)


@mcp.tool()
def gmail_search(query: str, max_results: int = 10) -> str:
    """Search Gmail threads. Returns thread summaries with attachment filenames as JSON.

    Args:
        query: Gmail search syntax (e.g. 'has:attachment newer_than:7d from:hr@example.com').
               Supports all Gmail operators: from:, to:, subject:, has:attachment, newer_than:,
               older_than:, filename:, label:, in:, etc.
        max_results: Max threads to return. Clamped to [1, 50]. Default 10.

    Returns:
        JSON array of {thread_id, subject, sender, date, snippet, message_count,
        attachment_count, attachment_filenames}. Pass thread_id to
        gmail_download_thread_attachments to fetch bytes.
    """
    try:
        return json.dumps(client.search(query, max_results=max_results), indent=2)
    except GmailAuthError as e:
        return _err(str(e))


@mcp.tool()
def gmail_download_thread_attachments(
    thread_id: str,
    dest_dir: str | None = None,
    extensions: list[str] | None = None,
) -> str:
    """Download every attachment from a Gmail thread to disk.

    Args:
        thread_id: Gmail thread ID (obtain from gmail_search).
        dest_dir: Local directory to save into. Created if missing. '~' is expanded.
                  If omitted, uses $GMAIL_MCP_DEFAULT_DEST_DIR or ~/Downloads.
        extensions: Optional file-extension filter (case-insensitive), e.g. ['.pdf', '.docx'].

    Returns:
        JSON array of saved files with {path, size_bytes, mime_type, original_filename,
        from_, subject, date}.
    """
    try:
        return json.dumps(
            client.download_thread_attachments(thread_id, dest_dir, extensions), indent=2
        )
    except GmailAuthError as e:
        return _err(str(e))


@mcp.tool()
def gmail_download_latest_matching(
    query: str,
    dest_dir: str | None = None,
    extensions: list[str] | None = None,
) -> str:
    """Find the most recent thread matching the query and download its attachments.

    Args:
        query: Gmail search syntax.
        dest_dir: Local directory. Defaults to $GMAIL_MCP_DEFAULT_DEST_DIR or ~/Downloads.
        extensions: Optional file-extension filter.

    Returns:
        JSON {matched: thread-summary | null, saved: [files]}.
    """
    try:
        return json.dumps(
            client.download_latest_matching(query, dest_dir, extensions), indent=2
        )
    except GmailAuthError as e:
        return _err(str(e))


def main() -> None:
    """Entry point for the MCP server (stdio transport)."""
    mcp.run()


if __name__ == "__main__":
    main()
