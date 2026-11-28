from fastapi import status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker

from babytroc.domains.user.schemas.private import UserPrivateRead


class TestModerators:
    """
    Test moderators CRUD.
    - Read moderator should not work if the client is not admin.
    - Created moderator should appear in the list of all moderators.
    - Creation should not work if the client is not admin.
    - Creation should not work if the user does not exist.
    - Creation should not work if the user is already a moderator.
    - Deleted moderator should not appear in the list of all moderators.
    """

    async def test_create_moderator(
        self,
        alice: UserPrivateRead,
        admin_client: AsyncClient,
        database_sessionmaker: async_sessionmaker,
    ):
        """Check an admin can create a moderator and it appears in the list."""

        # check alice is not moderator
        resp = await admin_client.get(f"/api/v1/moderation/moderators/{alice.id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # check alice is not in the list of all moderators
        resp = await admin_client.get("/api/v1/moderation/moderators")
        resp.raise_for_status()
        assert alice.id not in {a["user_id"] for a in resp.json()}

        # make alice moderator
        resp = await admin_client.post(f"/api/v1/moderation/moderators/{alice.id}")
        resp.raise_for_status()

        # check alice is now moderator
        resp = await admin_client.get(f"/api/v1/moderation/moderators/{alice.id}")
        resp.raise_for_status()
        assert resp.json()["moderator"]

        # check alice is now in the list of all moderators
        resp = await admin_client.get("/api/v1/moderation/moderators")
        resp.raise_for_status()
        assert alice.id in {a["user_id"] for a in resp.json()}

        # remove alice as moderator
        resp = await admin_client.delete(f"/api/v1/moderation/moderators/{alice.id}")
        resp.raise_for_status()

        # check alice is not moderator
        resp = await admin_client.get(f"/api/v1/moderation/moderators/{alice.id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # check alice is not in the list of all moderators
        resp = await admin_client.get("/api/v1/moderation/moderators")
        resp.raise_for_status()
        assert alice.id not in {a["user_id"] for a in resp.json()}

    async def test_unauthorized(
        self,
        admin: UserPrivateRead,
        alice: UserPrivateRead,
        bob: UserPrivateRead,
        alice_client: AsyncClient,
        bob_client: AsyncClient,
    ):
        """Check unauthorized to read/create/delete moderator if not admin."""

        # alice tries to read the list of all moderators
        resp = await alice_client.get("/api/v1/moderation/moderators")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

        # alice tries to read if bob is moderator
        resp = await alice_client.get(f"/api/v1/moderation/moderators/{bob.id}")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

        # alice tries to read if admin is moderator
        resp = await alice_client.get(f"/api/v1/moderation/moderators/{admin.id}")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

        # alice tries to make bob moderator
        resp = await alice_client.post(f"/api/v1/moderation/moderators/{bob.id}")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

        # alice tries to make admin not moderator
        resp = await alice_client.delete(f"/api/v1/moderation/admins/{admin.id}")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    async def test_create_moderator_non_existing_user(
        self,
        admin_client: AsyncClient,
    ):
        """Check cannot to create moderator from an non-existing user."""

        user_id = 42

        # check user does not exist
        resp = await admin_client.get(f"/api/v1/users/{user_id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # admin tries to make moderator
        resp = await admin_client.post(f"/api/v1/moderation/moderators/{user_id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

    async def test_create_moderator_already_moderator(
        self,
        admin: UserPrivateRead,
        alice: UserPrivateRead,
        admin_client: AsyncClient,
    ):
        """Check cannot to create moderator if the user is already an moderator."""

        # check if alice is not moderator
        resp = await admin_client.get(f"/api/v1/moderation/moderators/{alice.id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # make alice moderator
        resp = await admin_client.post(f"/api/v1/moderation/moderators/{alice.id}")
        resp.raise_for_status()

        # try again
        resp = await admin_client.post(f"/api/v1/moderation/moderators/{alice.id}")
        assert resp.status_code == status.HTTP_409_CONFLICT

    async def test_delete_moderator_non_existing_user(
        self,
        admin_client: AsyncClient,
    ):
        """Check cannot to delete moderator from an non-existing user."""

        user_id = 42

        # check user does not exist
        resp = await admin_client.get(f"/api/v1/users/{user_id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # admin tries to make moderator
        resp = await admin_client.delete(f"/api/v1/moderation/moderators/{user_id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

    async def test_delete_moderator_not_moderator(
        self,
        admin: UserPrivateRead,
        alice: UserPrivateRead,
        admin_client: AsyncClient,
    ):
        """Check cannot to delete moderator if the user is not a moderator."""

        # check alice is not a moderator
        resp = await admin_client.get(f"/api/v1/moderation/a moderators/{alice.id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # admin tries to delete moderator
        resp = await admin_client.delete(f"/api/v1/moderation/moderators/{alice.id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND
