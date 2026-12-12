from collections.abc import Mapping
from typing import Any

from babytroc.shared.errors import ApiError, ConflictError, NotFoundError


class UserError(ApiError):
    """Exception related to a user."""


class UserNotFoundError(UserError, NotFoundError):
    """Exception raised when a user is not found."""

    def __init__(self, key: Mapping[str, Any], **kwargs):
        super().__init__(
            datatype="user",
            key=key,
            **kwargs,
        )


class UserHasActiveLoansError(UserError, ConflictError):
    """Exception raised when the user has some active loans during."""

    def __init__(self):
        super().__init__(
            message="Operation not allowed as the user has some active loan(s).",
        )


class UserHasActiveBorrowingsError(UserError, ConflictError):
    """Exception raised when the user has some active borrowings during."""

    def __init__(self):
        super().__init__(
            message="Operation not allowed as the user has some active borrowing(s).",
        )
