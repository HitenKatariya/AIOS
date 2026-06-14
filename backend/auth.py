import json
import os
import threading
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from backend.config import get_settings

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None


class UserCreate(BaseModel):
    username: str
    email: str
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool


class UserInDB(BaseModel):
    id: int
    username: str
    email: str
    hashed_password: str
    is_active: bool


USERS_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "users_db.json",
)

_fake_users_db_lock = threading.Lock()
fake_users_db: dict[str, dict] = {}

os.makedirs(os.path.dirname(USERS_DB_PATH), exist_ok=True)
if os.path.exists(USERS_DB_PATH):
    try:
        with open(USERS_DB_PATH, "r") as _f:
            fake_users_db = json.load(_f)
    except Exception:
        fake_users_db = {}


def persist_fake_users_db() -> None:
    try:
        os.makedirs(os.path.dirname(USERS_DB_PATH), exist_ok=True)
        with _fake_users_db_lock:
            with open(USERS_DB_PATH, "w") as _f:
                json.dump(fake_users_db, _f, indent=2)
    except Exception:
        pass


def seed_demo_user() -> None:
    if "demo" not in fake_users_db:
        fake_users_db["demo"] = {
            "id": 1,
            "username": "demo",
            "email": "demo@example.com",
            "hashed_password": get_password_hash("demo123"),
            "is_active": True,
        }
        persist_fake_users_db()


_using_db = False


def _from_db_user(db_user) -> UserInDB:
    return UserInDB(
        id=db_user.id,
        username=db_user.username,
        email=db_user.email,
        hashed_password=db_user.hashed_password,
        is_active=db_user.is_active,
    )


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def get_user(db: dict, username: str) -> Optional[UserInDB]:
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)
    return None


def authenticate_user(db: dict, username: str, password: str) -> Optional[UserInDB]:
    user = get_user(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


seed_demo_user()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


async def get_current_user(token: str = Depends(oauth2_scheme)) -> UserInDB:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception

    # Try database first, fall back to in-memory
    try:
        from database.operations import get_user_by_username as db_get_user

        db_user = await db_get_user(token_data.username)
        if db_user:
            return _from_db_user(db_user)
    except Exception:
        pass

    user = get_user(fake_users_db, token_data.username)
    if user is None:
        raise credentials_exception

    # Self-healing: if the DB is active but the user is missing from DB, insert them
    try:
        from database.connection import db_available, async_session_factory
        from database.models import User
        if db_available and async_session_factory is not None:
            async with async_session_factory() as session:
                from sqlalchemy import select
                res = await session.execute(select(User).where((User.username == user.username) | (User.email == user.email)))
                existing = res.scalar_one_or_none()
                if not existing:
                    db_u = User(
                        id=user.id,
                        username=user.username,
                        email=user.email,
                        hashed_password=user.hashed_password,
                        is_active=user.is_active
                    )
                    session.add(db_u)
                    await session.commit()
    except Exception as exc:
        import logging
        logging.getLogger(__name__).warning("Failed to auto-sync fallback user to SQL DB: %s", exc)

    return user


async def get_current_active_user(
    current_user: UserInDB = Depends(get_current_user),
) -> UserInDB:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


async def check_db_connection() -> bool:
    from database.operations import init_database
    return await init_database()
