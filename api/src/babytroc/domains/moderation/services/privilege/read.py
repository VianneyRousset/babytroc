import json
from typing import TYPE_CHECKING

from sqlalchemy import select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession

from babytroc.domains.moderation.errors import (
    AdminNotFoundError,
    ModeratorNotFoundError,
)
from babytroc.domains.moderation.schemas.read import ModerationPrivilegeRead
from babytroc.domains.user.models import User
from babytroc.infrastructure.cache_keys import (
    TTL_MODERATION_PRIVILEGE,
    key_moderation_privilege_admins,
    key_moderation_privilege_moderators,
)

if TYPE_CHECKING:
    from babytroc.infrastructure.cache_client import Cache


async def get_moderator(
    db: AsyncSession,
    user_id: int,
) -> ModerationPrivilegeRead:
    """Get moderator by id."""

    try:
        stmt = select(User).where(User.moderator & (User.id == user_id))
        user = (await db.execute(stmt)).unique().scalars().one()

    except NoResultFound as error:
        raise ModeratorNotFoundError({"user_id": user_id}) from error

    return ModerationPrivilegeRead(
        user_id=user.id,
        name=user.name,
        email=user.email,
        admin=user.admin,
        moderator=user.moderator,
    )


async def get_all_moderators(
    db: AsyncSession,
    *,
    cache: "Cache | None" = None,
) -> list[ModerationPrivilegeRead]:
    """Get the email of all moderators."""

    # use cache
    if cache is not None:
        cached = await cache.get(key_moderation_privilege_moderators())
        if cached is not None:
            return [
                ModerationPrivilegeRead.model_validate(moderator)
                for moderator in json.loads(cached)
            ]

    stmt = select(User).where(User.moderator).order_by(User.id)

    # execute
    res = await db.execute(stmt)
    moderators = [
        ModerationPrivilegeRead(
            user_id=user.id,
            name=user.name,
            email=user.email,
            admin=user.admin,
            moderator=user.moderator,
        )
        for user in res.unique().scalars().all()
    ]

    # update cache
    if cache is not None:
        await cache.set(
            key_moderation_privilege_moderators(),
            json.dumps([moderator.model_dump(mode="json") for moderator in moderators]),
            ttl=TTL_MODERATION_PRIVILEGE,
        )

    return moderators


async def get_admin(
    db: AsyncSession,
    user_id: int,
) -> ModerationPrivilegeRead:
    """Get admin by id."""

    try:
        stmt = select(User).where(User.admin & (User.id == user_id))
        user = (await db.execute(stmt)).unique().scalars().one()

    except NoResultFound as error:
        raise AdminNotFoundError({"user_id": user_id}) from error

    return ModerationPrivilegeRead(
        user_id=user.id,
        name=user.name,
        email=user.email,
        admin=user.admin,
        moderator=user.moderator,
    )


async def get_all_admins(
    db: AsyncSession,
    *,
    cache: "Cache | None" = None,
) -> list[ModerationPrivilegeRead]:
    """Get the email of all admins."""

    # use cache
    if cache is not None:
        cached = await cache.get(key_moderation_privilege_admins())
        if cached is not None:
            return [
                ModerationPrivilegeRead.model_validate(admin)
                for admin in json.loads(cached)
            ]

    stmt = select(User).where(User.admin).order_by(User.id)

    # execute
    res = await db.execute(stmt)
    admins = [
        ModerationPrivilegeRead(
            user_id=user.id,
            name=user.name,
            email=user.email,
            admin=user.admin,
            moderator=user.moderator,
        )
        for user in res.unique().scalars().all()
    ]

    # update cache
    if cache is not None:
        await cache.set(
            key_moderation_privilege_admins(),
            json.dumps([admin.model_dump(mode="json") for admin in admins]),
            ttl=TTL_MODERATION_PRIVILEGE,
        )

    return admins
