from typing import TYPE_CHECKING

from sqlalchemy import (
    Enum,
    ForeignKey,
    Integer,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import (
    TSTZRANGE,
    ExcludeConstraint,
    Range,
)
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from babytroc.domains.chat.schemas.base import ChatId
from babytroc.domains.loan.enums import LoanRequestState
from babytroc.shared.models import Base, CreationDate, IntegerIdentifier

if TYPE_CHECKING:
    from babytroc.domains.item.models import Item
    from babytroc.domains.user.models import User


class LoanRequest(IntegerIdentifier, CreationDate, Base):
    __tablename__ = "loan_request"

    item_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "item.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        index=True,
    )
    borrower_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "user.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        index=True,
    )
    state: Mapped[LoanRequestState] = mapped_column(
        Enum(LoanRequestState, name="loan_request_state"),
        default=LoanRequestState.pending,
    )
    item: Mapped["Item"] = relationship(
        "Item",
        viewonly=True,
        lazy="raise",
    )
    borrower: Mapped["User"] = relationship(
        "User",
        viewonly=True,
        lazy="raise",
    )

    @hybrid_property
    def chat_id(self) -> ChatId:
        return ChatId.from_values(
            item_id=self.item_id,
            borrower_id=self.borrower_id,
        )

    @hybrid_property
    def owner(self) -> "User":
        return self.item.owner

    __table_args__ = (
        ExcludeConstraint(
            (item_id, "="),
            (borrower_id, "="),
            where=(state.in_(LoanRequestState.get_active_states())),
            name="loan_request_unique_active_request",
            comment=(
                "Ensure borrower cannot emit two pending loan requests "
                "of the same item."
            ),
        ),
    )


class Loan(IntegerIdentifier, CreationDate, Base):
    __tablename__ = "loan"

    item_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "item.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        index=True,
    )
    borrower_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "user.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
    )

    item: Mapped["Item"] = relationship(
        "Item",
        viewonly=True,
        lazy="raise",
    )
    borrower: Mapped["User"] = relationship(
        "User",
        viewonly=True,
        lazy="raise",
    )

    during: Mapped[Range] = mapped_column(
        TSTZRANGE,
        index=True,
        server_default=text("tstzrange(now(), NULL, '()')"),
    )

    # the executed loan request that created this loan
    loan_request_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "loan_request.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        comment="The id of the loan request that created this loan.",
    )

    loan_request: Mapped[LoanRequest] = relationship(
        LoanRequest,
        viewonly=True,
        lazy="raise",
    )

    @hybrid_property
    def owner(self) -> "User":
        return self.item.owner

    @hybrid_property
    def chat_id(self) -> ChatId:
        return ChatId.from_values(
            item_id=self.item_id,
            borrower_id=self.borrower_id,
        )

    @hybrid_property
    def active(self) -> bool:
        return self.during.upper is None

    @active.inplace.expression
    def _active(cls):  # noqa: N805
        return func.upper(Loan.during).is_(None)

    __table_args__ = (
        ExcludeConstraint(
            (item_id, "="),
            (during, "&&"),
            name="loan_no_overlapping_date_ranges",
            comment="Ensure that two loan of an item does not overlap in time",
        ),
    )
