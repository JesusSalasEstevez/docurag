from fastapi import APIRouter, HTTPException, Request

from app.models.query import (
    QueryRequest,
    QueryResponse,
    Source,
)
from app.services.retrieval_service import RetrievalService
from app.services.llm_service import LLMService


router = APIRouter()


@router.post(
    "/query",
    response_model=QueryResponse,
)
def query_documents(
    request: Request,
    body: QueryRequest,
) -> QueryResponse:

    retrieval_service: RetrievalService = (
        request.app.state.retrieval_service
    )

    llm_service: LLMService = (
        request.app.state.llm_service
    )

    try:
        # 1. Retrieve relevant document chunks
        results = retrieval_service.retrieve(
            question=body.question,
        )

        # 2. Generate grounded answer
        llm_result = llm_service.generate_answer(
            question=body.question,
            chunks=results,
        )

        # 3. Keep only the sources selected by the LLM
        selected_ids = set(llm_result["source_ids"])

        sources = [
            Source(
                id=chunk.chunk_id,
                document=chunk.filename,
                page=chunk.page,
                section=chunk.section,
                excerpt=chunk.content,
                relevance=round(
                    max(0.0, min(1.0, 1.0 - chunk.distance)),
                    4,
                ),
            )
            for chunk in results
            if chunk.chunk_id in selected_ids
        ]

        # 4. Return final response
        return QueryResponse(
            answer=llm_result["answer"],
            sources=sources,
            refused=llm_result["refused"],
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error