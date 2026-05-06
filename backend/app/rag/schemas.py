from dataclasses import dataclass, field
from typing import Any


@dataclass
class SourceDocument:
    """
    data/raw_docs içinden okunan ham dokümanı temsil eder.
    """

    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class DocumentChunk:
    """
    Embedding üretilecek ve Chroma'ya kaydedilecek chunk yapısı.
    """

    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ChunkingConfig:
    """
    Basit character-based chunk ayarları.

    Şimdilik token-based değil character-based kullanıyoruz.
    Çünkü daha kolay debug edilir ve dependency gerektirmez.
    """

    chunk_size: int = 2200
    chunk_overlap: int = 250
    min_chunk_size: int = 300