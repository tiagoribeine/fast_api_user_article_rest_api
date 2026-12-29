from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.ext.asyncio import AsyncSession

from core.configs import settings

# Asynchronous database engine configured from application settings
engine: AsyncEngine = create_async_engine(settings.DB_URL)

# Session factory bound to the async engine; disables auto-commit/flush and keeps attributes after commit
session: AsyncSession = sessionmaker(
    autocommit= False,
    autoflush = False,
    expire_on_commit = False,
    class_ = AsyncSession,
    bind = engine
)
