
from collections import defaultdict

from app.models.document import ExtractedDocument
from app.models.chunk import DocumentChunk
from app.services.heading_detection_service import HeadingDetectionService
from app.services.semantic_chunking_service import SemanticChunkingService


class ChunkingService:

    def __init__(
        self,
        heading_detection_service: HeadingDetectionService,
        semantic_chunking_service: SemanticChunkingService,
    ) -> None:

        self._heading_detection_service = (
            heading_detection_service
        )

        self._semantic_chunking_service = (
            semantic_chunking_service
        )

    def split(
        self,
        document: ExtractedDocument,
    ) -> list[DocumentChunk]:

        elements = self._heading_detection_service.detect(document)
        # Group paragraphs by page and section.
        groups = defaultdict(list)

        for page, section, text in elements:
            groups[(page, section)].append(text)

        chunks = []

        chunk_index = 0

        for (page, section), paragraphs in groups.items():

            section_chunks = (
                self._semantic_chunking_service.split(
                    paragraphs
                )
            )

            for content in section_chunks:

                # Include the heading in the embedded content.
                chunk_text = (
                    f"Sección: {section}\n\n{content}"
                    if section
                    else content
                )

                chunks.append(
                    DocumentChunk(
                        chunk_id=(
                            f"{document.document_id}-"
                            f"page-{page}-"
                            f"chunk-{chunk_index}"
                        ),
                        document_id=document.document_id,
                        filename=document.filename,
                        page=page,
                        text=chunk_text,
                        section=section,
                    )
                )

                chunk_index += 1

        return chunks
