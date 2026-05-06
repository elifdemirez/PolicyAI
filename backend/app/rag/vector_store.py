from pathlib import Path
from typing import Any

import chromadb
from chromadb.api.models.Collection import Collection
from sentence_transformers import SentenceTransformer

from app.rag.schemas import DocumentChunk


DEFAULT_COLLECTION_NAME = "policypilot_docs"
DEFAULT_EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class ChromaVectorStore:
    """
    Chroma tabanlı vector store wrapper.

    Bu sınıf:
    - embedding modelini yükler
    - Chroma persistent client oluşturur
    - chunk'ları Chroma'ya yazar
    - semantic search yapar

    Not:
    Türkçe dokümanlarla çalıştığımız için multilingual bir embedding modeli seçiyoruz.
    """

    def __init__(
        self,
        persist_path: str | Path,
        collection_name: str = DEFAULT_COLLECTION_NAME,
        embedding_model_name: str = DEFAULT_EMBEDDING_MODEL,
    ) -> None:
        self.persist_path = Path(persist_path)
        self.persist_path.mkdir(parents=True, exist_ok=True)

        self.collection_name = collection_name
        self.embedding_model_name = embedding_model_name

        self.client = chromadb.PersistentClient(path=str(self.persist_path))

        self.collection: Collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={
                "description": "PolicyPilot AI enterprise policy document chunks"
            },
        )

        self.embedding_model = SentenceTransformer(self.embedding_model_name)

    def reset_collection(self) -> None:
        """
        Collection'ı silip yeniden oluşturur.

        Ingestion sırasında dokümanları baştan indexlemek istediğimizde kullanacağız.
        """

        try:
            self.client.delete_collection(name=self.collection_name)
        except Exception:
            pass

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={
                "description": "PolicyPilot AI enterprise policy document chunks"
            },
        )

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """
        Text listesini embedding vektörlerine dönüştürür.
        """

        if not texts:
            return []

        embeddings = self.embedding_model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=True,
        )

        return embeddings.tolist()

    @staticmethod
    def _clean_metadata(metadata: dict[str, Any]) -> dict[str, str | int | float | bool]:
        """
        Chroma metadata alanları sadece primitive değerler kabul eder.

        Bu yüzden None, list, dict gibi değerleri string'e çeviriyoruz.
        """

        cleaned: dict[str, str | int | float | bool] = {}

        for key, value in metadata.items():
            if value is None:
                continue

            if isinstance(value, (str, int, float, bool)):
                cleaned[key] = value
            else:
                cleaned[key] = str(value)

        return cleaned

    def add_chunks(self, chunks: list[DocumentChunk], batch_size: int = 64) -> None:
        """
        DocumentChunk listesini Chroma'ya ekler.
        """

        if not chunks:
            return

        for start_index in range(0, len(chunks), batch_size):
            batch = chunks[start_index : start_index + batch_size]

            ids = [chunk.metadata["chunk_id"] for chunk in batch]
            documents = [chunk.content for chunk in batch]
            metadatas = [self._clean_metadata(chunk.metadata) for chunk in batch]
            embeddings = self.embed_texts(documents)

            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
                embeddings=embeddings,
            )

    def search(
        self,
        query: str,
        top_k: int = 5,
        where: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Semantic search yapar.

        Dönüş formatı:
        [
            {
                "content": "...",
                "metadata": {...},
                "distance": 0.23,
                "score": 0.77
            }
        ]
        """

        query_embedding = self.embed_texts([query])[0]

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        output: list[dict[str, Any]] = []

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for document, metadata, distance in zip(documents, metadatas, distances):
            # Chroma cosine distance için küçük değer daha iyi.
            # Basit okunabilir skor üretelim.
            score = max(0.0, 1.0 - float(distance))

            output.append(
                {
                    "content": document,
                    "metadata": metadata,
                    "distance": float(distance),
                    "score": score,
                }
            )

        return output

    def count(self) -> int:
        """
        Collection içindeki toplam chunk sayısını döndürür.
        """

        return self.collection.count()