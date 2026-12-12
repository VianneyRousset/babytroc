from uuid import UUID

from fastapi_mail import FastMail, MessageSchema, MessageType, NameEmail
from jinja2 import Environment, PackageLoader, select_autoescape
from pydantic import EmailStr

env = Environment(
    loader=PackageLoader("babytroc"),
    autoescape=select_autoescape(),
    enable_async=True,
)


async def send_account_validation_email(
    email_client: FastMail,
    *,
    host_name: str,
    app_name: str,
    username: str,
    email: EmailStr,
    validation_code: UUID,
):

    template = env.get_template("email_account_validation.html")
    body = await template.render_async(
        host_name=host_name,
        app_name=app_name,
        validation_code=validation_code,
    )

    message = MessageSchema(
        subject=f"[{app_name}] Valider votre nouveau compte",
        recipients=[NameEmail(username, email)],
        body=body,
        subtype=MessageType.html,
    )

    await email_client.send_message(message)


async def send_account_password_reset_authorization(
    email_client: FastMail,
    *,
    host_name: str,
    app_name: str,
    username: str,
    email: EmailStr,
    authorization_code: UUID,
):

    template = env.get_template("email_reset_password.html")
    body = await template.render_async(
        host_name=host_name,
        app_name=app_name,
        authorization_code=authorization_code,
    )

    message = MessageSchema(
        subject=f"[{app_name}] Réinitialiser votre mot de passe",
        recipients=[NameEmail(username, email)],
        body=body,
        subtype=MessageType.html,
    )

    await email_client.send_message(message)
