from __future__ import annotations

from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, Field


class OrganizationOut(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class UserOut(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    organization: OrganizationOut

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LogoutResponse(BaseModel):
    success: bool


class WebhookPayload(BaseModel):
    event: str
    data: dict


class FinancialRecord(BaseModel):
    date: date
    amount: float
    meta: Optional[dict] = None


class FinancialResponse(BaseModel):
    unique_id: str
    records: List[FinancialRecord]


class DateRangeQuery(BaseModel):
    start_date: date
    end_date: date


class ActiveUsersResponse(BaseModel):
    active_sessions: int


class LoginHistoryItem(BaseModel):
    user_id: int
    logged_in_at: datetime
    ip_address: Optional[str]


class LoginHistoryResponse(BaseModel):
    items: List[LoginHistoryItem]


