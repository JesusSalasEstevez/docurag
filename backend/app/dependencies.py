
import os

from app.repositories.vector_store_repository import VectorStoreRepository
from app.services.pdf_extraction_service import PDFExtractionService
from app.services.heading_detection_service import HeadingDetectionService
from app.services.semantic_chunking_service import SemanticChunkingService
from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.services.ingestion_service import IngestionService
from app.services.retrieval_service import RetrievalService
from app.services.llm_service import LLMService
from app.services.invoice_reader_service import InvoiceReaderService
from app.services.invoice_validation_service import InvoiceValidationService
from app.services.invoice_ocr_service import InvoiceOCRService
from app.services.invoice_extraction_service import InvoiceExtractionService
from app.services.invoice_indexing_service import InvoiceIndexingService


def initialize_services() -> dict:
    # 1. Initialize embedding service
    embedding_service = EmbeddingService(
        model_name=os.getenv(
            "EMBEDDING_MODEL",
            "intfloat/multilingual-e5-small",
        ),
        device=os.getenv("EMBEDDING_DEVICE", "cpu"),
        batch_size=int(os.getenv("EMBEDDING_BATCH_SIZE", "32")),
    )

    # 2. Initialize heading detection service
    heading_detection_service = HeadingDetectionService()

    # 3. Initialize semantic chunking service
    semantic_chunking_service = SemanticChunkingService(
        embedding_service=embedding_service,
        max_chunk_size=int(os.getenv("MAX_CHUNK_SIZE", "1500")),
        similarity_threshold=float(
            os.getenv("SEMANTIC_SIMILARITY_THRESHOLD", "0.65")
        ),
    )

    # 4. Initialize chunking service
    chunking_service = ChunkingService(
        heading_detection_service=heading_detection_service,
        semantic_chunking_service=semantic_chunking_service,
    )

    # 5. Initialize vector store repository
    vector_store_repository = VectorStoreRepository(
        persist_directory=os.getenv(
            "CHROMA_PATH",
            "/app/data/chroma",
        ),
    )

    # 6. Initialize LLM service
    llm_service = LLMService(
        model=os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://ollama:11434"),
    )

    # 7. Initialize invoice services

    ocr_service = InvoiceOCRService()

    extraction_service = InvoiceExtractionService()

    validation_service = InvoiceValidationService()
    

    invoice_reader_service = InvoiceReaderService(
        ocr_service=ocr_service,
        extraction_service=extraction_service,
        validation_service=validation_service
    )

    invoice_indexing_service = InvoiceIndexingService(
        embedding_service=embedding_service,
        vector_store_repository=vector_store_repository,
    )


    # 8. Initialize application services
    return {
        "retrieval_service": RetrievalService(
            embedding_service=embedding_service,
            vector_store_repository=vector_store_repository,
        ),
        "ingestion_service": IngestionService(
            pdf_extraction_service=PDFExtractionService(),
            chunking_service=chunking_service,
            embedding_service=embedding_service,
            vector_store_repository=vector_store_repository,
        ),
        "llm_service": llm_service,
        "invoice_reader_service": invoice_reader_service,
        "invoice_indexing_service": invoice_indexing_service,
        "vector_store_repository": vector_store_repository,
    }