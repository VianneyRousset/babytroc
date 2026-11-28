from fastapi import status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker

from babytroc.domains.user.schemas.private import UserPrivateRead


class TestAdminsCreate:
    """
    Test admin create.
    - Created admin should appear in the list of all admins.
    - Creation should not work if the client is not admin.
    - Creation should not work if the user does not exist.
    - Creation should not work if the user is already a moderator.
    """

    async def test_create_admin(
        self,
        alice: UserPrivateRead,
        admin_client: AsyncClient,
        database_sessionmaker: async_sessionmaker,
    ):
        """Check an admin can create another admin."""

        # check alice is not admin
        resp = await admin_client.get(f"/api/v1/moderation/admins/{alice.id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # make alice admin
        resp = await admin_client.post(f"/api/v1/moderation/admins/{alice.id}")
        resp.raise_for_status()

        # check bob is now admin
        resp = await admin_client.get(f"/api/v1/moderation/admins/{alice.id}")
        assert resp.json()["admin"]

    async def test_create_admin_not_admin(
        self,
        alice: UserPrivateRead,
        bob: UserPrivateRead,
        alice_client: AsyncClient,
    ):
        """Check unauthorized to create admin if not admin."""
