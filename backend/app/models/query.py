
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(
        min_length=1,
        description="Natural language question.",
    )
    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Maximum number of chunks to retrieve.",
    )

class RetrievedChunk(BaseModel):
    chunk_id: str
    content: str
    document_id: str
    filename: str
    document_title: str = ""
    page: int
    section: str = ""
    distance: float
    source_type: str = "technical_document"


class Source(BaseModel):
    id: str
    document: str
    page: int
    section: str | None = None
    excerpt: str
    relevance: float


class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]
    refused: bool
