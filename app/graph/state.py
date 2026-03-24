"""
This file defines the state schema for the RAG pipeline.

It specifies the data structure passed between graph nodes.

Classes:

- RAGState: TypedDict with fields for question, document_id, user_id, retrieved_chunks, answer.

Use: Defines the state management for the Langgraph RAG workflow.
"""

from typing import TypedDict


class RAGState(TypedDict):
    question: str
    document_id: str
    user_id: str
    retrieved_chunks: list[dict]
    answer: str
