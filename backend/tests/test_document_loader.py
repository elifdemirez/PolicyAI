from pathlib import Path

from app.rag.document_loader import load_document, parse_simple_frontmatter


def test_parse_simple_frontmatter():
    text = """---
document_id: kvkk_policy_v2
title: KVKK Politikası
risk_level: high
---

# KVKK Politikası

İçerik.
"""

    metadata, body = parse_simple_frontmatter(text)

    assert metadata["document_id"] == "kvkk_policy_v2"
    assert metadata["title"] == "KVKK Politikası"
    assert metadata["risk_level"] == "high"
    assert "# KVKK Politikası" in body


def test_load_document(tmp_path: Path):
    file_path = tmp_path / "sample_policy.md"

    file_path.write_text(
        """---
document_id: sample_policy_v1
title: Sample Policy
---

# Sample Policy

Test content.
""",
        encoding="utf-8",
    )

    document = load_document(file_path)

    assert document.metadata["document_name"] == "sample_policy.md"
    assert document.metadata["document_id"] == "sample_policy_v1"
    assert document.metadata["title"] == "Sample Policy"
    assert "Test content" in document.content