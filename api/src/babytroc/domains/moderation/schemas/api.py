from typing import Annotated

from pydantic import Field

from babytroc.domains.moderation.enums import (
    ModerationReportingQueryTreated,
    ModerationReportingType,
)
from babytroc.shared.pagination import QueryPageOptions
from babytroc.shared.schemas import ApiQueryBase, PageLimitField

from .query import (
    ModerationReportingQueryPageCursor,
    ModerationReportingReadQueryFilter,
)


class ModerationReportingLimitApiQueryBase(ApiQueryBase):
    limit: Annotated[int, PageLimitField()] = 64


class ModerationReportingTreatedApiQueryBase(ApiQueryBase):
    treated: Annotated[
        ModerationReportingQueryTreated | None,
        Field(
            name="treated",
            title="Filter by state of treatment of the reporting.",
            examples=["y", "n", "a"],
        ),
    ] = ModerationReportingQueryTreated.no


class ModerationReportingTypeApiQueryBase(ApiQueryBase):
    type: Annotated[
        ModerationReportingType | None,
        Field(
            name="type",
            title="Filter by type of reporting",
        ),
    ] = None


class ModerationReportingApiQuery(
    ModerationReportingLimitApiQueryBase,
    ModerationReportingTreatedApiQueryBase,
    ModerationReportingTypeApiQueryBase,
    ModerationReportingQueryPageCursor,
):
    @property
    def moderation_reporting_select_query_filter(
        self,
    ) -> ModerationReportingReadQueryFilter:
        return ModerationReportingReadQueryFilter(
            treated=self.treated,
            type=self.type,
        )

    @property
    def moderation_reporting_query_page_cursor(
        self,
    ) -> ModerationReportingQueryPageCursor:
        return ModerationReportingQueryPageCursor(
            moderation_reporting_id=self.moderation_reporting_id,
        )

    @property
    def moderation_reporting_query_page_options(
        self,
    ) -> QueryPageOptions[ModerationReportingQueryPageCursor]:
        return QueryPageOptions[ModerationReportingQueryPageCursor](
            limit=self.limit,
            cursor=self.moderation_reporting_query_page_cursor,
        )
