from fastapi import Request, status
from fastapi.responses import JSONResponse

from order_agent.domain.errors import (
    ConflictError,
    DomainError,
    NotFoundError,
    UnauthorizedError,
    UnavailableError,
)

STATUS_CODES: dict[type[DomainError], int] = {
    UnauthorizedError: status.HTTP_401_UNAUTHORIZED,
    NotFoundError: status.HTTP_404_NOT_FOUND,
    ConflictError: status.HTTP_409_CONFLICT,
    UnavailableError: status.HTTP_503_SERVICE_UNAVAILABLE,
}


async def domain_error(_: Request, error: DomainError) -> JSONResponse:
    code = STATUS_CODES.get(type(error), status.HTTP_400_BAD_REQUEST)
    return JSONResponse({"detail": str(error)}, code)
