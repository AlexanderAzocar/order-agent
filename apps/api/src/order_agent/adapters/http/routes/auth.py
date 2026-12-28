from fastapi import APIRouter

from order_agent.adapters.http.dependencies import CurrentUser
from order_agent.adapters.http.schemas import UserOut
from order_agent.domain.users import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/me", response_model=UserOut)
async def me(user: CurrentUser) -> User:
    """401 when nobody is signed in, 403 when they are but have no access here."""
    return user
