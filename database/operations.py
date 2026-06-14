import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import connection as db_conn
from database.models import User, Document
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


fake_docs_db: dict[int, list[dict]] = {}

async def create_document(user_id: int, filename: str, content_type: str, chunk_count: int) -> Optional[Document]:
    if not db_conn.db_available or db_conn.async_session_factory is None:
        doc_dict = {
            "id": len(fake_docs_db.get(user_id, [])) + 1,
            "user_id": user_id,
            "filename": filename,
            "content_type": content_type,
            "chunk_count": chunk_count,
            "created_at": datetime.datetime.utcnow(),
        }
        fake_docs_db.setdefault(user_id, []).append(doc_dict)
        return Document(
            id=doc_dict["id"],
            user_id=user_id,
            filename=filename,
            content_type=content_type,
            chunk_count=chunk_count,
            created_at=doc_dict["created_at"]
        )
    try:
        async with db_conn.async_session_factory() as session:
            doc = Document(user_id=user_id, filename=filename, content_type=content_type, chunk_count=chunk_count)
            session.add(doc)
            await session.commit()
            await session.refresh(doc)
            return doc
    except Exception:
        return None

async def get_user_documents(user_id: int) -> list[Document]:
    if not db_conn.db_available or db_conn.async_session_factory is None:
        docs_list = fake_docs_db.get(user_id, [])
        return [
            Document(
                id=d["id"],
                user_id=user_id,
                filename=d["filename"],
                content_type=d["content_type"],
                chunk_count=d["chunk_count"],
                created_at=d["created_at"]
            )
            for d in docs_list
        ]
    try:
        async with db_conn.async_session_factory() as session:
            result = await session.execute(
                select(Document).where(Document.user_id == user_id).order_by(Document.created_at.desc())
            )
            return list(result.scalars().all())
    except Exception:
        return []

async def get_document(doc_id: int, user_id: int) -> Optional[Document]:
    if not db_conn.db_available or db_conn.async_session_factory is None:
        for d in fake_docs_db.get(user_id, []):
            if d["id"] == doc_id:
                return Document(
                    id=d["id"],
                    user_id=user_id,
                    filename=d["filename"],
                    content_type=d["content_type"],
                    chunk_count=d["chunk_count"],
                    created_at=d["created_at"]
                )
        return None
    try:
        async with db_conn.async_session_factory() as session:
            result = await session.execute(
                select(Document).where(Document.id == doc_id, Document.user_id == user_id)
            )
            return result.scalar_one_or_none()
    except Exception:
        return None

async def delete_document_db(doc_id: int, user_id: int) -> bool:
    if not db_conn.db_available or db_conn.async_session_factory is None:
        docs_list = fake_docs_db.get(user_id, [])
        for i, d in enumerate(docs_list):
            if d["id"] == doc_id:
                docs_list.pop(i)
                return True
        return False
    try:
        async with db_conn.async_session_factory() as session:
            result = await session.execute(
                select(Document).where(Document.id == doc_id, Document.user_id == user_id)
            )
            doc = result.scalar_one_or_none()
            if doc:
                await session.delete(doc)
                await session.commit()
                return True
            return False
    except Exception:
        return False
