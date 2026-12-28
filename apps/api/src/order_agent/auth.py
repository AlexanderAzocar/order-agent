from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from pydantic import BaseModel, EmailStr, Field

from order_agent import auth_service
from order_agent.config import get_settings
from order_agent.db import SessionDep
from order_agent.models import Role, User
from order_agent.schemas import UserOut

COOKIE = "session"

SessionToken = Annotated[str | None, Cookie(alias=COOKIE)]


async def current_user(session: SessionDep, token: SessionToken = None) -> User:
    user = await auth_service.find_user(session, token) if token else None
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not signed in")
    return user


CurrentUser = Annotated[User, Depends(current_user)]


async def require_admin(user: CurrentUser) -> User:
    if user.role is not Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only an admin can do this")
    return user


CurrentAdmin = Annotated[User, Depends(require_admin)]


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=UserOut)
async def login(
    credentials: Credentials, response: Response, session: SessionDep
) -> User:
    user, token = await auth_service.login(
        session, credentials.email, credentials.password
    )
    response.set_cookie(
        COOKIE,
        token,
        max_age=int(auth_service.SESSION_LIFETIME.total_seconds()),
        httponly=True,
        secure=get_settings().cookie_secure,
        samesite="lax",
    )
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response, session: SessionDep, token: SessionToken = None
) -> None:
    if token is not None:
        await auth_service.logout(session, token)
    response.delete_cookie(COOKIE)


@router.get("/me", response_model=UserOut)
async def me(user: CurrentUser) -> User:
    return user
