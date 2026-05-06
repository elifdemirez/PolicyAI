import re
from typing import Iterable

from app.rag.schemas import ChunkingConfig, DocumentChunk, SourceDocument


HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def slugify(value: str) -> str:
    """
    chunk_id üretmek için basit slug oluşturur.
    """

    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9ğüşöçıİĞÜŞÖÇ]+", "_", value)
    value = value.strip("_")

    return value or "document"


def split_markdown_by_headings(content: str) -> list[dict[str, str]]:
    """
    Markdown dokümanını başlıklara göre section'lara ayırır.

    Her section şunları içerir:

    - heading
    - heading_path
    - text

    heading_path citation için çok işe yarayacak.
    """

    sections: list[dict[str, str]] = []
    heading_stack: list[tuple[int, str]] = []

    current_heading = "Document Start"
    current_heading_path = "Document Start"
    current_lines: list[str] = []

    def flush_current_section() -> None:
        text = "\n".join(current_lines).strip()

        if text:
            sections.append(
                {
                    "heading": current_heading,
                    "heading_path": current_heading_path,
                    "text": text,
                }
            )

    for line in content.splitlines():
        match = HEADING_PATTERN.match(line)

        if match:
            flush_current_section()
            current_lines = [line]

            level = len(match.group(1))
            heading = match.group(2).strip()

            while heading_stack and heading_stack[-1][0] >= level:
                heading_stack.pop()

            heading_stack.append((level, heading))

            current_heading = heading
            current_heading_path = " > ".join(item[1] for item in heading_stack)
        else:
            current_lines.append(line)

    flush_current_section()

    return sections


def split_text_with_overlap(
    text: str,
    chunk_size: int,
    chunk_overlap: int,
    min_chunk_size: int,
) -> list[str]:
    """
    Uzun text'i overlap kullanarak parçalara böler.

    Şimdilik karakter sayısına göre bölüyoruz.
    Sonra token-based chunking'e geçebiliriz.
    """

    clean_text = text.strip()

    if not clean_text:
        return []

    if len(clean_text) <= chunk_size:
        return [clean_text]

    chunks: list[str] = []
    start = 0

    while start < len(clean_text):
        end = start + chunk_size
        chunk = clean_text[start:end].strip()

        # Paragrafın ortasından kesmemeye çalışıyoruz.
        if end < len(clean_text):
            last_paragraph_break = chunk.rfind("\n\n")

            if last_paragraph_break > min_chunk_size:
                chunk = chunk[:last_paragraph_break].strip()
                end = start + last_paragraph_break

        if len(chunk) >= min_chunk_size:
            chunks.append(chunk)

        if end >= len(clean_text):
            break

        start = max(0, end - chunk_overlap)

    return chunks


def chunk_document(
    document: SourceDocument,
    config: ChunkingConfig | None = None,
) -> list[DocumentChunk]:
    """
    Tek bir SourceDocument'i heading-aware chunk'lara böler.
    """

    config = config or ChunkingConfig()

    document_name = document.metadata.get("document_name", "unknown_document")
    document_id = document.metadata.get("document_id", document_name)

    document_slug = slugify(str(document_id).replace(".md", ""))

    sections = split_markdown_by_headings(document.content)

    chunks: list[DocumentChunk] = []
    chunk_index = 0

    for section in sections:
        section_chunks = split_text_with_overlap(
            text=section["text"],
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            min_chunk_size=config.min_chunk_size,
        )

        for section_chunk in section_chunks:
            chunk_id = f"{document_slug}_{chunk_index:04d}"

            metadata = dict(document.metadata)
            metadata.update(
                {
                    "chunk_id": chunk_id,
                    "chunk_index": chunk_index,
                    "section": section["heading"],
                    "heading_path": section["heading_path"],
                    "document_name": document_name,
                }
            )

            chunks.append(
                DocumentChunk(
                    content=section_chunk,
                    metadata=metadata,
                )
            )

            chunk_index += 1

    return chunks


def chunk_documents(
    documents: Iterable[SourceDocument],
    config: ChunkingConfig | None = None,
) -> list[DocumentChunk]:
    """
    Birden fazla dokümanı chunk'lara böler.
    """

    all_chunks: list[DocumentChunk] = []

    for document in documents:
        all_chunks.extend(chunk_document(document, config=config))

    return all_chunks