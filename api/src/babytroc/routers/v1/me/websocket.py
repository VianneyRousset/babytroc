import asyncio
from typing import Annotated

from broadcaster import Broadcast
from fastapi import Depends, WebSocket
from starlette.websockets import WebSocketDisconnect

from babytroc.domains.chat import services as chat_services
from babytroc.domains.chat.schemas.pubsub import (
    PubsubMessageNewChatMessage,
    PubsubMessageTypeAdapter,
    PubsubMessageUpdatedAccountValidation,
    PubsubMessageUpdatedChatMessage,
)
from babytroc.domains.chat.schemas.query import ChatMessageReadQueryFilter
from babytroc.domains.chat.schemas.websocket import (
    WebSocketMessageNewChatMessage,
    WebsocketMessageUpdatedAccountValidation,
    WebSocketMessageUpdatedChatMessage,
)
from babytroc.infrastructure.database import get_session_maker
from babytroc.infrastructure.pubsub import get_broadcast, user_channel
from babytroc.routers.v1.auth import verify_websocket_credentials_no_validation_check

from .router import router


class TerminateTaskGroup(Exception):  # noqa: N818
    """Exception raised to terminate a task group."""


async def terminate_task_group_when_websocket_is_closed(
    websocket: WebSocket,
):
    """Raise TerminateTaskGroup when `websocket` is closed."""

    try:
        async for _text in websocket.iter_text():
            pass

    except (WebSocketDisconnect, asyncio.CancelledError):
        pass

    finally:
        raise TerminateTaskGroup()


async def relay_broacast_events_to_websocket(
    websocket: WebSocket,
    broadcast: Broadcast,
    client_id: int,
    *args,
    **kwargs,
):
    """Send events of `broadcast` to `websocket`."""

    # TODO add logging in case of error
    async with broadcast.subscribe(*args, **kwargs) as subscriber:
        async for event in subscriber:
            if event is None:
                continue

            pubsub_message = PubsubMessageTypeAdapter.validate_json(event.message)

            if isinstance(pubsub_message, PubsubMessageNewChatMessage):
                async with get_session_maker().begin() as db:
                    chat_message = await chat_services.get_message(
                        db=db,
                        message_id=pubsub_message.chat_message_id,
                        query_filter=ChatMessageReadQueryFilter(
                            member_id=client_id,
                        ),
                    )

                await websocket.send_text(
                    WebSocketMessageNewChatMessage(
                        message=chat_message,
                    ).model_dump_json()
                )

            elif isinstance(pubsub_message, PubsubMessageUpdatedChatMessage):
                async with get_session_maker().begin() as db:
                    chat_message = await chat_services.get_message(
                        db=db,
                        message_id=pubsub_message.chat_message_id,
                        query_filter=ChatMessageReadQueryFilter(
                            member_id=client_id,
                        ),
                    )
                await websocket.send_text(
                    WebSocketMessageUpdatedChatMessage(
                        message=chat_message,
                    ).model_dump_json()
                )

            elif isinstance(pubsub_message, PubsubMessageUpdatedAccountValidation):
                await websocket.send_text(
                    WebsocketMessageUpdatedAccountValidation(
                        validated=pubsub_message.validated,
                    ).model_dump_json()
                )

            else:
                msg = f"Unhandled pubsub message type {pubsub_message}"
                raise TypeError(msg)


@router.websocket("/websocket")
async def open_websocket(
    websocket: WebSocket,
    broadcast: Annotated[Broadcast, Depends(get_broadcast)],
):
    client_id = verify_websocket_credentials_no_validation_check(
        websocket,
    )

    await websocket.accept()

    try:
        async with asyncio.TaskGroup() as task_group:
            task_group.create_task(
                relay_broacast_events_to_websocket(
                    websocket=websocket,
                    broadcast=broadcast,
                    client_id=client_id,
                    channel=user_channel(client_id),
                )
            )
            task_group.create_task(
                terminate_task_group_when_websocket_is_closed(
                    websocket=websocket,
                )
            )

    except* TerminateTaskGroup:
        pass

    finally:
        try:
            await websocket.close(1000)
        except (WebSocketDisconnect, RuntimeError):
            pass
