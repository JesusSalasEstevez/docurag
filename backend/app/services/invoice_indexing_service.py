
from typing import Any

from app.models.invoice import Invoice
from app.services.embedding_service import EmbeddingService
from app.repositories.vector_store_repository import VectorStoreRepository


class InvoiceIndexingService:

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store_repository: VectorStoreRepository,
        chunk_size: int = 1800,
    ) -> None:
        self._embedding_service = embedding_service
        self._vector_store_repository = vector_store_repository
        self._chunk_size = chunk_size

    def index_invoice(
        self,
        invoice_id: str,
        filename: str,
        invoice: Invoice,
        ocr_text: str,
    ) -> int:

        if not invoice_id:
            raise ValueError("Invoice ID cannot be empty.")

        if not ocr_text or not ocr_text.strip():
            raise ValueError("OCR text cannot be empty.")

        # 2. Split original OCR text into chunks.
        ocr_chunks = self._split_text(ocr_text)

        # 3. Combine structured data with OCR content.
        documents = [
            (
                f"Original invoice content:\n{chunk}"
            )
            for chunk in ocr_chunks
        ]

        # 4. Generate document embeddings.
        embeddings = self._embedding_service.embed_documents(
            documents
        )

        # 5. Generate deterministic chunk IDs and metadata.
        ids = [
            f"invoice:{invoice_id}:chunk:{index}"
            for index in range(len(documents))
        ]

        metadatas = [
            self._build_metadata(
                invoice_id=invoice_id,
                filename=filename,
                invoice=invoice,
                chunk_index=index,
            )
            for index in range(len(documents))
        ]

        # 6. Upsert into the existing Chroma collection.
        self._vector_store_repository.add_chunks(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        return len(documents)

    def _split_text(self, text: str) -> list[str]:
        """
        Split OCR text into chunks without cutting words.
        Prefer paragraph boundaries when possible.
        """

        text = text.strip()

        if len(text) <= self._chunk_size:
            return [text]

        paragraphs = [
            paragraph.strip()
            for paragraph in text.splitlines()
            if paragraph.strip()
        ]

        chunks = []
        current_chunk = ""

        for paragraph in paragraphs:

            if len(paragraph) > self._chunk_size:
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""

                for start in range(0, len(paragraph), self._chunk_size):
                    chunks.append(
                        paragraph[start:start + self._chunk_size]
                    )

                continue

            candidate = (
                f"{current_chunk}\n{paragraph}"
                if current_chunk
                else paragraph
            )

            if len(candidate) > self._chunk_size:
                chunks.append(current_chunk)
                current_chunk = paragraph
            else:
                current_chunk = candidate

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    @staticmethod
    def _build_metadata(
        invoice_id: str,
        filename: str,
        invoice: Invoice,
        chunk_index: int,
    ) -> dict[str, Any]:

        metadata = {
            "document_id": invoice_id,
            "invoice_id": invoice_id,
            "filename": filename,
            "page": 1,
            "section": "invoice",
            "source_type": "invoice",
            "chunk_index": chunk_index,
        }

        # Chroma metadata does not accept None values.
        if invoice.invoice_number.value:
            metadata["invoice_number"] = (
                invoice.invoice_number.value
            )

        if invoice.supplier_name.value:
            metadata["supplier_name"] = (
                invoice.supplier_name.value
            )

        if invoice.issue_date.value:
            metadata["issue_date"] = (
                invoice.issue_date.value
            )

        if invoice.total.value:
            metadata["total"] = invoice.total.value

        return metadata
