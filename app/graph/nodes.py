"""
This file defines individual nodes in the RAG workflow.

It contains functions for retrieval and generation steps.

Functions:

- retrieve: Queries vector store for relevant chunks.

- generate: Uses LLM to generate answer from chunks.

Use: Implements the core logic of the RAG pipeline as graph nodes.
"""

from langchain_core.messages import HumanMessage, SystemMessage

from app.core.clients import get_llm
from app.graph.state import RAGState
from app.services.vector_service import vector_service

_SYSTEM_PROMPT = (
    "You are a study assistant helping a student understand their book. "
    "Answer based ONLY on the provided context. "
    "If the context does not contain enough information, say so clearly. "
    "Be concise and optimised for exam preparation."
)


async def retrieve(state: RAGState) -> dict:
    """Node: fetch the most relevant chunks from the vector store."""
    chunks = await vector_service.search(
        query=state["question"],
        document_id=state["document_id"],
        user_id=state["user_id"],
    )
    return {"retrieved_chunks": chunks}


async def generate(state: RAGState) -> dict:
    """Node: build a grounded answer from retrieved chunks using Gemini."""
    context = "\n\n".join(
        f"[{i + 1}] {chunk['text']}"
        for i, chunk in enumerate(state["retrieved_chunks"])
    )
    messages = [
        SystemMessage(content=_SYSTEM_PROMPT),
        HumanMessage(content=f"Context:\n{context}\n\nQuestion: {state['question']}"),
    ]
    response = await get_llm().ainvoke(messages)
    return {"answer": response.content}
