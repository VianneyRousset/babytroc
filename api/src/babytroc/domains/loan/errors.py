from collections.abc import Collection, Mapping
from typing import Any

from babytroc.domains.loan.enums import LoanRequestState
from babytroc.domains.loan.schemas.base import ItemBorrowerId
from babytroc.shared.errors import (
    ApiError,
    BadRequestError,
    ConflictError,
    NotFoundError,
)


class LoanError(ApiError):
    """Exception related to a loan."""


class LoanNotFoundError(LoanError, NotFoundError):
    """Exception raised when a loan is not found."""

    def __init__(self, key: Mapping[str, Any], **kwargs):
        super().__init__(
            datatype="loan",
            key=key,
        )


class LoanAlreadyInactiveError(LoanError, ConflictError):
    def __init__(self, loan_ids: set[int]):
        super().__init__(
            message=f"Loans are already inactive. Loan ids: {sorted(loan_ids)}.",
        )


class LoanRequestError(ApiError):
    """Exception related to a loan request."""


class LoanRequestNotFoundError(LoanRequestError, NotFoundError):
    """Exception raised when a loan request is not found."""

    def __init__(self, key: Mapping[str, Any], **kwargs):
        super().__init__(
            datatype="loan request",
            key=key,
        )


class LoanRequestStateError(LoanRequestError, ConflictError):
    def __init__(
        self,
        *,
        expected_state: LoanRequestState | Collection[LoanRequestState],
        actual_state: LoanRequestState | Collection[LoanRequestState],
    ):
        expected = (
            " or ".join(repr(state.name) for state in set(expected_state))
            if isinstance(expected_state, Collection)
            else repr(expected_state.name)
        )

        actual = (
            " and ".join(repr(state.name) for state in set(actual_state))
            if isinstance(actual_state, Collection)
            else repr(actual_state)
        )

        super().__init__(
            message=(
                f"Loan request state is expected to be {expected}, got: {actual}."
            ),
        )


class LoanRequestAlreadyExistsError(LoanRequestError, ConflictError):
    def __init__(self, item_borrower_id: ItemBorrowerId | set[ItemBorrowerId]):
        super().__init__(
            "Loan request already exists. Loan requests (item_id, borrower_id): "
            f"{item_borrower_id}."
        )


class LoanRequestOwnItemError(LoanRequestError, BadRequestError):
    def __init__(self, item_id: int | set[int]):
        super().__init__(
            "Cannot add loan request where the borrower is also the owner "
            f"(item {item_id})."
        )


class LoanRequestBorrowedItemError(LoanRequestError, ConflictError):
    def __init__(self, loan_id: int | set[int]):
        super().__init__(
            "Cannot add loan request where the borrower is also already borrowing "
            f"the item (loan {loan_id})."
        )
