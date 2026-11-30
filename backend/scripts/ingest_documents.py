
import logging
from pathlib import Path

from app.repositories.vector_store_repository import VectorStoreRepository
from app.services.pdf_extraction_service import PDFExtractionService
from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.services.ingestion_service import IngestionService
from app.services.heading_detection_service import HeadingDetectionService
from app.services.semantic_chunking_service import SemanticChunkingService


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

DOCUMENTS_PATH = Path("/app/documents")
CHROMA_PATH = "/app/data/chroma"


def main() -> None:
    # 1. Find PDF documents
    pdf_files = sorted(DOCUMENTS_PATH.glob("*.pdf"))

    if not pdf_files:
        raise RuntimeError(
            f"No PDF documents found in {DOCUMENTS_PATH}"
        )

    logger.info("Found %d PDF documents", len(pdf_files))

    logger.info("Ingestion completed.")

    # 1. Initialize embedding service
    embedding_service = EmbeddingService()

    # 2. Initialize heading detection service
    heading_detection_service = HeadingDetectionService()

    # 3. Initialize semantic chunking service
    semantic_chunking_service = SemanticChunkingService(
        embedding_service=embedding_service,
    )

    # 4. Initialize chunking service
    chunking_service = ChunkingService(
        heading_detection_service=heading_detection_service,
        semantic_chunking_service=semantic_chunking_service,
    )

    # 5. Initialize ingestion service
    ingestion_service = IngestionService(
        pdf_extraction_service=PDFExtractionService(),
        chunking_service=chunking_service,
        embedding_service=embedding_service,
        vector_store_repository=VectorStoreRepository(
            persist_directory=CHROMA_PATH,
        ),
    )
    # 4. Ingest all documents
    for pdf_file in pdf_files:
        try:
            logger.info("Ingesting %s", pdf_file.name)

            result = ingestion_service.ingest(pdf_file)

            logger.info(
                "Successfully ingested %s: %d pages, %d chunks",
                result.filename,
                result.pages_processed,
                result.chunks_created,
            )

        except Exception:
            logger.exception(
                "Failed to ingest document: %s",
                pdf_file.name,
            )
            raise


if __name__ == "__main__":
    main()
