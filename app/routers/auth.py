from __future__ import annotations

import logging
import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth import create_access_token, verify_password, create_session, revoke_session, extract_client_meta
from ..database import get_db
from ..models import User, LoginHistory
from ..schemas import TokenResponse, LogoutResponse


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(
    request: Request,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(User).where(User.email == form_data.username))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect username or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")

    jti = uuid.uuid4().hex
    token = create_access_token(subject=str(user.id), organization_id=user.organization_id, jti=jti)

    ip, ua = await extract_client_meta(request)
    await create_session(db, user.id, jti, ip, ua)
    db.add(LoginHistory(user_id=user.id, ip_address=ip))
    await db.commit()

    return TokenResponse(access_token=token)


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    # Extract token's jti
    auth_header = request.headers.get("authorization")
    if not auth_header or not auth_header.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing bearer token")
    token = auth_header.split(" ", 1)[1]

    from jose import jwt
    from ..config import settings

    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token")

    jti = payload.get("jti")
    if not jti:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token missing jti")

    await revoke_session(db, jti)
    return LogoutResponse(success=True)



    