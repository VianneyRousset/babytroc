from typing import Annotated

from sqlalchemy import Select

from babytroc.domains.moderation.enums import (
    ModerationReportingQueryTreated,
    ModerationReportingType,
)
from babytroc.domains.moderation.models import ModerationReporting
from babytroc.shared.pagination import QueryPageCursor
from babytroc.shared.schemas import FieldWithAlias, ReadQueryFilter


class ModerationReportingQueryFilterTreated(ReadQueryFilter):
    """Filters by treated of the moderation reporting query."""

    treated: ModerationReportingQueryTreated | None = None

    def _filter_read(self, stmt: Select) -> Select:
        match self.treated:
            case ModerationReportingQueryTreated.yes:
                stmt = stmt.where(ModerationReporting.treated)
            case ModerationReportingQueryTreated.no:
                stmt = stmt.where(~ModerationReporting.treated)

        return super()._filter_read(stmt)


class ModerationReportingQueryFilterType(ReadQueryFilter):
    """Filters by type of the moderation reporting query."""

    type: ModerationReportingType | list[ModerationReporting] | None = None

    def _filter_read(self, stmt: Select) -> Select:

        if isinstance(self.type, list):
            stmt = stmt.where(ModerationReporting.type.in_(self.type))

        if isinstance(self.type, ModerationReporting):
            stmt = stmt.where(ModerationReporting.type == self.type)

        return super()._filter_read(stmt)


class ModerationReportingReadQueryFilter(
    ModerationReportingQueryFilterTreated,
    ModerationReportingQueryFilterType,
    ReadQueryFilter,
):
    """Filters of the moderation reportings read query."""


class ModerationReportingQueryPageCursor(QueryPageCursor):
    moderation_reporting_id: Annotated[
        int | None,
        FieldWithAlias(
            name="moderation_reporting_id",
            alias="mrid",
        ),
    ] = None
