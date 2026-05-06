from app.rag.chunker import chunk_document, split_markdown_by_headings
from app.rag.schemas import ChunkingConfig, SourceDocument


def test_split_markdown_by_headings():
    content = """# Main Title

Intro text.

## Section A

Section A text.

## Section B

Section B text.
"""

    sections = split_markdown_by_headings(content)

    headings = [section["heading"] for section in sections]

    assert "Main Title" in headings
    assert "Section A" in headings
    assert "Section B" in headings


def test_chunk_document_adds_metadata():
    document = SourceDocument(
        content="""# Test Policy

Intro.

## Risk Rules

This is a risk rule section with enough text to be chunked.
""",
        metadata={
            "document_name": "test_policy.md",
            "document_id": "test_policy_v1",
            "title": "Test Policy",
        },
    )

    chunks = chunk_document(
        document,
        config=ChunkingConfig(
            chunk_size=500,
            chunk_overlap=50,
            min_chunk_size=20,
        ),
    )

    assert len(chunks) >= 1
    assert chunks[0].metadata["document_name"] == "test_policy.md"
    assert "chunk_id" in chunks[0].metadata
    assert "section" in chunks[0].metadata
    assert "heading_path" in chunks[0].metadata