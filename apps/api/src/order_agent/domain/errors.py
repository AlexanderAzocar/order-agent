class DomainError(Exception):
    """A rule said no, or something it needs is missing. The message is for people."""


class UnauthorizedError(DomainError):
    pass


class NotFoundError(DomainError):
    pass


class ConflictError(DomainError):
    pass


class UnavailableError(DomainError):
    """A system we depend on does not answer."""
