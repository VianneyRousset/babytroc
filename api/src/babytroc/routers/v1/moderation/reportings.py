from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from babytroc.domains.moderation import services as moderation_services
from babytroc.domains.moderation.schemas.api import ModerationReportingApiQuery
from babytroc.domains.moderation.schemas.read import ModerationReportingRead
from babytroc.infrastructure.database import get_db_session
from babytroc.routers.v1.auth.annotations import client_id_moderator_annotation

router = APIRouter()


@router.get("", status_code=status.HTTP_200_OK)
async def list_items(
    request: Request,
    response: Response,
    query: Annotated[ModerationReportingApiQuery, Query()],
    client_id: client_id_moderator_annotation,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> list[ModerationReportingRead]:
    """List moderation reportings."""

    result = await moderation_services.list_reportings(
        db=db,
        query_filter=query.moderation_reporting_select_query_filter,
        page_options=query.moderation_reporting_query_page_options,
    )

    result.set_response_headers(response, request)

    return result.data


@router.get("/{moderation_reporting_id}", status_code=status.HTTP_200_OK)
async def get_item(
    moderation_reporting_id: Annotated[
        int,
        Path(
            title="The ID of the reporting.",
            ge=0,
        ),
    ],
    client_id: client_id_moderator_annotation,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> ModerationReportingRead:
    """Get moderation reporting by id."""

    return await moderation_services.get_reporting(
        db=db,
        moderation_reporting_id=moderation_reporting_id,
    )
