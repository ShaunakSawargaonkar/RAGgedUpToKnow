"""
This file defines custom HTTP exceptions for the API.

It provides standardized error responses with appropriate status codes.

Classes:

- UnauthorizedError: 401 for authentication failures.

- DocumentNotFoundError: 404 for missing documents.

- PDFProcessingError: 422 for PDF processing issues.

Use: Standardizes error handling across the API.
"""

from fastapi import HTTPException, status


class UnauthorizedError(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )


class DocumentNotFoundError(HTTPException):
    def __init__(self, document_id: str) -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document '{document_id}' not found.",
        )


class PDFProcessingError(HTTPException):
    def __init__(self, detail: str) -> None:
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"PDF processing error: {detail}",
        )
