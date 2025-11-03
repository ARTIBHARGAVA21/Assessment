from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Annotated, Optional

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from .config import settings
from .database import get_db
from .models import User, Session


logger = logging.getLogger(__name__)


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def create_access_token(*, subject: str, organization_id: int, jti: str, expires_minutes: int | None = None) -> str:
    expire = _now() + timedelta(minutes=expires_minutes or settings.access_token_expires_minutes)
    to_encode = {
        "sub": subject,
        "org": organization_id,
        "exp": expire,
        "iat": _now(),
        "jti": jti,
    }
    return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        user_id: Optional[str] = payload.get("sub")
        jti: Optional[str] = payload.get("jti")
        if user_id is None or jti is None:
            raise credentials_exception
    except JWTError as exc:
        logger.warning("JWT decode failed: %s", exc)
        raise credentials_exception

    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise credentials_exception

    # Validate session is active
    sess_res = await db.execute(
        select(Session).where(Session.user_id == user.id, Session.jwt_id == jti, Session.is_active.is_(True))
    )
    active_session = sess_res.scalar_one_or_none()
    if active_session is None:
        raise credentials_exception

    return user


async def revoke_session(db: AsyncSession, jti: str) -> None:
    await db.execute(
        update(Session).where(Session.jwt_id == jti, Session.is_active.is_(True)).values(is_active=False, revoked_at=_now())
    )
    await db.commit()


async def create_session(db: AsyncSession, user_id: int, jti: str, ip: Optional[str], user_agent: Optional[str]) -> None:
    session = Session(user_id=user_id, jwt_id=jti, ip_address=ip, user_agent=user_agent, is_active=True)
    db.add(session)
    await db.commit()


async def extract_client_meta(request: Request) -> tuple[Optional[str], Optional[str]]:
    ip = request.headers.get("x-forwarded-for") or request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    return ip, ua


