import logging
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from order_agent.db import SessionDep

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: Literal["ok"] = "ok"
    version: str


@router.get("/health")
async def health(request: Request, session: SessionDep) -> Health:
    """Healthy only when the database answers."""
    try:
        await session.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        logger.exception("Health check could not reach the database")
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "Database unavailable"
        ) from error

    return Health(version=request.app.version)
