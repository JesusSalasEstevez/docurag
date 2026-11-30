
import re

import numpy as np

from app.services.embedding_service import EmbeddingService


class SemanticChunkingService:

    def __init__(
        self,
        embedding_service: EmbeddingService,
        max_chunk_size: int = 1500,
        similarity_threshold: float = 0.65,
    ) -> None:

        self._embedding_service = embedding_service
        self._max_chunk_size = max_chunk_size
        self._similarity_threshold = similarity_threshold

    def split(
        self,
        paragraphs: list[str],
    ) -> list[str]:

        paragraphs = [
            paragraph.strip()
            for paragraph in paragraphs
            if paragraph and paragraph.strip()
        ]

        if not paragraphs:
            return []

        # Split exceptionally large paragraphs into sentences.
        paragraphs = self._split_large_paragraphs(
            paragraphs
        )

        embeddings = self._embedding_service.embed_documents(
            paragraphs
        )

        chunks = []
        current_paragraphs = [paragraphs[0]]
        current_size = len(paragraphs[0])

        for index in range(1, len(paragraphs)):

            paragraph = paragraphs[index]

            previous_embedding = np.array(
                embeddings[index - 1]
            )

            current_embedding = np.array(
                embeddings[index]
            )

            similarity = float(
                np.dot(
                    previous_embedding,
                    current_embedding,
                )
            )

            exceeds_size = (
                current_size + len(paragraph)
                > self._max_chunk_size
            )

            semantic_boundary = (
                similarity < self._similarity_threshold
            )

            if exceeds_size or semantic_boundary:

                chunks.append(
                    "\n\n".join(current_paragraphs)
                )

                current_paragraphs = [paragraph]
                current_size = len(paragraph)

            else:

                current_paragraphs.append(paragraph)
                current_size += len(paragraph)

        if current_paragraphs:
            chunks.append(
                "\n\n".join(current_paragraphs)
            )

        return chunks

    def _split_large_paragraphs(
        self,
        paragraphs: list[str],
    ) -> list[str]:

        result = []

        for paragraph in paragraphs:

            if len(paragraph) <= self._max_chunk_size:
                result.append(paragraph)
                continue

            sentences = re.split(
                r"(?<=[.!?])\s+",
                paragraph,
            )

            current = ""

            for sentence in sentences:

                if (
                    current
                    and len(current) + len(sentence)
                    > self._max_chunk_size
                ):
                    result.append(current.strip())
                    current = ""

                current += " " + sentence

            if current.strip():
                result.append(current.strip())

        return result
