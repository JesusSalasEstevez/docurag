
from typing import Any

from app.models.query import RetrievedChunk
from app.repositories.vector_store_repository import VectorStoreRepository
from app.services.embedding_service import EmbeddingService


class RetrievalService:

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store_repository: VectorStoreRepository,
    ) -> None:
        self._embedding_service = embedding_service
        self._vector_store_repository = vector_store_repository


    def retrieve(
        self,
        question: str,
        top_k: int = 5,
    ) -> list[RetrievedChunk]:

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        query_embedding = self._embedding_service.embed_query(
            question.strip()
        )

        results = self._vector_store_repository.search(
            query_embedding=query_embedding,
            limit=top_k,
        )

        return self._map_results(results)


    @staticmethod
    def _map_results(
        results: dict[str, Any]
    ) -> list[RetrievedChunk]:

        retrieved_chunks = []

        documents = results.get("documents", [[]])[0] or []
        metadatas = results.get("metadatas", [[]])[0] or []
        distances = results.get("distances", [[]])[0] or []
        ids = results.get("ids", [[]])[0] or []

        for chunk_id, document, metadata, distance in zip(
            ids, documents, metadatas, distances
        ):
            retrieved_chunks.append(
                RetrievedChunk(
                    chunk_id=chunk_id,
                    content=document,
                    document_id=metadata["document_id"],
                    filename=metadata["filename"],
                    document_title=metadata.get(
                        "document_title",
                        "",
                    ),
                    page=metadata["page"],
                    section=metadata.get("section", ""),
                    distance=distance,
                    source_type=metadata.get(
                        "source_type",
                        "technical_document"
                    ),
                )
            )

        return retrieved_chunks
