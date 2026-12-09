import logging
from asyncio import TaskGroup
from itertools import groupby

from asynciolimiter import Limiter
from fastapi_mail import FastMail
from pydantic import NameEmail

from babytroc.domains.chat import services as chat_services
from babytroc.domains.user import services as user_services
from babytroc.infrastructure.config import Config
from babytroc.infrastructure.database import get_session_maker
from babytroc.infrastructure.email import (
    ChatNotification,
    send_unseen_chat_messages_email,
)

logger = logging.getLogger("jobs")


async def notify_unseen_chat_messages(
    config: Config,
    email_client: FastMail,
):

    limiter = Limiter(1 / 120)

    while True:
        await limiter.wait()
        logger.info("Notify unseen chat messages")

        async with get_session_maker().begin() as db:
            messages_requiring_notification = (
                await chat_services.get_all_messages_requiring_notification(db)
            )

            if not messages_requiring_notification:
                continue

            logger.info(
                "Notifying %d unseen chat message(s)",
                len(messages_requiring_notification),
            )

            messages_grouped_by_receiver = {
                receiver_id: list(messages)
                for receiver_id, messages in groupby(
                    sorted(
                        messages_requiring_notification,
                        key=lambda m: m.receiver.id,
                    ),
                    key=lambda m: m.receiver.id,
                )
            }

            recipients = {
                u.id: u
                for u in await user_services.get_many_users_private(
                    db, set(messages_grouped_by_receiver.keys())
                )
            }

        async with TaskGroup() as tg:
            for receiver_id, receiver_messages in messages_grouped_by_receiver.items():
                recipient = recipients[receiver_id]

                messages_grouped_by_chat = [
                    list(messages)
                    for _, messages in groupby(
                        sorted(receiver_messages, key=lambda m: m.chat.id),
                        key=lambda m: m.chat.id,
                    )
                ]

                tg.create_task(
                    send_unseen_chat_messages_email(
                        email_client=email_client,
                        app_name=config.app_name,
                        host_name=config.host_name,
                        recipient=NameEmail(
                            name=recipient.name,
                            email=recipient.email,
                        ),
                        chat_notifications=[
                            ChatNotification(
                                chat_id=str(messages[0].chat.id),
                                sender_name=messages[0].sender.name,
                                item_name=messages[0].chat.item.name,
                                unseen_messages_count=len(messages),
                            )
                            for messages in messages_grouped_by_chat
                        ],
                    )
                )

        async with get_session_maker().begin() as db:
            await chat_services.mark_many_messages_as_notified(
                db=db,
                message_ids={msg.id for msg in messages_requiring_notification},
            )
