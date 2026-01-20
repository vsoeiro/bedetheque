import os
import logging
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

load_dotenv()

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """
    Base class for SQLAlchemy models.
    """
    pass


class Database:
    """
    SQLAlchemy database manager for PostgreSQL/Supabase.
    
    Handles the asynchronous connection engine and session factory.
    """

    def __init__(self, database_url: str | None = None):
        """
        Initialize the database engine.
        
        Parameters
        ----------
        database_url : str, optional
            The database connection string. If None, it will look for 
            DATABASE_URL in environment variables.
        """
        self.url = database_url or os.getenv("DATABASE_URL")
        if not self.url:
            raise ValueError("DATABASE_URL must be provided or set in environment variables.")
        
        # Ensure we are using asyncpg driver
        if self.url.startswith("postgresql://"):
            self.url = self.url.replace("postgresql://", "postgresql+asyncpg://", 1)
            
        self.engine = create_async_engine(
            self.url,
            echo=False,
            future=True,
            pool_pre_ping=True
        )
        
        self.session_factory = async_sessionmaker(
            self.engine, 
            expire_on_commit=False, 
            class_=AsyncSession
        )

    async def init_schema(self) -> None:
        """
        Initialize the database schema by creating all tables.
        """
        # Import models here to register them with Base.metadata
        import bedetheque.models.auteur  # noqa: F401
        import bedetheque.models.serie   # noqa: F401
        import bedetheque.models.album_auteur  # noqa: F401
        import bedetheque.models.tag  # noqa: F401
        import bedetheque.models.album_info  # noqa: F401
        import bedetheque.models.revue   # noqa: F401
        import bedetheque.models.jobs    # noqa: F401

        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database schema initialized.")

    def get_session(self) -> AsyncSession:
        """
        Get a new asynchronous session.
        
        Returns
        -------
        AsyncSession
            A new SQLAlchemy async session.
        """
        return self.session_factory()

    async def close(self) -> None:
        """
        Dispose the engine and close connections.
        """
        await self.engine.dispose()
