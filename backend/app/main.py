
from contextlib import asynccontextmanager
import os

import chromadb
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import query, health

from app.dependencies import initialize_services


@asynccontextmanager
async def lifespan(app: FastAPI):
    services = initialize_services()

    app.state.retrieval_service = services["retrieval_service"]
    app.state.ingestion_service = services["ingestion_service"]
    app.state.llm_service = services["llm_service"]
    app.state.invoice_reader_service = services["invoice_reader_service"]
    app.state.invoice_indexing_service = services["invoice_indexing_service"]

    yield

    # 4. Cleanup
    del app.state.retrieval_service
    del app.state.ingestion_service
    del app.state.llm_service


app = FastAPI(
    title="RAG Document Assistant API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(query.router)
app.include_router(health.router)
