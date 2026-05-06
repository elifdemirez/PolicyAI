from pathlib import Path
from typing import Any

from app.rag.schemas import SourceDocument


SUPPORTED_EXTENSIONS = {".md", ".txt"}


def parse_simple_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """
    Markdown dosyasının başındaki basit YAML frontmatter kısmını parse eder.

    Örnek:

    ---
    document_id: kvkk_policy_v2
    title: KVKK ve Kişisel Veri Koruma Politikası
    version: 2.4
    ---

    Bu parser sadece basit "key: value" satırlarını destekler.
    Şimdilik PyYAML eklemiyoruz.
    """

    if not text.startswith("---"):
        return {}, text.strip()

    lines = text.splitlines()

    if len(lines) < 3:
        return {}, text.strip()

    end_index = None

    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end_index = index
            break

    if end_index is None:
        return {}, text.strip()

    metadata: dict[str, Any] = {}

    for line in lines[1:end_index]:
        clean_line = line.strip()

        if not clean_line:
            continue

        if clean_line.startswith("#"):
            continue

        if ":" not in clean_line:
            continue

        key, value = clean_line.split(":", 1)

        key = key.strip()
        value = value.strip().strip('"').strip("'")

        if key:
            metadata[key] = value

    body = "\n".join(lines[end_index + 1 :]).strip()

    return metadata, body


def extract_markdown_title(content: str) -> str | None:
    """
    Markdown içindeki ilk H1 başlığı bulur.

    Örnek:
    # KVKK ve Kişisel Veri Koruma Politikası
    """

    for line in content.splitlines():
        stripped = line.strip()

        if stripped.startswith("# "):
            return stripped.replace("# ", "", 1).strip()

    return None


def load_document(file_path: Path) -> SourceDocument:
    """
    Tek bir Markdown veya TXT dokümanını okur.
    """

    if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension: {file_path.suffix}")

    raw_text = file_path.read_text(encoding="utf-8")

    frontmatter, content = parse_simple_frontmatter(raw_text)

    metadata = {
        "document_name": file_path.name,
        "source_path": str(file_path),
        "file_extension": file_path.suffix.lower(),
    }

    metadata.update(frontmatter)

    if "title" not in metadata:
        detected_title = extract_markdown_title(content)

        if detected_title:
            metadata["title"] = detected_title

    if "document_id" not in metadata:
        metadata["document_id"] = file_path.stem

    return SourceDocument(content=content, metadata=metadata)


def load_documents(raw_docs_path: str | Path) -> list[SourceDocument]:
    """
    data/raw_docs gibi bir klasördeki desteklenen tüm dokümanları okur.
    """

    docs_path = Path(raw_docs_path)

    if not docs_path.exists():
        raise FileNotFoundError(f"Raw docs path does not exist: {docs_path}")

    if not docs_path.is_dir():
        raise NotADirectoryError(f"Raw docs path is not a directory: {docs_path}")

    documents: list[SourceDocument] = []

    for file_path in sorted(docs_path.iterdir()):
        if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            documents.append(load_document(file_path))

    return documents