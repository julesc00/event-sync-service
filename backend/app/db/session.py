from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)
from sqlalchemy.pool import StaticPool
from app.core.config import get_settings

settings = get_settings()


def get_database_url() -> str:
    """Convert standard SQLite URL to async-compatible URL."""
    url = settings.database_url
    if url.startswith("sqlite://"):
        return url.replace("sqlite://", "sqlite+aiosqlite://")
    return url


engine = create_async_engine(
    get_database_url(),
    echo=settings.debug,
    future=True,
    poolclass=StaticPool,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db():
    """Database session dependency."""
    async with AsyncSessionLocal() as session:
        yield session
