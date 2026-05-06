from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_PATH = PROJECT_ROOT / "backend"

if str(BACKEND_PATH) not in sys.path:
    sys.path.insert(0, str(BACKEND_PATH))

from app.rag.vector_store import ChromaVectorStore


def main() -> None:
    chroma_db_path = PROJECT_ROOT / "data" / "chroma_db"

    vector_store = ChromaVectorStore(
        persist_path=chroma_db_path,
        collection_name="policypilot_docs",
    )

    print(f"Total chunks in Chroma: {vector_store.count()}")
    print()

    while True:
        query = input("Soru yaz, çıkmak için q: ").strip()

        if query.lower() in {"q", "quit", "exit"}:
            break

        results = vector_store.search(query=query, top_k=5)

        print()
        print("=" * 100)

        for index, result in enumerate(results, start=1):
            metadata = result["metadata"]

            print(f"{index}. Score: {result['score']:.4f}")
            print("Document:", metadata.get("document_name"))
            print("Section:", metadata.get("section"))
            print("Heading Path:", metadata.get("heading_path"))
            print("Chunk ID:", metadata.get("chunk_id"))
            print("Preview:", result["content"][:500].replace("\n", " "))
            print("-" * 100)

        print()


if __name__ == "__main__":
    main()