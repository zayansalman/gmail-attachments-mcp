"""Unit tests for pure functions in client.py — no network, no auth."""
import base64
from pathlib import Path

from gmail_attachments_mcp import client
from gmail_attachments_mcp.client import safe_filename, walk_attachment_parts


class TestSafeFilename:
    def test_basic(self):
        assert safe_filename("Hello World.pdf") == "Hello_World.pdf"

    def test_special_chars(self):
        assert safe_filename("a/b\\c:d*e?f") == "a_b_c_d_e_f"

    def test_keeps_extension(self):
        assert safe_filename("Invoice-Q1.pdf") == "Invoice-Q1.pdf"

    def test_truncates(self):
        result = safe_filename("a" * 200, max_len=10)
        assert len(result) == 10
        assert result == "aaaaaaaaaa"

    def test_strips_underscores(self):
        assert safe_filename("___abc___") == "abc"

    def test_empty_input(self):
        assert safe_filename(None) == ""
        assert safe_filename("") == ""

    def test_preserves_dots_dashes_underscores(self):
        assert safe_filename("my-file_v1.2.pdf") == "my-file_v1.2.pdf"


class TestWalkAttachmentParts:
    def test_flat_attachments(self):
        parts = [
            {"filename": "a.pdf", "body": {"attachmentId": "id1"}},
            {"filename": "", "body": {}},  # not an attachment
            {"filename": "b.docx", "body": {"attachmentId": "id2"}},
        ]
        out = list(walk_attachment_parts(parts))
        assert len(out) == 2
        assert out[0]["filename"] == "a.pdf"
        assert out[1]["filename"] == "b.docx"

    def test_nested_attachments(self):
        parts = [
            {
                "mimeType": "multipart/mixed",
                "parts": [
                    {"filename": "inner.pdf", "body": {"attachmentId": "x"}},
                ],
            }
        ]
        out = list(walk_attachment_parts(parts))
        assert len(out) == 1
        assert out[0]["filename"] == "inner.pdf"

    def test_skips_inline_without_attachment_id(self):
        parts = [
            {"filename": "logo.png", "body": {}},  # inline image with no attachmentId
            {"filename": "real.pdf", "body": {"attachmentId": "z"}},
        ]
        out = list(walk_attachment_parts(parts))
        assert len(out) == 1
        assert out[0]["filename"] == "real.pdf"

    def test_empty(self):
        assert list(walk_attachment_parts([])) == []
        assert list(walk_attachment_parts(None)) == []


class _FakeExecutable:
    def __init__(self, result):
        self._result = result

    def execute(self):
        return self._result


class _FakeMessages:
    def __init__(self, attachment_data: bytes):
        self._attachment_data = attachment_data

    def attachments(self):
        return self

    def get(self, userId, messageId, id):
        encoded = base64.urlsafe_b64encode(self._attachment_data).decode()
        return _FakeExecutable({"data": encoded})


class _FakeThreads:
    def __init__(self, thread):
        self._thread = thread

    def list(self, userId, q, maxResults):
        return _FakeExecutable({"threads": [{"id": self._thread["id"]}]})

    def get(self, userId, id, format):
        return _FakeExecutable(self._thread)


class _FakeService:
    """Mimics the subset of the Gmail API surface client.py calls."""

    def __init__(self, thread, attachment_data: bytes = b"zip-bytes"):
        self._threads = _FakeThreads(thread)
        self._messages = _FakeMessages(attachment_data)

    def users(self):
        return self

    def threads(self):
        return self._threads

    def messages(self):
        return self._messages


# A message whose payload is a bare single-part attachment (no "parts" key at
# all) — exactly how Google's DMARC aggregate report emails arrive.
SINGLE_PART_MESSAGE = {
    "id": "msg1",
    "payload": {
        "mimeType": "application/zip",
        "filename": "google.com!example.com!123!456.zip",
        "body": {"attachmentId": "att1"},
        "headers": [
            {"name": "Subject", "value": "DMARC report"},
            {"name": "From", "value": "noreply-dmarc-support@google.com"},
            {"name": "Date", "value": "Mon, 1 Jan 2026 00:00:00 +0000"},
        ],
    },
    "snippet": "report attached",
}

SINGLE_PART_THREAD = {"id": "thread1", "messages": [SINGLE_PART_MESSAGE]}


class TestSinglePartPayload:
    """Regression test: search()/download_thread_attachments() must find
    attachments on single-part messages with no top-level "parts" array."""

    def test_search_finds_single_part_attachment(self, monkeypatch):
        fake = _FakeService(SINGLE_PART_THREAD)
        monkeypatch.setattr(client, "service", lambda: fake)

        results = client.search("from:noreply-dmarc-support@google.com")

        assert len(results) == 1
        assert results[0]["attachment_count"] == 1
        assert results[0]["attachment_filenames"] == ["google.com!example.com!123!456.zip"]

    def test_download_finds_single_part_attachment(self, monkeypatch, tmp_path):
        fake = _FakeService(SINGLE_PART_THREAD, attachment_data=b"pk-zip-contents")
        monkeypatch.setattr(client, "service", lambda: fake)

        saved = client.download_thread_attachments("thread1", dest_dir=tmp_path)

        assert len(saved) == 1
        assert saved[0]["original_filename"] == "google.com!example.com!123!456.zip"
        assert Path(saved[0]["path"]).read_bytes() == b"pk-zip-contents"
