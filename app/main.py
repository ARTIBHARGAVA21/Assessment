from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
import uvicorn

# Allow running as a script from the app/ folder by ensuring the project root is on sys.path
import os
import sys
if __package__ is None or __package__ == "":
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app.config import settings
from app.database import engine, Base
from app.routers import auth as auth_router
from app.routers import webhook as webhook_router
from app.routers import financial as financial_router
from app.routers import activity as activity_router
from app.routers import root as root_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables
    async with engine.begin() as conn:  # type: ignore[call-arg]
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title=settings.app_name, debug=False, lifespan=lifespan)

app.include_router(auth_router.router)
app.include_router(webhook_router.router)
app.include_router(financial_router.router)
app.include_router(activity_router.router)
app.include_router(root_router.router)


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)


