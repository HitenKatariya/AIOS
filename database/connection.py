import logging
import os

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from backend.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Deferred: engine/session are set during init_db(), not at import time.
# This prevents a broken DATABASE_URL from crashing every route on import.
engine = None
async_session_factory = None
db_available: bool = False

SQLITE_FALLBACK_URL = "sqlite+aiosqlite:///./data/aios.db"


class Base(DeclarativeBase):
    pass


def _make_pg_engine(url: str):
    return create_async_engine(
        url,
        echo=settings.debug,
        pool_pre_ping=True,
        connect_args={"timeout": 10},  # asyncpg uses "timeout", NOT "connect_timeout"
    )


def _make_sqlite_engine(url: str):
    return create_async_engine(
        url,
        echo=settings.debug,
        connect_args={"check_same_thread": False},
    )


async def get_db() -> AsyncSession:
    if async_session_factory is None:
        raise RuntimeError("Database not initialised")
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    global engine, async_session_factory, db_available

    # Import models to register them with Base.metadata for table creation
    from database import models

    # ── 1. Try the configured database (PostgreSQL via asyncpg) ──────────────
    pg_url = settings.database_url
    if pg_url and "asyncpg" in pg_url:
        _engine = None
        try:
            _engine = _make_pg_engine(pg_url)
            # Ping the server before committing
            async with _engine.connect() as conn:
                await conn.run_sync(lambda c: None)
            async with _engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            engine = _engine
            async_session_factory = async_sessionmaker(
                engine, class_=AsyncSession, expire_on_commit=False
            )
            db_available = True
            logger.info("Connected to PostgreSQL database.")
            return
        except Exception as exc:
            logger.warning(
                "PostgreSQL unavailable (%s). Falling back to SQLite.", exc
            )
            if _engine is not None:
                try:
                    await _engine.dispose()
                except Exception:
                    pass

    # ── 2. SQLite fallback (zero external dependencies) ───────────────────────
    try:
        import aiosqlite  # noqa: F401 – verify it is installed
        os.makedirs("data", exist_ok=True)
        _engine = _make_sqlite_engine(SQLITE_FALLBACK_URL)
        async with _engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        engine = _engine
        async_session_factory = async_sessionmaker(
            engine, class_=AsyncSession, expire_on_commit=False
        )
        db_available = True
        logger.info("Using SQLite fallback database at %s", SQLITE_FALLBACK_URL)
    except Exception as exc:
        logger.error("SQLite fallback also failed: %s. Running DB-less.", exc)
        db_available = False
