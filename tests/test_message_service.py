import pytest
from unittest.mock import AsyncMock, MagicMock

from app.services.message_service import MessageService
from app import models, schemas
from app.core.exceptions import SessionNotFoundError


@pytest.fixture
def mock_db():
    """Create a mock async database session."""
    db = AsyncMock()
    return db


@pytest.fixture
def mock_session():
    """Create a mock session object."""
    session = models.Session(
        id=1,
        name="Test Session",
        user_id="test_user",
        is_favorite=False
    )
    return session


@pytest.fixture
def mock_message():
    """Create a mock message object."""
    message = models.Message(
        id=1,
        session_id=1,
        sender="user",
        content="Test message",
        context="Test context"
    )
    return message


@pytest.fixture
def message_service(mock_db):
    """Create MessageService instance with mock database."""
    return MessageService(db=mock_db, user_id="test_user")


@pytest.mark.asyncio
async def test_create_message_success(message_service, mock_db, mock_session):
    """Test creating a message successfully."""
    message_service._verify_session_ownership = AsyncMock(return_value=mock_session)
    message_data = schemas.MessageBase(
        sender="user",
        content="New message",
        context=None
    )
    created_message = models.Message(
        id=1,
        session_id=1,
        sender="user",
        content="New message",
        context=None
    )
    
    mock_db.commit.return_value = None
    mock_db.refresh.return_value = None
    
    result = await message_service.create_message(1, message_data)

    mock_db.add.assert_awaited()
    mock_db.commit.assert_awaited()
    mock_db.refresh.assert_awaited()


@pytest.mark.asyncio
async def test_create_message_session_not_found(message_service, mock_db):
    """Test creating a message with non-existent session."""
    message_service._verify_session_ownership = AsyncMock(side_effect=SessionNotFoundError())
    message_data = schemas.MessageBase(
        sender="user",
        content="New message",
        context=None
    )
    
    with pytest.raises(SessionNotFoundError):
        await message_service.create_message(999, message_data)


@pytest.mark.asyncio
async def test_get_session_messages_success(message_service, mock_db, mock_session, mock_message):
    """Test getting messages for a session successfully."""
    message_service._verify_session_ownership = AsyncMock(return_value=mock_session)
    stmt_result = MagicMock()
    stmt_result.scalars.return_value.all.return_value = [mock_message]
    mock_db.execute.return_value = stmt_result
    
    result = await message_service.get_session_messages(1)
    
    assert len(result) == 1
    assert result[0].content == "Test message"


@pytest.mark.asyncio
async def test_get_session_messages_not_found(message_service, mock_db):
    """Test getting messages for non-existent session."""
    message_service._verify_session_ownership = AsyncMock(side_effect=SessionNotFoundError())
    
    with pytest.raises(SessionNotFoundError):
        await message_service.get_session_messages(999)
