import logging
from asyncio import TaskGroup
from itertools import groupby
from typing import Self

from asynciolimiter import Limiter
from fastapi_mail import FastMail
from pydantic import NameEmail, model_validator

from babytroc.domains.chat import services as chat_services
from babytroc.domains.chat.schemas.read import ChatMessageRead, ChatRead
from babytroc.domains.user import services as user_services
from babytroc.infrastructure.config import Config
from babytroc.infrastructure.database import get_session_maker
from babytroc.infrastructure.email_chat import send_unseen_chat_messages_email
from babytroc.shared.schemas import Base

logger = logging.getLogger("jobs")


class ChatMessageWrapper(Base):
    message: ChatMessageRead
    chat: ChatRead

    @model_validator(mode="after")
    def check_sender_is_member_of_chat(self) -> Self:
        if (
            self.message.sender_id != self.chat.owner.id
            and self.message.sender_id != self.chat.borrower.id
        ):
            msg = "The sender is not a member of the chat."
            raise ValueError(msg)

        return self

    @property
    def receiver_id(self) -> int:
        return (
            self.chat.borrower.id
            if self.message.sender_id == self.chat.owner.id
            else self.chat.owner.id
        )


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

            chats = {
                chat.id: chat
                for chat in await chat_services.get_many_chats(
                    db=db,
                    chat_ids={msg.chat_id for msg in messages_requiring_notification},
                )
            }

            wrapped_messages = [
                ChatMessageWrapper(
                    message=msg,
                    chat=chats[msg.chat_id],
                )
                for msg in messages_requiring_notification
            ]

            messages_grouped_by_receiver = {
                receiver_id: list(messages)
                for receiver_id, messages in groupby(
                    sorted(
                        wrapped_messages,
                        key=lambda m: m.receiver_id,
                    ),
                    key=lambda m: m.receiver_id,
                )
            }

            users = {
                u.id: u
                for u in await user_services.get_many_users_private(
                    db, set(messages_grouped_by_receiver.keys())
                )
            }

        async with TaskGroup() as tg:
            for receiver_id, messages in messages_grouped_by_receiver.items():
                receiver = users[receiver_id]

                tg.create_task(
                    send_unseen_chat_messages_email(
                        email_client=email_client,
                        app_name=config.app_name,
                        host_name=config.host_name,
                        recipient=NameEmail(
                            name=receiver.name,
                            email=receiver.email,
                        ),
                        messages=[m.message for m in messages],
                    )
                )

        async with get_session_maker().begin() as db:
            await chat_services.mark_many_messages_as_notified(
                db=db,
                message_ids={msg.id for msg in messages_requiring_notification},
            )
