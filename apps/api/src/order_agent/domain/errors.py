class DomainError(Exception):
    """A rule said no, or something it needs is missing. The message is for people."""


class UnauthorizedError(DomainError):
    """Nobody is signed in."""


class ForbiddenError(DomainError):
    """We know who they are, and they may not do this."""


class NotFoundError(DomainError):
    pass


class ConflictError(DomainError):
    pass


class UnavailableError(DomainError):
    """A system we depend on does not answer."""
