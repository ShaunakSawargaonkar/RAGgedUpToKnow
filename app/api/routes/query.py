"""
This file defines the FastAPI router for document query endpoints.

It provides an endpoint for querying documents using the RAG pipeline.

Methods:

- query_document: Processes a query against a specific document and returns an answer with sources.

Use: Allows users to ask questions about uploaded documents and get AI-generated answers.
"""

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.exceptions import DocumentNotFoundError
from app.graph.rag_graph import rag_graph
from app.models.query import QueryRequest, QueryResponse, SourceChunk
from app.services.document_service import document_service

router = APIRouter(prefix="/documents", tags=["query"])


@router.post(
    "/{document_id}/query",
    response_model=QueryResponse,
    summary="Ask a question about one of your uploaded documents",
)
async def query_document(
    document_id: UUID,
    request: QueryRequest,
    user_id: str = Depends(get_current_user),
) -> QueryResponse:
    doc = document_service.get(str(document_id), user_id)
    if not doc:
        raise DocumentNotFoundError(str(document_id))

    state = await rag_graph.ainvoke(
        {
            "question": request.question,
            "document_id": str(document_id),
            "user_id": user_id,
            "retrieved_chunks": [],
            "answer": "",
        }
    )

    return QueryResponse(
        answer=state["answer"],
        document_id=document_id,
        sources=[
            SourceChunk(text=c["text"], chunk_index=c["chunk_index"])
            for c in state["retrieved_chunks"]
        ],
    )
