# babycli/user.py
import sys
from typing import Annotated

from cyclopts import App, Parameter
from sqlalchemy import or_, select

from babytroc.domains.user import services as user_services
from babytroc.domains.moderation import services as moderation_services

from ._utils import async_db_session, confirm_prompt, console_err, console_ok
from .danger import require_danger

user_app = App(
    name="user",
    help="User administration.",
)


def _print_user(user) -> None:
    print(f"  ID:        {user.id}")
    print(f"  Name:      {user.name}")
    print(f"  Email:     {user.email}")
    print(f"  Validated: {user.validated}")
    print(f"  Stars:     {user.stars_count}")
    print()


@user_app.command(name="list")
async def user_list(
    limit: Annotated[
        int,
        Parameter(name="--limit", help="Max results."),
    ] = 20,
    offset: Annotated[
        int,
        Parameter(name="--offset", help="Skip N results."),
    ] = 0,
):
    """List users."""

    async with async_db_session() as db:
        user_ids = [u.id for u in await user_services.list_users(db)]
        users = await user_services.get_many_users_private(db, user_ids)

    print(f"  {'ID':<6} {'Name':<20} {'Email':<30} {'Valid':>5}")
    print(f"  {'─' * 67}")
    for u in users:
        val = "Y" if u.validated else ""
        print(f"  {u.id:<6} {u.name:<20} {u.email:<30} {val:>5}")
    print()


@user_app.command(name="get")
async def user_get(
    user_id: Annotated[int, Parameter(help="User ID.")],
):
    """Show user details."""

    async with async_db_session() as db:
        user = await user_services.get_user_private(db, user_id)
    if user is None:
        console_err(f"User {user_id} not found")
        sys.exit(1)
    _print_user(user)


@user_app.command(name="make-admin")
async def user_make_admin(
    user_id: Annotated[int, Parameter(help="User ID.")],
):
    async with async_db_session() as db:
        await moderation_services.create_admin(db, user_id)


@user_app.command(name="remove-admin")
async def user_remove_admin(
    user_id: Annotated[int, Parameter(help="User ID.")],
):
    async with async_db_session() as db:
        await moderation_services.delete_admin(db, user_id)


@user_app.command(name="make-moderator")
async def user_make_moderator(
    user_id: Annotated[int, Parameter(help="User ID.")],
):
    async with async_db_session() as db:
        await moderation_services.create_moderator(db, user_id)


@user_app.command(name="remove-moderator")
async def user_remove_moderator(
    user_id: Annotated[int, Parameter(help="User ID.")],
):
    async with async_db_session() as db:
        await moderation_services.delete_moderator(db, user_id)


@user_app.command(name="reset-password")
async def user_reset_password(
    user_id: Annotated[int, Parameter(help="User ID.")],
    new_password: Annotated[str, Parameter(name="--password", help="New password.")],
    danger: Annotated[
        bool,
        Parameter(name="--danger", help="Confirm destructive operation."),
    ] = False,
):
    """Force-reset a user's password. DANGER."""
    require_danger(danger_flag=danger)
    from babytroc.domains.user.models import User
    from babytroc.shared.hash import HashedStr

    async with async_db_session() as db:
        user = await db.get(User, user_id)
        if user is None:
            console_err(f"User {user_id} not found")
            sys.exit(1)
        msg = f"Reset password for '{user.name}' (ID: {user_id})?"
        if not confirm_prompt(msg):
            print("Aborted.")
            return
        user.password_hash = HashedStr(new_password)
        console_ok(f"Password reset for user {user_id}")


@user_app.command(name="delete")
async def user_delete(
    user_id: Annotated[int, Parameter(help="User ID.")],
    danger: Annotated[
        bool,
        Parameter(name="--danger", help="Confirm destructive operation."),
    ] = False,
):
    """Delete a user. DANGER."""
    require_danger(danger_flag=danger)
    from babytroc.domains.user.models import User

    async with async_db_session() as db:
        user = await db.get(User, user_id)
        if user is None:
            console_err(f"User {user_id} not found")
            sys.exit(1)
        msg = f"DELETE user '{user.name}' (ID: {user_id})? Cannot be undone."
        if not confirm_prompt(msg):
            print("Aborted.")
            return
        await db.delete(user)
        console_ok(f"User {user_id} deleted")
