from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from order_agent.auth import router as auth_router
from order_agent.config import get_settings
from order_agent.db import get_engine
from order_agent.errors import ServiceError
from order_agent.health import router as health_router
from order_agent.users import router as users_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_settings()  # A missing variable stops the boot, not the first request.
    yield
    await get_engine().dispose()


app = FastAPI(title="Order Agent API", version="0.1.0", lifespan=lifespan)
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(users_router)


@app.exception_handler(ServiceError)
async def service_error(_: Request, error: ServiceError) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, error.status_code)
