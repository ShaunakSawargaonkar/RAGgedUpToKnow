"""
This file implements document metadata repository using Supabase.

It manages document records in the database.

Classes:

- DocumentService: Implements DocumentRepository protocol.

Methods:

- create: Inserts new document record.

- get: Retrieves document by ID.

- list_by_user: Lists documents for a user.

- delete_by_id: Deletes document by ID.

- delete_by_user: Deletes all documents for a user.

Use: Persists and retrieves document metadata.
"""

from app.core.clients import get_supabase
from app.models.document import DocumentResponse


class DocumentService:
    TABLE = "documents"

    def create(
        self, *, id: str, user_id: str, filename: str, storage_path: str, chunk_count: int
    ) -> DocumentResponse:
        """Insert a document record and return it."""
        row = (
            get_supabase()
            .table(self.TABLE)
            .insert(
                {
                    "id": id,
                    "user_id": user_id,
                    "filename": filename,
                    "storage_path": storage_path,
                    "chunk_count": chunk_count,
                }
            )
            .execute()
        ).data[0]
        return DocumentResponse(**row)

    def get(self, document_id: str, user_id: str) -> DocumentResponse | None:
        """Fetch a single document owned by the user, or None if not found."""
        result = (
            get_supabase()
            .table(self.TABLE)
            .select("*")
            .eq("id", document_id)
            .eq("user_id", user_id)
            .execute()
        )
        return DocumentResponse(**result.data[0]) if result.data else None

    def list_by_user(self, user_id: str) -> list[DocumentResponse]:
        """Return all documents for a user, newest first."""
        result = (
            get_supabase()
            .table(self.TABLE)
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .execute()
        )
        return [DocumentResponse(**row) for row in result.data]

    def delete_by_id(self, document_id: str, user_id: str) -> dict | None:
        """Delete a single document by ID. Returns the raw row or None."""
        result = (
            get_supabase()
            .table(self.TABLE)
            .delete()
            .eq("id", document_id)
            .eq("user_id", user_id)
            .execute()
        )
        return result.data[0] if result.data else None

    def delete_by_user(self, user_id: str) -> list[dict]:
        """Delete all documents for a user. Returns the deleted rows."""
        result = (
            get_supabase()
            .table(self.TABLE)
            .delete()
            .eq("user_id", user_id)
            .execute()
        )
        return result.data


document_service = DocumentService()
