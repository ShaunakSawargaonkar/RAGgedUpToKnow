"""
This file provides dependency injection functions for FastAPI routes.

It handles authentication and service injection for route handlers.

Functions:

- get_current_user(): Extracts and validates JWT token for user authentication.

- get_document_usecase(): Assembles and returns the DocumentUseCase instance.

Use: Enables dependency injection in FastAPI routes for authentication and business logic.
"""

import logging

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.core.config import settings
from app.core.exceptions import UnauthorizedError
from app.services.document_service import document_service
from app.services.pdf_service import pdf_service
from app.services.storage_service import storage_service
from app.services.vector_service import vector_service
from app.usecases.document_usecase import DocumentUseCase

logger = logging.getLogger(__name__)

# ------------------------------------------------------------------ #
# DEV MODE: set DEV_USER_ID in .env to bypass JWT auth during testing.
# Remove / unset it before deploying to production.
# ------------------------------------------------------------------ #
_DEV_USER_ID = getattr(settings, "dev_user_id", None)

_bearer = HTTPBearer(auto_error=not bool(_DEV_USER_ID))


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> str:
    """Return the authenticated user_id.

    In development (DEV_USER_ID set in .env), skips token verification.
    In production, validates the Supabase-issued JWT.
    """
    if _DEV_USER_ID:
        return _DEV_USER_ID

    if not credentials:
        raise UnauthorizedError()

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.supabase_jwt_secret,
            algorithms=["HS256"],
            options={"verify_aud": False, "verify_exp": True},
        )
        user_id: str | None = payload.get("sub")
        if not user_id:
            raise UnauthorizedError()
        return user_id
    except JWTError as exc:
        logger.warning("JWT validation failed: %s", exc)
        raise UnauthorizedError()


def get_document_usecase() -> DocumentUseCase:
    """Assemble the DocumentUseCase with concrete service implementations."""
    return DocumentUseCase(
        pdf_parser=pdf_service,
        file_storage=storage_service,
        vector_store=vector_service,
        document_repo=document_service,
    )
