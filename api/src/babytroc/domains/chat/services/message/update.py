from sqlalchemy import func, select, update
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession

from babytroc.domains.chat.errors import ChatMessageNotFoundError
from babytroc.domains.chat.models import ChatMessage
from babytroc.domains.chat.schemas.pubsub import PubsubMessageUpdatedChatMessage
from babytroc.domains.chat.schemas.query import ChatMessageReadQueryFilter
from babytroc.domains.chat.schemas.read import ChatMessageRead
from babytroc.domains.item.models import Item
from babytroc.infrastructure.pubsub import get_broadcast, notify_user_after_commit


async def mark_message_as_seen(
    db: AsyncSession,
    message_id: int,
    *,
    query_filter: ChatMessageReadQueryFilter | None = None,
) -> ChatMessageRead:
    """Mark message with `message_id` as seen."""

    # default query filter
    query_filter = query_filter or ChatMessageReadQueryFilter()

    # set seen to True
    stmt = (
        update(ChatMessage)
        .where(ChatMessage.id == message_id)
        .values({"seen": True})
        .returning(ChatMessage)
    )

    try:
        message = (await db.execute(stmt)).scalars().one()

    except NoResultFound as error:
        key = query_filter.key | {"id": message_id}
        raise ChatMessageNotFoundError(key) from error

    # notify chat members
    owner_id = (
        await db.execute(select(Item.owner_id).where(Item.id == message.item_id))
    ).scalar_one()

    pubsub_message = PubsubMessageUpdatedChatMessage(
        chat_message_id=message.id,
    )
    broadcast = get_broadcast()
    for user_id in {message.borrower_id, owner_id}:
        notify_user_after_commit(db, broadcast, user_id, pubsub_message)

    result = ChatMessageRead.model_validate(message)

    # Invalidate cache
    from babytroc.domains.chat.services.cache import invalidate_chat_message_seen
    from babytroc.infrastructure.cache import get_cache

    cache = get_cache()
    await invalidate_chat_message_seen(
        cache,
        item_id=message.item_id,
        borrower_id=message.borrower_id,
    )

    return result


async def mark_many_messages_as_notified(
    db: AsyncSession,
    message_ids: set[int],
) -> list[ChatMessageRead]:
    """Update messages last_notification_date to now."""

    # set last_notification_date to now
    stmt = (
        update(ChatMessage)
        .where(ChatMessage.id.in_(message_ids))
        .values({"last_notification_date": func.now()})
        .returning(ChatMessage)
    )

    result = await db.execute(stmt)
    updated_messages = [
        ChatMessageRead.model_validate(msg) for msg in result.unique().scalars().all()
    ]

    print(updated_messages)

    # if not all given messages were updated it means some message ids do not exist
    if len(updated_messages) != len(message_ids):
        missing_message_ids = message_ids - {m.id for m in updated_messages}
        raise ChatMessageNotFoundError({"message_ids": missing_message_ids})

    return sorted(
        updated_messages,
        key=lambda m: m.id,
        reverse=True,
    )
