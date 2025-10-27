from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings

SQLALCHEMY_DATABASE_URL = settings.get_database_url()

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    echo=True,  # Log SQL queries
    future=True
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

try:
    from app.core.database import Base
except ImportError:
    from sqlalchemy.orm import declarative_base

    Base = declarative_base()
