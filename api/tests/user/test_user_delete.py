from fastapi import status
from httpx import AsyncClient

from babytroc.domains.item.schemas.read import ItemRead
from babytroc.domains.user.schemas.private import UserPrivateRead


class TestUserDelete:
    """
    Test user delete.
    - Deletion should work even if user is owning items.
    - Deletion should work even if user has liked items.
    - Deletion should work even if user has saved items.
    - Deletion should work even if user has loan requests.
    - Deletion should work even if user has chat messages.
    """

    async def test_delete_user(
        self,
        client: AsyncClient,
        alice_client: AsyncClient,
        alice: UserPrivateRead,
        alice_items: list[ItemRead],
        bob_items: list[ItemRead],
        bob_client: AsyncClient,
    ):
        """Check an user can delete the account."""

        # ensure user exists
        resp = await client.get(f"/api/v1/users/{alice.id}")
        resp.raise_for_status()

        # ensure user has a least one item
        resp = await alice_client.get("/api/v1/me/items")
        assert len(resp.json()) > 0

        # add one of Bob's items to alice's liked and saved items
        resp = await alice_client.post(f"/api/v1/me/liked/{bob_items[0].id}")
        resp.raise_for_status()
        resp = await alice_client.post(f"/api/v1/me/saved/{bob_items[0].id}")
        resp.raise_for_status()

        # create alice loan request to bob's item
        resp = await alice_client.post(f"/api/v1/items/{bob_items[0].id}/request")
        resp.raise_for_status()
        chat_id = resp.json()["chat_id"]

        # send a message to a chat
        await alice_client.post(
            f"/api/v1/me/chats/{chat_id}/messages",
            json={
                "text": "hi",
            },
        )

        # delete user
        resp = await alice_client.delete("/api/v1/me")
        resp.raise_for_status()

        # ensure user does not exist anymore
        resp = await client.get(f"/api/v1/users/{alice.id}")
        assert resp.status_code == 404

    async def test_delete_users_inactive_loan(
        self,
        client: AsyncClient,
        alice_client: AsyncClient,
        alice: UserPrivateRead,
        alice_items: list[ItemRead],
        bob_items: list[ItemRead],
        bob_client: AsyncClient,
    ):
        """Check an user can delete the account with an old inactive loan."""

        # create create an old inactive loan
        resp = await bob_client.post(f"/api/v1/items/{alice_items[0].id}/request")
        resp.raise_for_status()
        req_id = resp.json()["id"]
        resp = await alice_client.post(f"/api/v1/me/loans/requests/{req_id}/accept")
        resp.raise_for_status()
        resp = await bob_client.post(f"/api/v1/me/borrowings/requests/{req_id}/execute")
        resp.raise_for_status()
        resp = await alice_client.post(f"/api/v1/me/loans/{req_id}/end")
        resp.raise_for_status()

        # delete user
        resp = await alice_client.delete("/api/v1/me")
        resp.raise_for_status()

        # ensure user does not exist anymore
        resp = await client.get(f"/api/v1/users/{alice.id}")
        assert resp.status_code == 404


class TestInvalidUserDelete:
    """
    Test invalid user delete.
    - Deletion should be impossible if the user is borrowing an item.
    - Deletion should be impossible if the user is loaning an item.
    """

    async def test_delete_user_fails_active_loan(
        self,
        client: AsyncClient,
        alice_client: AsyncClient,
        alice: UserPrivateRead,
        alice_items: list[ItemRead],
        bob: UserPrivateRead,
        bob_items: list[ItemRead],
        bob_client: AsyncClient,
    ):
        """Check an user cannot delete the account if the user has an active loan."""

        # create bob borrowing alice's item
        resp = await bob_client.post(f"/api/v1/items/{alice_items[0].id}/request")
        resp.raise_for_status()
        req_id = resp.json()["id"]
        resp = await alice_client.post(f"/api/v1/me/loans/requests/{req_id}/accept")
        resp.raise_for_status()
        resp = await bob_client.post(f"/api/v1/me/borrowings/requests/{req_id}/execute")
        resp.raise_for_status()

        # deleting alice should fail
        resp = await alice_client.delete("/api/v1/me")
        assert resp.status_code == status.HTTP_409_CONFLICT

        # ensure user still exists
        resp = await client.get(f"/api/v1/users/{alice.id}")
        assert resp.is_success

        # deleting bob should fail
        resp = await bob_client.delete("/api/v1/me")
        assert resp.status_code == status.HTTP_409_CONFLICT

        # ensure user still exists
        resp = await client.get(f"/api/v1/users/{bob.id}")
        assert resp.is_success
