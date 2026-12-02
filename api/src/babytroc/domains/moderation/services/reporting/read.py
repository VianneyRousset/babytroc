from sqlalchemy import desc, select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from babytroc.domains.moderation.errors import ModerationReportingNotFoundError
from babytroc.domains.moderation.models import ModerationReporting
from babytroc.domains.moderation.schemas.query import (
    ModerationReportingQueryPageCursor,
    ModerationReportingReadQueryFilter,
)
from babytroc.domains.moderation.schemas.read import ModerationReportingRead
from babytroc.shared.pagination import QueryPageOptions, QueryPageResult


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

    return ModerationReportingRead.model_validate(reporting)


async def list_reportings(
    db: AsyncSession,
    *,
    query_filter: ModerationReportingReadQueryFilter | None = None,
    page_options: QueryPageOptions[ModerationReportingQueryPageCursor] | None = None,
) -> QueryPageResult[ModerationReportingRead, ModerationReportingQueryPageCursor]:
    """List moderation reportings."""

    # default empty query filter
    query_filter = query_filter or ModerationReportingReadQueryFilter()

    # default page options
    page_options = page_options or QueryPageOptions[ModerationReportingQueryPageCursor](
        cursor=ModerationReportingQueryPageCursor()
    )

    # apply filtering
    stmt = query_filter.filter_read(select(ModerationReporting))

    # apply ordering and pagination limitation
    stmt = stmt.order_by(desc(ModerationReporting.id)).limit(page_options.limit)

    # apply pagination cursor
    cursor = page_options.cursor
    if cursor.moderation_reporting_id is not None:
        stmt = stmt.where(ModerationReporting.id < cursor.moderation_reporting_id)

    # select reporter
    stmt = stmt.options(selectinload(ModerationReporting.reporter))

    # execute
    res = await db.execute(stmt)
    reportings = [
        ModerationReportingRead.model_validate(reporting)
        for reporting in res.unique().scalars().all()
    ]

    return QueryPageResult[ModerationReportingRead, ModerationReportingQueryPageCursor](
        data=reportings,
        next_page_cursor=ModerationReportingQueryPageCursor(
            moderation_reporting_id=reportings[-1].id,
        )
        if reportings
        else None,
    )
