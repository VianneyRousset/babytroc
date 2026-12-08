import logging
from itertools import groupby

from fastapi_mail import FastMail, MessageSchema, MessageType
from jinja2 import Environment, PackageLoader, select_autoescape
from pydantic import NameEmail

from babytroc.domains.chat.schemas.read import ChatMessageExpendedRead

logger = logging.getLogger("email_chat")


env = Environment(
    loader=PackageLoader("babytroc"),
    autoescape=select_autoescape(),
)


async def send_unseen_chat_messages_email(
    email_client: FastMail,
    *,
    app_name: str,
    host_name: str,
    recipient: NameEmail,
    messages: list[ChatMessageExpendedRead],
) -> None:
    """Send an unseen chat messages notification email."""

    if len(messages) == 0:
        msg = "No message given"
        raise ValueError(msg)

    subject = "Nouveaux messages" if len(messages) > 1 else "Nouveau message"

    messages = sorted(messages, key=lambda m: m.chat.id)

    template = env.get_template("email_unseen_chat_messages.html")
    await template.render_async()

    body = f"<h2>Nouveaux messages sur {app_name}</h2>"
    for chat_id, chat_messages in groupby(messages, key=lambda m: m.chat.id):
        n = len(list(chat_messages))

        body += f"<p>{n} "
        if n > 1:
            body += "nouveaux messages "
        else:
            body += "nouveau message "

        body += (
            f'dans <a href="https://{host_name}/chats/{chat_id!s}">{chat_id}</a></p>'
        )

    message = MessageSchema(
        subject=f"[{app_name}] {subject}",
        recipients=[recipient],
        body=body,
        subtype=MessageType.html,
    )

    logger.info("send messages %s", message)

    await email_client.send_message(message)
