from sqlalchemy import (
    Boolean,
    Enum,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from babytroc.domains.moderation.enums import ModerationReportingType
from babytroc.domains.user.models import User
from babytroc.shared.models import Base, CreationDate, IntegerIdentifier


class ModerationReporting(IntegerIdentifier, CreationDate, Base):
    __tablename__ = "moderation_reporting"

    description: Mapped[str] = mapped_column(String)

    type: Mapped[ModerationReportingType] = mapped_column(
        Enum(ModerationReportingType, name="moderation_reporting_type"),
    )

    reporter_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "user.id",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
    )

    reporter: Mapped[User] = relationship(
        "User",
        viewonly=True,
        lazy="raise",
    )

    saved_info: Mapped[dict] = mapped_column(JSONB)

    context: Mapped[dict] = mapped_column(JSONB)

    treated: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
    )
