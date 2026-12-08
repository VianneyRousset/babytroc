from fastapi_mail import FastMail, MessageSchema, MessageType
from pydantic import NameEmail

from babytroc.domains.moderation.enums import ModerationReportingType


async def send_moderation_reporting_email(
    email_client: FastMail,
    *,
    app_name: str,
    moderator_email: str,
    reporting_type: ModerationReportingType,
    reporter_name: str,
    description: str,
    context: str,
    saved_info: str,
) -> None:
    """Send a moderation reporting notification email to moderators."""

    message = MessageSchema(
        subject=f"[{app_name}] New {reporting_type.name} reporting",
        recipients=[NameEmail(name="Moderator", email=moderator_email)],
        body=(
            f"<h2>New {reporting_type.name} reporting</h2>"
            f"<p><b>Reporter:</b> {reporter_name}</p>"
            f"<p><b>Description:</b> {description}</p>"
            f"<p><b>Context:</b> {context}</p>"
            f"<hr>"
            f"<h3>Saved info</h3>"
            f"<pre>{saved_info}</pre>"
        ),
        subtype=MessageType.html,
    )

    await email_client.send_message(message)
