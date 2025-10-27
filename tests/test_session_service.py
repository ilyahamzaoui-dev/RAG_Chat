from unittest.mock import AsyncMock, MagicMock

import pytest

from app import models, schemas
from app.core.exceptions import SessionNotFoundError
from app.services.session_service import SessionService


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
def session_service(mock_db):
    """Create SessionService instance with mock database."""
    return SessionService(db=mock_db, user_id="test_user")


@pytest.mark.asyncio
async def test_create_session(session_service, mock_db):
    """Test creating a new session."""
    session_data = schemas.SessionCreate(name="New Session")
    created_session = models.Session(
        id=1,
        name="New Session",
        user_id="test_user",
        is_favorite=False
    )

    mock_db.commit.return_value = None
    mock_db.refresh.return_value = None

    result = await session_service.create_session(session_data)

    assert result.name == "New Session"
    assert result.user_id == "test_user"
    assert mock_db.add.called
    assert mock_db.commit.called


@pytest.mark.asyncio
async def test_get_session_success(session_service, mock_db, mock_session):
    """Test getting a session that exists."""
    stmt_result = MagicMock()
    stmt_result.scalar_one_or_none.return_value = mock_session
    mock_db.execute.return_value = stmt_result

    result = await session_service.get_session(1)

    assert result is not None
    assert result.id == 1
    assert result.name == "Test Session"


@pytest.mark.asyncio
async def test_get_session_not_found(session_service, mock_db):
    """Test getting a non-existent session."""
    stmt_result = MagicMock()
    stmt_result.scalar_one_or_none.return_value = None
    mock_db.execute.return_value = stmt_result

    result = await session_service.get_session(999)

    assert result is None


@pytest.mark.asyncio
async def test_update_session_success(session_service, mock_db, mock_session):
    """Test updating a session successfully."""
    session_service.get_session = AsyncMock(return_value=mock_session)
    update_data = schemas.SessionUpdate(name="Updated Name")

    mock_db.commit.return_value = None
    mock_db.refresh.return_value = None

    result = await session_service.update_session(1, update_data)

    assert result.name == "Updated Name"
    assert mock_db.commit.called
    assert mock_db.refresh.called


@pytest.mark.asyncio
async def test_update_session_not_found(session_service, mock_db):
    """Test updating a non-existent session."""
    session_service.get_session = AsyncMock(return_value=None)
    update_data = schemas.SessionUpdate(name="Updated Name")

    with pytest.raises(SessionNotFoundError):
        await session_service.update_session(999, update_data)


@pytest.mark.asyncio
async def test_delete_session_success(session_service, mock_db, mock_session):
    """Test deleting a session successfully."""
    session_service.get_session = AsyncMock(return_value=mock_session)
    mock_db.delete.return_value = None
    mock_db.commit.return_value = None

    result = await session_service.delete_session(1)

    assert result is True
    assert mock_db.delete.called
    assert mock_db.commit.called


@pytest.mark.asyncio
async def test_delete_session_not_found(session_service, mock_db):
    """Test deleting a non-existent session."""
    session_service.get_session = AsyncMock(return_value=None)

    result = await session_service.delete_session(999)

    assert result is False
    assert not mock_db.delete.called
