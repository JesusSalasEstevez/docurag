from typing import Any

import chromadb


class VectorStoreRepository:

    def __init__(self, persist_directory: str):
        self._client = chromadb.PersistentClient(
            path=persist_directory
        )

        self._collection = self._client.get_or_create_collection(
            name="technical_documents_v1",
            metadata={
                "hnsw:space": "cosine",
                "embedding_model": "intfloat/multilingual-e5-small",
            },
        )

    def add_chunks(
        self,
        ids: list[str],
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
    ) -> None:

        self._collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def delete_document(self, document_id: str) -> None:
        """Remove every chunk belonging to the given document."""

        self._collection.delete(
            where={"document_id": document_id}
        )

    def exists(self, chunk_id: str) -> bool:
        """Return True if a chunk with the given ID is already indexed."""

        result = self._collection.get(ids=[chunk_id], include=[])

        return bool(result.get("ids"))

    def search(
        self,
        query_embedding: list[float],
        limit: int = 5,
    ) -> dict:

        search_params = {
            "query_embeddings": [query_embedding],
            "n_results": limit,
            "include": [
                "documents",
                "metadatas",
                "distances",
            ],
        }

        return self._collection.query(**search_params)
