"""
This file defines the FastAPI router for document-related endpoints.

It provides endpoints for uploading PDF documents and listing user documents.

Methods:

- upload_document: Handles PDF upload, validates file type and size, and processes the document.

- list_documents: Returns a list of documents for the current user.

Use: Exposes REST API endpoints for document management in the RAG application.
"""

from fastapi import APIRouter, Depends, File, Query, UploadFile, status

from app.api.deps import get_current_user, get_document_usecase
from app.core.config import settings
from app.core.exceptions import DocumentNotFoundError, PDFProcessingError
from app.models.document import DocumentResponse
from app.usecases.document_usecase import DocumentUseCase

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a PDF book and index it for querying",
)
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user),
    uc: DocumentUseCase = Depends(get_document_usecase),
) -> DocumentResponse:
    if file.content_type != "application/pdf":
        raise PDFProcessingError("Only PDF files are supported.")

    pdf_bytes = await file.read()

    if len(pdf_bytes) > settings.max_upload_bytes:
        raise PDFProcessingError("File exceeds the 50 MB size limit.")

    try:
        return await uc.upload(
            pdf_bytes=pdf_bytes, filename=file.filename, user_id=user_id
        )
    except ValueError as exc:
        raise PDFProcessingError(str(exc))


@router.get(
    "/",
    response_model=list[DocumentResponse],
    summary="List all documents uploaded by the current user",
)
def list_documents(
    user_id: str = Depends(get_current_user),
    uc: DocumentUseCase = Depends(get_document_usecase),
) -> list[DocumentResponse]:
    return uc.list(user_id)


@router.delete(
    "/",
    summary="Delete documents. Pass document_id to delete one, or omit to delete all user documents",
)
def delete_documents(
    document_id: str | None = Query(None, description="Specific document UUID to delete. Omit to delete all."),
    user_id: str = Depends(get_current_user),
    uc: DocumentUseCase = Depends(get_document_usecase),
) -> dict:
    if document_id:
        uc.delete_one(document_id, user_id)
        return {"deleted": 1}

    count = uc.delete_all(user_id)
    return {"deleted": count}
