import logging
from typing import Optional, Tuple, List

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import noload

from app import models, schemas
from app.core.exceptions import SessionNotFoundError

logger = logging.getLogger(__name__)


class SessionService:
    """Service layer for session operations with business logic."""

    def __init__(self, db: AsyncSession, user_id: str):
        self.db = db
        self.user_id = user_id
        logger.info(f"SessionService initialized for user: {user_id}")

    async def create_session(self, session_create: schemas.SessionCreate) -> models.Session:
        """Create a new chat session for the user."""
        logger.info(f"Creating session: {session_create.name} for user: {self.user_id}")
        db_session = models.Session(
            name=session_create.name,
            user_id=self.user_id
        )
        await self.db.add(db_session)
        await self.db.commit()
        await self.db.refresh(db_session)
        logger.info(f"Session created with ID: {db_session.id}")
        return db_session

    async def get_user_sessions(
            self,
            skip: int = 0,
            limit: int = 100,
            is_favorite: Optional[bool] = None,
    ) -> Tuple[List[models.Session], int]:
        """Get all sessions for the current user."""
        base_query = select(models.Session).filter(
            models.Session.user_id == self.user_id
        )

        if is_favorite is not None:
            base_query = base_query.filter(models.Session.is_favorite == is_favorite)

        count_query = select(func.count()).select_from(base_query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0

        stmt = (
            base_query
            .options(noload(models.Session.messages))
            .offset(skip)
            .limit(limit)
        )

        result = await self.db.execute(stmt)
        sessions = result.scalars().all()

        for session in sessions:
            session.messages = []

        return sessions, total

    async def get_session(self, session_id: int) -> Optional[models.Session]:
        """Get a specific session if it belongs to the user."""
        stmt = select(models.Session).filter(
            models.Session.id == session_id,
            models.Session.user_id == self.user_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def update_session(
            self,
            session_id: int,
            session_update: schemas.SessionUpdate
    ) -> models.Session:
        """Update session name or favorite status."""
        db_session = await self.get_session(session_id)
        if not db_session:
            raise SessionNotFoundError()

        logger.info(f"Updating session {session_id} with data: {session_update.model_dump(exclude_unset=True)}")

        if session_update.name is not None:
            db_session.name = session_update.name
        if session_update.is_favorite is not None:
            db_session.is_favorite = session_update.is_favorite

        await self.db.commit()
        await self.db.refresh(db_session)
        return db_session

    async def delete_session(self, session_id: int) -> bool:
        """Delete a session and all its messages (cascading)."""
        db_session = await self.get_session(session_id)
        if not db_session:
            return False

        logger.info(f"Deleting session {session_id}")
        await self.db.delete(db_session)
        await self.db.commit()
        logger.info(f"Session {session_id} deleted successfully")
        return True

    async def get_session_with_messages(self, session_id: int, skip: int = 0, limit: int = 100) -> tuple[
        models.Session, list[models.Message]]:
        """Get session with its message history."""
        session = await self.get_session(session_id)
        if not session:
            raise SessionNotFoundError()

        stmt = select(models.Message).filter(
            models.Message.session_id == session_id
        ).offset(skip).limit(limit).order_by(models.Message.created_at.asc())
        result = await self.db.execute(stmt)
        messages = result.scalars().all()

        logger.debug(f"Retrieved {len(messages)} messages for session {session_id}")
        return session, messages
