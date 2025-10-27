from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app import schemas
from app.core.dependencies import SessionServiceDep
from app.core.pagination import PaginatedResponse, get_pagination_params

router = APIRouter(prefix="/sessions", tags=["v1 Sessions"])


@router.post("", response_model=schemas.Session, status_code=status.HTTP_201_CREATED)
async def create_session(
        session: schemas.SessionCreate,
        service: SessionServiceDep,
):
    """Create a new chat session."""
    return await service.create_session(session)


@router.get("", response_model=PaginatedResponse[schemas.Session])
async def read_sessions(
        service: SessionServiceDep,
        pagination=Depends(get_pagination_params),
        is_favorite: Optional[bool] = Query(
            None,
            description="Filter sessions by favorite status (true / false)"
        ),
):
    """Get all sessions for the current user with pagination support."""
    sessions, total = await service.get_user_sessions(
        skip=pagination.skip,
        limit=pagination.limit,
        is_favorite=is_favorite,
    )

    return PaginatedResponse(
        items=sessions,
        total=total,
        skip=pagination.skip,
        limit=pagination.limit,
    )


@router.get("/{session_id}", response_model=schemas.SessionDetail)
async def read_session(
        session_id: int,
        service: SessionServiceDep,
        pagination=Depends(get_pagination_params)
):
    """Get a specific session with its message history (with pagination)."""
    session, messages = await service.get_session_with_messages(
        session_id=session_id,
        skip=pagination.skip,
        limit=pagination.limit
    )

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session with id={session_id} not found"
        )

    session_data = schemas.SessionDetail(
        id=session.id,
        user_id=session.user_id,
        name=session.name,
        is_favorite=session.is_favorite,
        created_at=session.created_at,
        updated_at=session.updated_at,
        messages=[
            schemas.Message.model_validate(m) for m in messages
        ]
    )

    return session_data


@router.patch("/{session_id}", response_model=schemas.Session)
async def update_session(
        session_id: int,
        session_update: schemas.SessionUpdate,
        service: SessionServiceDep
):
    """Update a session (rename or toggle favorite status)."""
    return await service.update_session(session_id, session_update)


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
        session_id: int,
        service: SessionServiceDep
):
    """Delete a session and all its associated messages."""
    deleted = await service.delete_session(session_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
