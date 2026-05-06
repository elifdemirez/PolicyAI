from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_PATH = PROJECT_ROOT / "backend"

if str(BACKEND_PATH) not in sys.path:
    sys.path.insert(0, str(BACKEND_PATH))

from app.rag.chunker import chunk_documents
from app.rag.document_loader import load_documents
from app.rag.schemas import ChunkingConfig
from app.rag.vector_store import ChromaVectorStore


def main() -> None:
    raw_docs_path = PROJECT_ROOT / "data" / "raw_docs"
    chroma_db_path = PROJECT_ROOT / "data" / "chroma_db"

    print("PolicyPilot AI document ingestion started.")
    print(f"Raw docs path: {raw_docs_path}")
    print(f"Chroma DB path: {chroma_db_path}")
    print()

    documents = load_documents(raw_docs_path)

    print(f"Loaded documents: {len(documents)}")

    chunks = chunk_documents(
        documents,
        config=ChunkingConfig(
            chunk_size=2200,
            chunk_overlap=250,
            min_chunk_size=300,
        ),
    )

    print(f"Created chunks: {len(chunks)}")

    vector_store = ChromaVectorStore(
        persist_path=chroma_db_path,
        collection_name="policypilot_docs",
    )

    print("Resetting Chroma collection...")
    vector_store.reset_collection()

    print("Adding chunks to Chroma...")
    vector_store.add_chunks(chunks)

    print()
    print("Ingestion completed successfully.")
    print(f"Total chunks in Chroma: {vector_store.count()}")


if __name__ == "__main__":
    main()