from typing import TYPE_CHECKING

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from babytroc.domains.loan import services as loan_services
from babytroc.domains.loan.schemas.query import LoanQueryPageCursor, LoanReadQueryFilter
from babytroc.domains.user.errors import (
    UserHasActiveBorrowingsError,
    UserHasActiveLoansError,
    UserNotFoundError,
)
from babytroc.domains.user.models import User
from babytroc.shared.pagination import QueryPageOptions

if TYPE_CHECKING:
    from babytroc.infrastructure.cache_client import Cache


async def _has_active_loans(
    db: AsyncSession,
    user_id: int,
) -> bool:

    page = await loan_services.list_loans(
        db=db,
        query_filter=LoanReadQueryFilter(
            active=True,
            owner_id=user_id,
        ),
        page_options=QueryPageOptions(cursor=LoanQueryPageCursor(), limit=1),
    )

    return len(page.data) > 0


async def _has_active_borrowings(
    db: AsyncSession,
    user_id: int,
) -> bool:

    page = await loan_services.list_loans(
        db=db,
        query_filter=LoanReadQueryFilter(
            active=True,
            borrower_id=user_id,
        ),
        page_options=QueryPageOptions(cursor=LoanQueryPageCursor(), limit=1),
    )

    return len(page.data) > 0


async def delete_user(
    db: AsyncSession,
    user_id: int,
    *,
    cache: "Cache | None" = None,
    no_active_loan: bool = True,
    no_active_borrowing: bool = True,
) -> None:
    """Delete user with `user_id`."""

    # verify no active loan
    if no_active_loan and await _has_active_loans(db, user_id):
        raise UserHasActiveLoansError()

    # verify no active borrowings
    if no_active_borrowing and await _has_active_borrowings(db, user_id):
        raise UserHasActiveBorrowingsError()

    stmt = delete(User).where(User.id == user_id)

    res = await db.execute(stmt)

    if res.rowcount == 0:  # type: ignore[attr-defined]
        raise UserNotFoundError({"id": user_id})

    if cache is not None:
        from babytroc.domains.user.services.cache import invalidate_user_deleted

        await invalidate_user_deleted(cache, user_id=user_id)
