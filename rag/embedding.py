from typing import Any, Optional

import numpy as np
from sentence_transformers import SentenceTransformer

from backend.config import get_settings

settings = get_settings()


class EmbeddingProvider:
    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or settings.embedding_model
        self._model: Optional[SentenceTransformer] = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_query(self, text: str) -> list[float]:
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        embeddings = self.model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()

    def embed_chunks(
        self, chunks: list[dict[str, Any]]
    ) -> list[tuple[str, list[float], dict[str, Any]]]:
        texts = [chunk["text"] for chunk in chunks]
        metadatas = [chunk.get("metadata", {}) for chunk in chunks]
        embeddings = self.embed_documents(texts)
        return list(zip(texts, embeddings, metadatas))


embedding_provider = EmbeddingProvider()
