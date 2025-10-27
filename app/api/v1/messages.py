from fastapi import APIRouter, Depends, status

from app import schemas
from app.core.dependencies import MessageServiceDep
from app.core.pagination import PaginatedResponse, get_pagination_params

router = APIRouter(prefix="/sessions/{session_id}/messages", tags=["v1 Messages"])


@router.post("", response_model=schemas.Message, status_code=status.HTTP_201_CREATED)
async def create_message(
    session_id: int,
    message: schemas.MessageBase,
    service: MessageServiceDep,
):
    """Add a message to a session."""
    return await service.create_message(session_id, message)

@router.get("", response_model=PaginatedResponse[schemas.Message])
async def get_messages(
    session_id: int,
    service: MessageServiceDep,
    pagination=Depends(get_pagination_params)
):
    """Get all messages for a session with pagination support."""
    messages = await service.get_session_messages(
        session_id, skip=pagination.skip, limit=pagination.limit
    )
    
    total = len(messages)
    
    return PaginatedResponse(
        items=messages,
        total=total,
        skip=pagination.skip,
        limit=pagination.limit
    )
