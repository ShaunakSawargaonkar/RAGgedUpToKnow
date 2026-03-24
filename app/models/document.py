"""
This file defines the DocumentResponse schema.

It specifies the structure for document data in API responses.

Classes:

- DocumentResponse: Pydantic model with id, filename, chunk_count, created_at.

Use: Standardizes the format for document information returned by the API.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: UUID
    filename: str
    chunk_count: int
    created_at: datetime
