# babycli/user.py

from cyclopts import App

from babytroc.domains.chat import services as chat_services

from ._utils import async_db_session

test_app = App(
    name="test",
    help="Testing.",
)


@test_app.command(name="get-messages")
async def get_messages():

    async with async_db_session() as db:
        messages = await chat_services.get_all_messages_requiring_notification(db)

    print(f"  {'id':<6} {'chat_id':<8} {'creation_date':<20} {'seen':<2} {'text':<30}")
    print(f"  {'─' * 80}")
    for m in messages:
        seen = "Y" if m.seen else ""
        print(
            f"  {m.id:<6} {m.chat_id!s:<8} "
            f"{m.creation_date.isoformat():<30} {seen:<2} {m.text or '':<30}"
        )
    print()


@test_app.command(name="notify-messages")
async def notify_messages():

    async with async_db_session() as db:
        messages = await chat_services.get_all_messages_requiring_notification(db)
        updated_messages = await chat_services.mark_many_messages_as_notified(
            db, message_ids={msg.id for msg in messages}
        )

    print(f"{len(updated_messages)} messages updated")
