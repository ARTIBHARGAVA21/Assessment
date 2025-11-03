from __future__ import annotations

from datetime import date, datetime
from typing import Annotated, List

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth import get_current_user
from ..database import get_db
from ..models import Session as UserSession, LoginHistory
from ..schemas import ActiveUsersResponse, LoginHistoryItem, LoginHistoryResponse


router = APIRouter(prefix="/activity", tags=["activity"])


@router.get("/active-users", response_model=ActiveUsersResponse)
async def active_users(
    db: Annotated[AsyncSession, Depends(get_db)],
    user=Depends(get_current_user),
):
    result = await db.execute(
        select(func.count()).select_from(UserSession).where(UserSession.is_active.is_(True), UserSession.user_id == user.id)
    )
    count = result.scalar_one() or 0
    return ActiveUsersResponse(active_sessions=count)


@router.get("/login-history", response_model=LoginHistoryResponse)
async def login_history(
    db: Annotated[AsyncSession, Depends(get_db)],
    user=Depends(get_current_user),
    start: date = Query(...),
    end: date = Query(...),
    user_id: int | None = Query(default=None),
):
    start_dt = datetime.combine(start, datetime.min.time())
    end_dt = datetime.combine(end, datetime.max.time())

    target_user_id = user_id or user.id
    result = await db.execute(
        select(LoginHistory)
        .where(LoginHistory.user_id == target_user_id, LoginHistory.logged_in_at >= start_dt, LoginHistory.logged_in_at <= end_dt)
        .order_by(LoginHistory.logged_in_at.desc())
    )
    rows: List[LoginHistory] = list(result.scalars().all())
    items = [LoginHistoryItem(user_id=r.user_id, logged_in_at=r.logged_in_at, ip_address=r.ip_address) for r in rows]
    return LoginHistoryResponse(items=items)


