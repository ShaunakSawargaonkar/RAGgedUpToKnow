"""
This file contains the VectorService class, which handles vector embeddings and vector database operations.

It uses Google GenAI for embedding text chunks and Pinecone for storing and querying vectors.

Methods:

- _embed: Embeds a batch of texts using Google GenAI API.

- upsert_chunks: Embeds text chunks and stores them in Pinecone with document namespace.

- search: Queries for top-K similar chunks in a document namespace.

- delete: Deletes all vectors in a document's namespace.

Use: Provides vector search functionality for retrieving relevant document chunks in the RAG system.
"""

from pinecone.exceptions import NotFoundException

from app.core.clients import get_google_client, get_pinecone_index
from app.core.config import settings


class VectorService:
    async def _embed(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of texts using the Google GenAI v1 API."""
        response = await get_google_client().aio.models.embed_content(
            model=settings.embedding_model,
            contents=texts,
        )
        return [e.values for e in response.embeddings]

    async def upsert_chunks(
        self, chunks: list[str], document_id: str, user_id: str
    ) -> None:
        """Embed text chunks and upsert them into Pinecone, namespaced by document."""
        embeddings = await self._embed(chunks)
        vectors = [
            {
                "id": f"{document_id}_chunk_{i}",
                "values": emb,
                "metadata": {
                    "text": chunk,
                    "chunk_index": i,
                },
            }
            for i, (chunk, emb) in enumerate(zip(chunks, embeddings))
        ]
        get_pinecone_index().upsert(vectors=vectors, namespace=document_id)

    async def search(
        self, query: str, document_id: str, user_id: str
    ) -> list[dict]:
        """Retrieve top-K chunks for a query, scoped to a document namespace."""
        query_emb = (await self._embed([query]))[0]
        results = get_pinecone_index().query(
            vector=query_emb,
            top_k=settings.retrieval_top_k,
            namespace=document_id,
            include_metadata=True,
        )
        return [m.metadata for m in results.matches]

    def delete(self, document_id: str) -> None:
        """Delete all vectors in a document's namespace. No-op if namespace doesn't exist."""
        try:
            get_pinecone_index().delete(delete_all=True, namespace=document_id)
        except NotFoundException:
            pass


vector_service = VectorService()
