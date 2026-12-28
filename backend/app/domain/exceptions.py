class DomainError(Exception):
    """Base class for all domain-layer errors."""


class NotFoundError(DomainError):
    pass


class PermissionDeniedError(DomainError):
    pass


class ConflictError(DomainError):
    pass


class InvalidInviteError(DomainError):
    pass


class WithdrawalDeniedError(DomainError):
    def __init__(self, reason: str, message: str) -> None:
        self.reason = reason
        super().__init__(message)
