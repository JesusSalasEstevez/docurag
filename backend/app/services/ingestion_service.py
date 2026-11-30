
import logging
from pathlib import Path

from app.models.ingestion import IngestionResult
from app.services.pdf_extraction_service import PDFExtractionService
from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.repositories.vector_store_repository import VectorStoreRepository


logger = logging.getLogger(__name__)


class IngestionService:

    def __init__(
        self,
        pdf_extraction_service: PDFExtractionService,
        chunking_service: ChunkingService,
        embedding_service: EmbeddingService,
        vector_store_repository: VectorStoreRepository,
    ) -> None:
        self._pdf_extraction_service = pdf_extraction_service
        self._chunking_service = chunking_service
        self._embedding_service = embedding_service
        self._vector_store_repository = vector_store_repository

    def ingest(self, file_path: Path) -> IngestionResult:
        """
        Extract, chunk, embed and index a PDF document.
        """

        # 1. Extract PDF content
        extracted_document = self._pdf_extraction_service.extract(
            file_path
        )

        # 2. Split document into chunks
        chunks = self._chunking_service.split(extracted_document)

        if not chunks:
            raise ValueError(
                f"No chunks generated for {file_path.name}"
            )

        # 3. Generate embeddings
        texts = [chunk.text for chunk in chunks]

        embeddings = self._embedding_service.embed_documents(texts)

        if len(embeddings) != len(chunks):
            raise RuntimeError(
                "Number of embeddings does not match number of chunks."
            )

        logger.info(
            "Generated %d embeddings with %d dimensions",
            len(embeddings),
            len(embeddings[0]),
        )

        # 4. Prepare vector store data
        ids = [chunk.chunk_id for chunk in chunks]

        metadatas = [
            {
                "document_id": chunk.document_id,
                "filename": chunk.filename,
                "document_title": chunk.document_title,
                "page": chunk.page,
                "section": chunk.section or "",
            }
            for chunk in chunks
        ]

        # 5. Persist chunks and embeddings, replacing any previous
        # version of this document so no stale chunks remain.
        self._vector_store_repository.delete_document(
            extracted_document.document_id
        )

        self._vector_store_repository.add_chunks(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        return IngestionResult(
            document_id=extracted_document.document_id,
            filename=extracted_document.filename,
            pages_processed=len(extracted_document.pages),
            chunks_created=len(chunks),
            status="success",
        )
