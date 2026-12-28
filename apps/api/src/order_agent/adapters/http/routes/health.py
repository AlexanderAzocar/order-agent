from typing import Literal

from fastapi import APIRouter, Request
from pydantic import BaseModel

from order_agent.adapters.http.dependencies import StorageDep

router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: Literal["ok"] = "ok"
    version: str


@router.get("/health")
async def health(request: Request, storage: StorageDep) -> Health:
    """Healthy only when the database answers."""
    await storage.ping()
    return Health(version=request.app.version)
