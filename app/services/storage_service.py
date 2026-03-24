from app.core.clients import get_supabase


class StorageService:
    BUCKET = "documents"

    def upload(self, file_bytes: bytes, path: str) -> None:
        """Upload a PDF to Supabase Storage at the given path."""
        get_supabase().storage.from_(self.BUCKET).upload(
            path=path,
            file=file_bytes,
            file_options={"content-type": "application/pdf"},
        )

    def delete(self, path: str) -> None:
        """Delete a file from Supabase Storage."""
        get_supabase().storage.from_(self.BUCKET).remove([path])


storage_service = StorageService()
