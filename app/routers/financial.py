from __future__ import annotations

import logging
from datetime import date, timedelta
from typing import Annotated, List

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth import get_current_user
from ..config import settings
from ..database import get_db
from ..models import FinancialData
from ..schemas import FinancialRecord, FinancialResponse


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/financial", tags=["financial"])


async def fetch_external_financial(unique_id: str, start: date, end: date) -> list[FinancialRecord]:
    url = f"{settings.service_base_url}/data/{unique_id}"
    params = {"start": start.isoformat(), "end": end.isoformat()}
    async with httpx.AsyncClient(timeout=settings.service_timeout_seconds) as client:
        try:
            r = await client.get(url, params=params)
            r.raise_for_status()
            payload = r.json()
            records = [FinancialRecord(**item) for item in payload.get("records", [])]
            return records
        except httpx.HTTPError as exc:
            logger.warning("External service error: %s", exc)
            return []


@router.get("/{unique_id}", response_model=FinancialResponse)
async def get_financial_data(
    unique_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    user=Depends(get_current_user),
    from_date: date | None = Query(default=None),
    to_date: date | None = Query(default=None),
):
    if from_date is None or to_date is None:
        to_date = date.today()
        from_date = to_date - timedelta(days=365)

    # Enforce organization-based access
    result = await db.execute(
        select(FinancialData).where(
            FinancialData.unique_id == unique_id,
            FinancialData.organization_id == user.organization_id,
            FinancialData.date >= from_date,
            FinancialData.date <= to_date,
        ).order_by(FinancialData.date.asc())
    )
    rows: List[FinancialData] = list(result.scalars().all())
    local_records = [
        FinancialRecord(date=row.date, amount=row.amount, meta=row.meta) for row in rows
    ]

    external_records = await fetch_external_financial(unique_id, from_date, to_date)

    combined = {rec.date: rec for rec in local_records}
    for rec in external_records:
        if rec.date not in combined:
            combined[rec.date] = rec

    ordered = [combined[k] for k in sorted(combined.keys())]
    return FinancialResponse(unique_id=unique_id, records=ordered)


