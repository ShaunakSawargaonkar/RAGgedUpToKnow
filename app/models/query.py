"""
This file defines query request and response schemas.

It specifies the contracts for query operations.

Classes:

- QueryRequest: Model for query input (question).

- SourceChunk: Model for retrieved text chunks.

- QueryResponse: Model for query output (answer, sources, document_id).

Use: Defines data structures for the query endpoint's input and output.
"""

from uuid import UUID

from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str


class SourceChunk(BaseModel):
    text: str
    chunk_index: int


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
    document_id: UUID
