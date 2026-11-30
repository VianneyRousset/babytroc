from typing import Annotated

from fastapi import Body, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from babytroc.domains.chat import services as chat_services
from babytroc.domains.chat.schemas.base import ChatId
from babytroc.domains.chat.schemas.query import ChatReadQueryFilter
from babytroc.domains.moderation.schemas.create import ModerationReportingCreate
from babytroc.infrastructure.database import get_db_session
from babytroc.routers.v1.auth import client_id_annotation

from .annotations import chat_id_annotation
from .router import router


@router.post(
    "/{chat_id}/report",
    status_code=status.HTTP_201_CREATED,
)
async def report_client_chat(
    client_id: client_id_annotation,
    chat_id: chat_id_annotation,
    reporting_create: Annotated[
        ModerationReportingCreate,
        Body(title="Reporting fields."),
    ],
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    """Report client's chat by id."""

    parsed_chat_id = ChatId.model_validate(chat_id)

    return await chat_services.report_chat(
        db=db,
        chat_id=parsed_chat_id,
        query_filter=ChatReadQueryFilter(member_id=client_id),
        reported_by_user_id=client_id,
        reporting_create=reporting_create,
    )
