from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Request

from ..auth import get_current_user
from ..schemas import WebhookPayload


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhook", tags=["webhook"])


@router.post("", status_code=status.HTTP_202_ACCEPTED)
async def receive_webhook(
    payload: WebhookPayload,
    request: Request,
    user=Depends(get_current_user),
):
    logger.info("Webhook received: event=%s user_id=%s org=%s", payload.event, user.id, user.organization_id)
    # This is where you would enqueue work for async processing (e.g., background tasks / worker)
    return {"received": True}


