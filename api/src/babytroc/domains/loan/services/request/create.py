from collections.abc import Iterable
from itertools import repeat
from typing import cast

from sqlalchemy import ColumnClause, insert, select, tuple_, values
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from babytroc.domains.item.models import Item
from babytroc.domains.item.services import get_many_items
from babytroc.domains.loan.enums import LoanRequestState
from babytroc.domains.loan.errors import (
    LoanRequestAlreadyExistsError,
    LoanRequestBorrowedItemError,
    LoanRequestOwnItemError,
)
from babytroc.domains.loan.events import LoanRequestCreated
from babytroc.domains.loan.models import Loan, LoanRequest
from babytroc.domains.loan.schemas.base import ItemBorrowerId
from babytroc.domains.loan.schemas.query import (
    LoanRequestReadQueryFilter,
)
from babytroc.domains.loan.schemas.read import LoanRequestRead
from babytroc.domains.loan.services.request.read import list_loan_requests
from babytroc.infrastructure.events import emit

from .read import get_many_loan_requests


async def create_loan_request(
    db: AsyncSession,
    *,
    item_id: int,
    borrower_id: int,
    send_message: bool = True,
) -> LoanRequestRead:
    """Create a loan request."""

    loan_requests = await create_many_loan_requests(
        db=db,
        item_ids=item_id,
        borrower_ids=borrower_id,
        send_messages=send_message,
    )

    return loan_requests[0]


async def create_many_loan_requests(
    db: AsyncSession,
    *,
    loan_requests: set[ItemBorrowerId] | None = None,
    item_ids: int | set[int] | None = None,
    borrower_ids: int | set[int] | None = None,
    send_messages: bool = True,
) -> list[LoanRequestRead]:
    """Create multiple loan requests with the same borrower."""

    loan_requests = _loan_request_creates(
        loan_requests=loan_requests,
        item_ids=item_ids,
        borrower_ids=borrower_ids,
    )

    data = values(
        cast("ColumnClause[int]", LoanRequest.item_id),
        cast("ColumnClause[int]", LoanRequest.borrower_id),
        name="loan_request_data",
    ).data([(req.item_id, req.borrower_id) for req in loan_requests])

    # insert loan request while preventing the borrower to be the owner of the object
    # or to be already borrowing the item (implemented using from_select where
    # the source item owner and the item active borrower must be different than the
    # user making the request)
    stmt = (
        insert(LoanRequest)
        .from_select(
            [LoanRequest.item_id, LoanRequest.borrower_id],  # type: ignore[list-item]
            select(data.c.item_id, data.c.borrower_id)
            .join(Item, Item.id == data.c.item_id)
            .outerjoin(
                Loan,
                (Loan.item_id == data.c.item_id)
                & (Loan.borrower_id == data.c.borrower_id),
            )
            .where(Item.owner_id != data.c.borrower_id)
            .where(Loan.id.is_(None) | ~Loan.active),
        )
        .returning(LoanRequest)
    )

    # execute
    try:
        async with db.begin_nested():
            res = await db.execute(stmt)

    # integrity error can be raise:
    # 1. if the borrower does not exist
    # 2. if the item does not exist
    # 3. if the loan requests aleady exists
    except IntegrityError as error:
        from babytroc.domains.user.services import get_many_users

        # raise UserNotFoundError if borrower does not exist (1.)
        await get_many_users(
            db=db,
            user_ids={req.borrower_id for req in loan_requests},
        )

        # raise ItemNotFoundError if item does not exist (2.)
        await get_many_items(
            db=db,
            item_ids={req.item_id for req in loan_requests},
        )

        # raise LoanRequestAlreadyExistsError if a loan request already exists (3.)
        existing_active_loan_requests = (
            await list_loan_requests(
                db=db,
                query_filter=LoanRequestReadQueryFilter(
                    item_borrower_id=loan_requests,
                    states=LoanRequestState.get_active_states(),
                ),
            )
        ).data

        if existing_active_loan_requests:
            raise LoanRequestAlreadyExistsError(
                {
                    ItemBorrowerId.from_values(
                        item_id=req.item.id,
                        borrower_id=req.borrower.id,
                    )
                    for req in existing_active_loan_requests
                }
            ) from error

        raise

    inserted_loan_requests = res.unique().scalars().all()

    # if not all items created a loan request, it means either:
    # 1. the item is owned by the borrower
    # 2. the borrower owns the item
    # 3. the borrower is already borrowing the item
    # 4. unexpected error
    if len(inserted_loan_requests) != len(loan_requests):
        # find missing (item_id, borrower_id)
        missing_loan_requests = loan_requests - {
            ItemBorrowerId.from_values(
                item_id=req.item_id,
                borrower_id=req.borrower_id,
            )
            for req in inserted_loan_requests
        }

        # 1. raise ItemNotFoundError if the item does not exist
        items = {
            item.id: item
            for item in await get_many_items(
                db=db,
                item_ids={req.item_id for req in missing_loan_requests},
            )
        }

        # 2. raise LoanRequestOwnItemError if the item is owned by the borrower
        if item_ids_owned_by_borrower := {
            req.item_id
            for req in missing_loan_requests
            if items[req.item_id].owner.id == req.borrower_id
        }:
            raise LoanRequestOwnItemError(item_ids_owned_by_borrower)

        # 3. the borrower is already borrowing the item
        active_loan_ids_from_borrower = (
            (
                await db.execute(
                    select(Loan.id)
                    .where(
                        tuple_(Loan.item_id, Loan.borrower_id).in_(
                            [
                                (req.item_id, req.borrower_id)
                                for req in missing_loan_requests
                            ]
                        )
                    )
                    .where(Loan.active)
                )
            )
            .unique()
            .scalar()
        )
        if active_loan_ids_from_borrower:
            raise LoanRequestBorrowedItemError(active_loan_ids_from_borrower)

        # 4. unexpected error
        msg = (
            "The number of created loan requests does not match the number of given "
            "item ids. The reason is unexpected."
        )
        raise RuntimeError(msg)

    loan_request_reads = await get_many_loan_requests(
        db=db,
        loan_request_ids={req.id for req in inserted_loan_requests},
    )

    # emit events
    if send_messages:
        for lr in loan_request_reads:
            await emit(
                db,
                LoanRequestCreated(
                    loan_request_id=lr.id,
                    item_id=lr.item.id,
                    borrower_id=lr.borrower.id,
                    owner_id=lr.item.owner_id,
                ),
            )

    return loan_request_reads


def _loan_request_creates(
    loan_requests: set[ItemBorrowerId] | None = None,
    item_ids: int | set[int] | None = None,
    borrower_ids: int | set[int] | None = None,
) -> set[ItemBorrowerId]:
    """Return a list of loan request creates from arguments."""

    if loan_requests is None:
        if isinstance(item_ids, int) and isinstance(borrower_ids, int):
            return {
                ItemBorrowerId.from_values(
                    item_id=item_ids,
                    borrower_id=borrower_ids,
                )
            }

        elif isinstance(item_ids, int) and isinstance(borrower_ids, Iterable):
            return {
                ItemBorrowerId.from_values(
                    item_id=item_id,
                    borrower_id=borrower_id,
                )
                for item_id, borrower_id in zip(
                    repeat(item_ids),
                    borrower_ids,
                    strict=False,
                )
            }

        elif isinstance(item_ids, Iterable) and isinstance(borrower_ids, int):
            return {
                ItemBorrowerId.from_values(
                    item_id=item_id,
                    borrower_id=borrower_id,
                )
                for item_id, borrower_id in zip(
                    item_ids,
                    repeat(borrower_ids),
                    strict=False,
                )
            }

        elif item_ids is None:
            msg = "Missing item_ids argument"
            raise ValueError(msg)

        elif borrower_ids is None:
            msg = "Missing borrower_ids argument"
            raise ValueError(msg)

        elif isinstance(item_ids, Iterable) and isinstance(borrower_ids, Iterable):
            msg = (
                "Ambiguous call, `item_ids` and `borrower_ids` cannot be both "
                "iterables. Please use `loan_requests` to specify multiple items and "
                "borrowers."
            )
            raise TypeError(msg)

        else:
            msg = (
                "Invalid input arguments `item_ids` and `borrower_ids`. Got "
                f"{item_ids} and {borrower_ids}"
            )
            raise TypeError(msg)

    return loan_requests
