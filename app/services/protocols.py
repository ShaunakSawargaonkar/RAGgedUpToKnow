"""
This file defines abstract protocols/interfaces for services.

It provides contracts that allow service implementations to be swapped.

Protocols:

- PDFParser: Interface for PDF parsing.

- FileStorage: Interface for file storage.

- VectorStore: Interface for vector operations.

- DocumentRepository: Interface for document metadata.

Use: Enables dependency injection and abstraction of service implementations.
"""

"""Abstract service interfaces.

Define what each service can do, not how it does it.
Implementations can be swapped without changing business logic.
"""

from typing import Protocol

from app.models.document import DocumentResponse


class PDFParser(Protocol):
    def extract_chunks(self, pdf_bytes: bytes) -> list[str]: ...


class FileStorage(Protocol):
    def upload(self, file_bytes: bytes, path: str) -> None: ...
    def delete(self, path: str) -> None: ...


class VectorStore(Protocol):
    async def upsert_chunks(
        self, chunks: list[str], document_id: str, user_id: str
    ) -> None: ...

    async def search(
        self, query: str, document_id: str, user_id: str
    ) -> list[dict]: ...

    def delete(self, document_id: str) -> None: ...


class DocumentRepository(Protocol):
    def create(
        self, *, id: str, user_id: str, filename: str, storage_path: str, chunk_count: int
    ) -> DocumentResponse: ...

    def get(self, document_id: str, user_id: str) -> DocumentResponse | None: ...

    def list_by_user(self, user_id: str) -> list[DocumentResponse]: ...

    def delete_by_id(self, document_id: str, user_id: str) -> dict | None: ...

    def delete_by_user(self, user_id: str) -> list[dict]: ...
