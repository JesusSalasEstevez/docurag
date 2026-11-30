
from typing import Sequence

from sentence_transformers import SentenceTransformer


class EmbeddingService:
    """
    Generates normalized embeddings using a multilingual E5 model.

    Documents must use the 'passage:' prefix.
    Queries must use the 'query:' prefix.
    """

    def __init__(
        self,
        model_name: str = "intfloat/multilingual-e5-small",
        device: str = "cpu",
        batch_size: int = 32,
        max_seq_length: int = 512,
    ) -> None:
        self._model = SentenceTransformer(
            model_name,
            device=device,
        )

        self._model.max_seq_length = max_seq_length
        self._batch_size = batch_size

    def embed_documents(
        self,
        documents: Sequence[str],
    ) -> list[list[float]]:
        """Generate embeddings for document chunks."""

        texts = self._validate_texts(documents)

        passages = [
            f"passage: {text}"
            for text in texts
        ]

        return self._encode(passages)

    def embed_query(self, query: str) -> list[float]:
        """Generate an embedding for a user query."""

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        queries = [f"query: {query.strip()}"]

        return self._encode(queries)[0]

    def _encode(self, texts: list[str]) -> list[list[float]]:
        embeddings = self._model.encode(
            texts,
            batch_size=self._batch_size,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

        return embeddings.tolist()

    @staticmethod
    def _validate_texts(texts: Sequence[str]) -> list[str]:
        if not texts:
            raise ValueError("Documents cannot be empty.")

        normalized_texts = [
            text.strip()
            for text in texts
            if text and text.strip()
        ]

        if len(normalized_texts) != len(texts):
            raise ValueError(
                "Documents cannot contain empty texts."
            )

        return normalized_texts
