from sqlalchemy import select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession

from babytroc.domains.auth.schemas.credentials import UserCredentials
from babytroc.domains.user.errors import UserNotFoundError
from babytroc.domains.user.models import User
from babytroc.infrastructure.config import AuthConfig

from .access_token import create_access_token
from .password import verify_user_password
from .refresh_token import (
    clean_user_refresh_tokens,
    create_refresh_token,
    verify_refresh_token,
)


async def login_user(
    db: AsyncSession,
    email: str,
    password: str,
    config: AuthConfig,
) -> UserCredentials:
    """Verifies password and create new credentials."""

    user = await verify_user_password(
        db=db,
        email=email,
        password=password,
    )

    return await create_user_credentials(
        db=db,
        user_id=user.id,
        validated=user.validated,
        config=config,
        admin=user.admin,
        moderator=user.moderator,
    )


async def refresh_user_credentials(
    db: AsyncSession,
    refresh_token: str,
    config: AuthConfig,
) -> UserCredentials:
    """Verifies `refresh_token` and returns credentials with refreshed access token."""

    refresh_token_read = await verify_refresh_token(
        db=db,
        token=refresh_token,
        config=config,
    )

    stmt = select(User).where(User.id == refresh_token_read.user_id)
    try:
        user = (await db.execute(stmt)).unique().scalars().one()

    except NoResultFound as error:
        raise UserNotFoundError({"id": refresh_token_read.user_id}) from error

    return await create_user_credentials(
        db=db,
        user_id=refresh_token_read.user_id,
        validated=user.validated,
        config=config,
        refresh_token=refresh_token,
        admin=user.admin,
        moderator=user.moderator,
    )


async def create_user_credentials(
    db: AsyncSession,
    user_id: int,
    *,
    validated: bool,
    config: AuthConfig,
    refresh_token: str | None = None,
    access_token: str | None = None,
    admin: bool = False,
    moderator: bool = False,
) -> UserCredentials:
    """Creates new credentials for user with `user_id`.

    If `refresh_token` is provided, the latter is used in the returned credentials
    and no refresh token is created.

    If `access_token` is provided, the latter is used in the returned credentials
    and no access token is created.
    """

    if refresh_token is None:
        refresh_token = await create_refresh_token(
            db=db,
            user_id=user_id,
        )

    if access_token is None:
        access_token = create_access_token(
            user_id=user_id,
            config=config,
            validated=validated,
            admin=admin,
            moderator=moderator,
        )

    await clean_user_refresh_tokens(
        db=db,
        user_id=user_id,
        config=config,
    )

    return UserCredentials(
        refresh_token=refresh_token,
        access_token=access_token,
        refresh_token_duration=config.refresh_token_duration,
        access_token_duration=config.access_token_duration,
        validated=validated,
    )
