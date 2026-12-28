from fastapi import APIRouter, Response, status

from order_agent.adapters.http.dependencies import (
    COOKIE,
    CurrentUser,
    SessionToken,
    StorageDep,
)
from order_agent.adapters.http.schemas import Credentials, UserOut
from order_agent.application import auth
from order_agent.config import get_settings
from order_agent.domain.users import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=UserOut)
async def login(
    credentials: Credentials, response: Response, storage: StorageDep
) -> User:
    user, token = await auth.login(storage, credentials.email, credentials.password)
    response.set_cookie(
        COOKIE,
        token,
        max_age=int(auth.SESSION_LIFETIME.total_seconds()),
        httponly=True,
        secure=get_settings().cookie_secure,
        samesite="lax",
    )
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response, storage: StorageDep, token: SessionToken = None
) -> None:
    if token is not None:
        await auth.logout(storage, token)
    response.delete_cookie(COOKIE)


@router.get("/me", response_model=UserOut)
async def me(user: CurrentUser) -> User:
    return user
