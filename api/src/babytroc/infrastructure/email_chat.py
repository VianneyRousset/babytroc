from itertools import groupby

from fastapi_mail import FastMail, MessageSchema, MessageType
from pydantic import EmailStr

from babytroc.domains.chat.schemas.read import ChatMessageRead


async def send_unseen_chat_messages_email(
    email_client: FastMail,
    *,
    app_name: str,
    host_name: str,
    email: EmailStr,
    messages: list[ChatMessageRead],
) -> None:
    """Send an unseen chat messages notification email."""

    if len(messages) == 0:
        msg = "No message given"
        raise ValueError(msg)

    subject = f"Vous avez {len(messages)} "

    if len(messages) > 1:
        subject += "nouveaux messages."
    else:
        subject += "nouveau message."

    messages = sorted(messages, key=lambda m: m.chat_id)

    body = f"<h2>Nouveaux messages sur {app_name}</h2>"
    for chat_id, chat_messages in groupby(messages, key=lambda m: m.chat_id):
        n = len(chat_messages)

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
        recipients=[email],
        body=body,
        subtype=MessageType.html,
    )

    await email_client.send_message(message)
