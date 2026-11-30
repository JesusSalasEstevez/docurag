
from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentChunk:
    chunk_id: str
    document_id: str
    filename: str
    document_title: str
    page: int
    text: str
    section: str | None = None

    
