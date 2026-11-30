from dataclasses import dataclass

@dataclass(frozen=True)
class IngestionResult:
    document_id: str
    filename: str
    pages_processed: int
    chunks_created: int
    status: str