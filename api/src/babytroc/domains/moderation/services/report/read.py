from sqlalchemy import select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from babytroc.domains.moderation.errors import ModerationReportingNotFoundError
from babytroc.domains.moderation.models import ModerationReporting
from babytroc.domains.moderation.schemas.read import ModerationReportingRead
from babytroc.domains.user.schemas.preview import UserPreviewRead


async def get_reporting(
    db: AsyncSession,
    moderation_reporting_id: int,
) -> ModerationReportingRead:
    """Get moderation reporting by id."""

    try:
        stmt = (
            select(ModerationReporting)
            .where(ModerationReporting.id == moderation_reporting_id)
            .options(selectinload(ModerationReporting.reporter))
        )
        reporting = (await db.execute(stmt)).unique().scalars().one()

    except NoResultFound as error:
        raise ModerationReportingNotFoundError(
            {"moderation_reporting_id": moderation_reporting_id}
        ) from error

    return ModerationReportingRead(
        description=reporting.description,
        type=reporting.type,
        reporter=UserPreviewRead.model_validate(reporting.reporter),
        creation_date=reporting.creation_date,
        saved_info=reporting.saved_info,
        context=reporting.context,
    )
