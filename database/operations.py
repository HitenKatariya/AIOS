from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import connection as db_conn
from database.models import User
from backend.auth import get_password_hash, verify_password


async def _get_session() -> Optional[AsyncSession]:
    """Return an AsyncSession if the DB is available, else None."""
    if not db_conn.db_available or db_conn.async_session_factory is None:
        return None
    return db_conn.async_session_factory()


async def create_user(username: str, email: str, password: str) -> Optional[User]:
    if not db_conn.db_available or db_conn.async_session_factory is None:
        return None
    try:
        async with db_conn.async_session_factory() as session:
            hashed = get_password_hash(password)
            user = User(username=username, email=email, hashed_password=hashed)
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return user
    except Exception:
        return None


async def get_user_by_username(username: str) -> Optional[User]:
    if not db_conn.db_available or db_conn.async_session_factory is None:
        return None
    try:
        async with db_conn.async_session_factory() as session:
            result = await session.execute(
                select(User).where(User.username == username)
            )
            return result.scalar_one_or_none()
    except Exception:
        return None


async def get_user_by_email(email: str) -> Optional[User]:
    if not db_conn.db_available or db_conn.async_session_factory is None:
        return None
    try:
        async with db_conn.async_session_factory() as session:
            result = await session.execute(
                select(User).where(User.email == email)
            )
            return result.scalar_one_or_none()
    except Exception:
        return None


async def authenticate_user_db(username: str, password: str) -> Optional[User]:
    user = await get_user_by_username(username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


async def init_database() -> bool:
    try:
        await db_conn.init_db()
        return db_conn.db_available
    except Exception:
        return False
