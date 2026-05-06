from pathlib import Path
import sys

# Proje kökünden çalıştırmak için:
# python scripts/inspect_chunks.py

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_PATH = PROJECT_ROOT / "backend"

if str(BACKEND_PATH) not in sys.path:
    sys.path.insert(0, str(BACKEND_PATH))

from app.rag.chunker import chunk_documents
from app.rag.document_loader import load_documents
from app.rag.schemas import ChunkingConfig


def main() -> None:
    raw_docs_path = PROJECT_ROOT / "data" / "raw_docs"

    documents = load_documents(raw_docs_path)

    chunks = chunk_documents(
        documents,
        config=ChunkingConfig(
            chunk_size=2200,
            chunk_overlap=250,
            min_chunk_size=300,
        ),
    )

    print(f"Loaded documents: {len(documents)}")
    print(f"Created chunks: {len(chunks)}")
    print()

    for chunk in chunks[:5]:
        print("=" * 80)
        print("chunk_id:", chunk.metadata["chunk_id"])
        print("document:", chunk.metadata["document_name"])
        print("section:", chunk.metadata["section"])
        print("heading_path:", chunk.metadata["heading_path"])
        print("preview:", chunk.content[:350].replace("\n", " "))
        print()


if __name__ == "__main__":
    main()