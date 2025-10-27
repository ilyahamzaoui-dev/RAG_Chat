import hmac
from typing import Annotated

import redis.asyncio as redis
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from fastapi_limiter import FastAPILimiter
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.message_service import MessageService
from app.services.session_service import SessionService

from .config import settings
from .database import AsyncSessionLocal


# --- 1. Database Session Dependency (Generator) ---

async def get_db():
    """Provides a transactional async database session using yield."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

# --- 2. API Key Dependency ---

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=True)


def get_api_key(api_key: str = Security(api_key_header)):
    """Validates the provided API key against the expected key in settings."""
    expected_key = settings.API_KEY

    if not hmac.compare_digest(api_key, expected_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return api_key

# --- 3. Service Dependencies ---

def get_session_service(
    db: Annotated[AsyncSession, Depends(get_db)],
    api_key: Annotated[str, Depends(get_api_key)]
):
    """Provides SessionService instance."""
    return SessionService(db=db, user_id=api_key)


def get_message_service(
    db: Annotated[AsyncSession, Depends(get_db)],
    api_key: Annotated[str, Depends(get_api_key)]
):
    """Provides MessageService instance."""
    return MessageService(db=db, user_id=api_key)

# --- 4. Type Aliases ---

DbSession = Annotated[AsyncSession, Depends(get_db)]
DbApiKey = Annotated[str, Depends(get_api_key)]
SessionServiceDep = Annotated[SessionService, Depends(get_session_service)]
MessageServiceDep = Annotated[MessageService, Depends(get_message_service)]
