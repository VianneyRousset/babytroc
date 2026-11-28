from fastapi import status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker

from babytroc.domains.user.schemas.private import UserPrivateRead


class TestAdmins:
    """
    Test admins CRUD.
    - Read admin should not work if the client is not admin.
    - Created admin should appear in the list of all admins.
    - Creation should not work if the client is not admin.
    - Creation should not work if the user does not exist.
    - Creation should not work if the user is already an admin.
    - Deleted admin should not appear in the list of all admins.
    """

    async def test_create_admin(
        self,
        alice: UserPrivateRead,
        admin_client: AsyncClient,
        database_sessionmaker: async_sessionmaker,
    ):
        """Check an admin can create another admin and appears in the list."""

        # check alice is not admin
        resp = await admin_client.get(f"/api/v1/moderation/admins/{alice.id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # check alice is not in the list of all admins
        resp = await admin_client.get("/api/v1/moderation/admins")
        resp.raise_for_status()
        assert alice.id not in {a["user_id"] for a in resp.json()}

        # make alice admin
        resp = await admin_client.post(f"/api/v1/moderation/admins/{alice.id}")
        resp.raise_for_status()

        # check alice is now admin
        resp = await admin_client.get(f"/api/v1/moderation/admins/{alice.id}")
        assert resp.json()["admin"]

        # check alice is now in the list of all admins
        resp = await admin_client.get("/api/v1/moderation/admins")
        resp.raise_for_status()
        assert alice.id in {a["user_id"] for a in resp.json()}

        # remove alice as admin
        resp = await admin_client.delete(f"/api/v1/moderation/admins/{alice.id}")
        resp.raise_for_status()

        # check alice is not admin
        resp = await admin_client.get(f"/api/v1/moderation/admins/{alice.id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # check alice is not in the list of all admins
        resp = await admin_client.get("/api/v1/moderation/admins")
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
        """Check unauthorized to read/create/delete admin if not admin."""

        # alice tries to read the list of all admins
        resp = await alice_client.get("/api/v1/moderation/admins")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

        # alice tries to read if bob is admin
        resp = await alice_client.get(f"/api/v1/moderation/admins/{bob.id}")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

        # alice tries to read if admin is admin
        resp = await alice_client.get(f"/api/v1/moderation/admins/{admin.id}")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

        # alice tries to make bob admin
        resp = await alice_client.post(f"/api/v1/moderation/admins/{bob.id}")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

        # alice tries to make admin not admin
        resp = await alice_client.delete(f"/api/v1/moderation/admins/{admin.id}")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    async def test_create_admin_non_existing_user(
        self,
        admin_client: AsyncClient,
    ):
        """Check cannot to create admin from an non-existing user."""

        user_id = 42

        # check user does not exist
        resp = await admin_client.get(f"/api/v1/users/{user_id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # admin tries to make admin
        resp = await admin_client.post(f"/api/v1/moderation/admins/{user_id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

    async def test_create_admin_already_admin(
        self,
        admin: UserPrivateRead,
        admin_client: AsyncClient,
    ):
        """Check cannot to create admin if the user is already an admin."""

        # check user is admin
        resp = await admin_client.get(f"/api/v1/moderation/admins/{admin.id}")
        resp.raise_for_status()

        # admin tries to make admin
        resp = await admin_client.post(f"/api/v1/moderation/admins/{admin.id}")
        assert resp.status_code == status.HTTP_409_CONFLICT

    async def test_delete_admin_non_existing_user(
        self,
        admin_client: AsyncClient,
    ):
        """Check cannot to delete admin from an non-existing user."""

        user_id = 42

        # check user does not exist
        resp = await admin_client.get(f"/api/v1/users/{user_id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # admin tries to make admin
        resp = await admin_client.delete(f"/api/v1/moderation/admins/{user_id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

    async def test_delete_admin_not_admin(
        self,
        admin: UserPrivateRead,
        alice: UserPrivateRead,
        admin_client: AsyncClient,
    ):
        """Check cannot to delete admin if the user is already an admin."""

        # check alice is not admin
        resp = await admin_client.get(f"/api/v1/moderation/admins/{alice.id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND

        # admin tries to make admin
        resp = await admin_client.delete(f"/api/v1/moderation/admins/{alice.id}")
        assert resp.status_code == status.HTTP_404_NOT_FOUND
