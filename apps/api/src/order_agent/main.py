from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from order_agent.adapters.http.errors import domain_error
from order_agent.adapters.http.request_id import RequestId
from order_agent.adapters.http.routes import auth, health, users, webhooks
from order_agent.config import get_settings
from order_agent.domain.errors import DomainError
from order_agent.logs import configure_logs
from order_agent.wiring import close_connections

# Here and not in `lifespan`, or the first lines of uvicorn have another format.
configure_logs()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_settings()  # A missing variable stops the boot, not the first request.
    yield
    await close_connections()


app = FastAPI(title="Order Agent API", version="0.1.0", lifespan=lifespan)
app.add_middleware(RequestId)
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(webhooks.router)
app.exception_handler(DomainError)(domain_error)
