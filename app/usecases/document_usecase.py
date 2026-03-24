"""
This file contains the DocumentUseCase class, which orchestrates all operations involving documents.

It coordinates between PDF parsing, file storage, vector storage, and document repository services.

Methods:

- __init__: Initializes the use case with required services.

- upload: Parses, stores, embeds, and registers a PDF document.

- list: Lists all documents for a user.

- delete_one: Deletes a single document from all stores.

- delete_all: Deletes all documents for a user and returns the count.

Use: Handles business logic for document management in the RAG system.
"""

import uuid

from app.models.document import DocumentResponse
from app.services.protocols import DocumentRepository, FileStorage, PDFParser, VectorStore


class DocumentUseCase:
    """Orchestrates all operations involving documents.

    Routes call this instead of coordinating services directly.
    Each public method represents one complete business operation.
    """

    def __init__(
        self,
        pdf_parser: PDFParser,
        file_storage: FileStorage,
        vector_store: VectorStore,
        document_repo: DocumentRepository,
    ) -> None:
        self._pdf = pdf_parser
        self._storage = file_storage
        self._vectors = vector_store
        self._repo = document_repo

    async def upload(
        self, *, pdf_bytes: bytes, filename: str, user_id: str
    ) -> DocumentResponse:
        """Parse, store, embed, and register a PDF document."""
        chunks = self._pdf.extract_chunks(pdf_bytes)

        document_id = str(uuid.uuid4())
        storage_path = f"{user_id}/{document_id}/{filename}"

        self._storage.upload(pdf_bytes, storage_path)
        await self._vectors.upsert_chunks(chunks, document_id, user_id)

        return self._repo.create(
            id=document_id,
            user_id=user_id,
            filename=filename,
            storage_path=storage_path,
            chunk_count=len(chunks),
        )

    def list(self, user_id: str) -> list[DocumentResponse]:
        """List all documents for a user."""
        return self._repo.list_by_user(user_id)

    def delete_one(self, document_id: str, user_id: str) -> None:
        """Delete a single document from all stores."""
        row = self._repo.delete_by_id(document_id, user_id)
        if not row:
            return
        self._storage.delete(row["storage_path"])
        self._vectors.delete(document_id)

    def delete_all(self, user_id: str) -> int:
        """Delete all documents for a user. Returns count deleted."""
        docs = self._repo.delete_by_user(user_id)
        for doc in docs:
            self._storage.delete(doc["storage_path"])
            self._vectors.delete(doc["id"])
        return len(docs)
