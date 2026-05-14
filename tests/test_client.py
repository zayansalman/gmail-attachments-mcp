"""Unit tests for pure functions in client.py — no network, no auth."""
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
