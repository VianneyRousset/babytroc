import logging
from dataclasses import dataclass

from fastapi_mail import FastMail, MessageSchema, MessageType
from jinja2 import Environment, PackageLoader, select_autoescape
from pydantic import NameEmail

logger = logging.getLogger("email_chat")


env = Environment(
    loader=PackageLoader("babytroc"),
    autoescape=select_autoescape(),
    enable_async=True,
)


@dataclass
class ChatNotification:
    chat_id: str
    sender_name: str
    item_name: str
    unseen_messages_count: int


async def send_unseen_chat_messages_email(
    email_client: FastMail,
    *,
    app_name: str,
    host_name: str,
    recipient: NameEmail,
    chat_notifications: list[ChatNotification],
) -> None:
    """Send an unseen chat messages notification email."""

    if not chat_notifications:
        msg = "No chat notification provided"
        raise ValueError(msg)

    template = env.get_template("email_unseen_chat_messages.html")
    body = await template.render_async(
        host_name=host_name,
        chat_notifications=chat_notifications,
    )

    message = MessageSchema(
        subject=f"[{app_name}] Nouveaux messages",
        recipients=[recipient],
        body=body,
        subtype=MessageType.html,
    )

    logger.info("send messages %s", message)

    await email_client.send_message(message)
