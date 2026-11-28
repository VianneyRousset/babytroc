"""User seeds — baseline triple + bulk many_users."""

import random

from sqlalchemy.ext.asyncio import AsyncSession

from babytroc.domains.moderation import services as moderation_services
from babytroc.domains.user import services as user_services
from babytroc.domains.user.schemas.create import UserCreate
from babytroc.shared.hash import HashedStr
from tests.fixtures.database.infrastructure.chain import SeedContext
from tests.utils import random_str

_BASELINE_USERS = [
    UserCreate(name="alice", email="alice@babytroc.ch", password="password-Alice-42"),
    UserCreate(name="bob", email="bob@babytroc.ch", password="password-Bob-42"),
    UserCreate(name="carol", email="carol@babytroc.ch", password="password-Carol-42"),
    UserCreate(name="admin", email="admin@babytroc.ch", password="password-Admin-42"),
]


async def seed_baseline_users(db: AsyncSession, ctx: SeedContext) -> None:
    """Insert alice, bob, carol and admin with `validated=True`."""
    del ctx
    await user_services.create_many_users_without_validation(
        db=db,
        user_creates=_BASELINE_USERS,
        validated=True,
    )

    # make the admin
    admin = await user_services.get_user_by_email_private(db, "admin@babytroc.ch")
    await moderation_services.create_admin(
        db=db,
        user_id=admin.id,
    )


async def seed_many_users(db: AsyncSession, ctx: SeedContext) -> None:
    """Create 256 random users. Random seed: 0x538D.

    All users share the same hashed password to keep seed time bounded.
    """
    del ctx
    n = 256
    random.seed(0x538D)
    password_hash = HashedStr("xyzXYZ123")

    user_creates = [
        UserCreate(
            name=random_str(8),
            email=f"{random_str(8)}@{random_str(8)}.com",
            password=password_hash,
        )
        for _ in range(n)
    ]

    await user_services.create_many_users_without_validation(
        db=db,
        user_creates=user_creates,
        validated=True,
    )
