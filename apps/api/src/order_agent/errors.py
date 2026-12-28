class ServiceError(Exception):
    """A rule said no. `main.py` answers with this message and status."""

    status_code = 400


class UnauthorizedError(ServiceError):
    status_code = 401


class NotFoundError(ServiceError):
    status_code = 404


class ConflictError(ServiceError):
    status_code = 409
