import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import models, schemas
from app.core.exceptions import SessionNotFoundError

logger = logging.getLogger(__name__)


class MessageService:
    """Service layer for message operations with business logic."""
    
    def __init__(self, db: AsyncSession, user_id: str):
        self.db = db
        self.user_id = user_id
        logger.info(f"MessageService initialized for user: {user_id}")
    
    async def _verify_session_ownership(self, session_id: int) -> models.Session:
        """Verify that the session belongs to the user."""
        stmt = select(models.Session).filter(
            models.Session.id == session_id,
            models.Session.user_id == self.user_id
        )
        result = await self.db.execute(stmt)
        session = result.scalar_one_or_none()
        
        if not session:
            raise SessionNotFoundError()
        
        return session
    
    async def create_message(self, session_id: int, message: schemas.MessageBase) -> models.Message:
        """Create a message in a session."""
        await self._verify_session_ownership(session_id)
        
        logger.info(f"Creating message in session {session_id} from sender: {message.sender}")
        
        db_message = models.Message(
            **message.model_dump(),
            session_id=session_id
        )
        await self.db.add(db_message)
        await self.db.commit()
        await self.db.refresh(db_message)
        
        logger.info(f"Message created with ID: {db_message.id}")
        return db_message
    
    async def get_session_messages(self, session_id: int, skip: int = 0, limit: int = 100) -> list[models.Message]:
        """Get all messages for a session."""
        await self._verify_session_ownership(session_id)
        
        stmt = select(models.Message).filter(
            models.Message.session_id == session_id
        ).offset(skip).limit(limit).order_by(models.Message.created_at.asc())
        result = await self.db.execute(stmt)
        return result.scalars().all()
    
    async def get_message(self, session_id: int, message_id: int) -> Optional[models.Message]:
        """Get a specific message from a session."""
        await self._verify_session_ownership(session_id)
        
        stmt = select(models.Message).filter(
            models.Message.id == message_id,
            models.Message.session_id == session_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
