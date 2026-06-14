from typing import Any, Optional

from langchain.text_splitter import RecursiveCharacterTextSplitter

from memory.vector_store import VectorStore
from rag.embedding import EmbeddingProvider


class RAGRetriever:
    def __init__(
        self,
        vector_store: Optional[VectorStore] = None,
        embedding_provider: Optional[EmbeddingProvider] = None,
    ):
        self.vector_store = vector_store or VectorStore("aios_knowledge")
        self.embedding_provider = embedding_provider or EmbeddingProvider()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ".", " ", ""],
        )

    def chunk_document(self, text: str, metadata: Optional[dict[str, Any]] = None) -> list[dict[str, Any]]:
        chunks = self.text_splitter.split_text(text)
        return [
            {"text": chunk, "metadata": {"chunk_index": i, **(metadata or {})}}
            for i, chunk in enumerate(chunks)
        ]

    def index_document(
        self,
        text: str,
        user_id: str,
        metadata: Optional[dict[str, Any]] = None,
    ) -> list[str]:
        merged_meta = {"user_id": user_id, **(metadata or {})}
        chunks = self.chunk_document(text, merged_meta)

        embedded = self.embedding_provider.embed_chunks(chunks)
        texts, embeddings, metadatas = zip(*embedded) if embedded else ([], [], [])

        return self.vector_store.add_vectors(
            embeddings=list(embeddings),
            documents=list(texts),
            metadatas=list(metadatas),
        )

    def retrieve(
        self,
        query: str,
        user_id: str,
        k: int = 5,
    ) -> list[dict[str, Any]]:
        query_embedding = self.embedding_provider.embed_query(query)
        return self.vector_store.similarity_search(
            query_embedding=query_embedding,
            k=k,
            filter={"user_id": user_id},
        )

    def retrieve_with_scores(
        self,
        query: str,
        user_id: str,
        k: int = 5,
    ) -> list[dict[str, Any]]:
        return self.retrieve(query=query, user_id=user_id, k=k)


rag_retriever = RAGRetriever()
