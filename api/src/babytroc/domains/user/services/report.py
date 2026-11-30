from sqlalchemy.ext.asyncio import AsyncSession

from babytroc.domains.moderation.enums import ModerationReportingType
from babytroc.domains.moderation.events import ModerationReportingCreated
from babytroc.domains.moderation.models import ModerationReporting
from babytroc.domains.moderation.schemas.create import ModerationReportingCreate
from babytroc.domains.user.services.read import get_user_private
from babytroc.infrastructure.events import emit


async def report_user(
    db: AsyncSession,
    user_id: int,
    reported_by_user_id: int,
    reporting_create: ModerationReportingCreate,
    *,
    email_client=None,
    app_name: str = "",
    moderator_email: str = "",
) -> None:
    """Create a moderation nreporting for the user with `user_id`.

    Snapshots the user's current state so evidence is preserved
    even if the user later modifies their profile.
    """

    # fetch user (raises UserNotFoundError if missing)
    user = await get_user_private(db=db, user_id=user_id)

    # snapshot user state
    saved_info = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "avatar_seed": user.avatar_seed,
        "stars_count": user.stars_count,
        "items_count": user.items_count,
        "likes_count": user.likes_count,
        "validated": user.validated,
    }

    # create reporting
    reporting = ModerationReporting(
        description=reporting_create.message,
        reporting_type=ModerationReportingType.user,
        created_by=reported_by_user_id,
        saved_info=saved_info,
        context=reporting_create.context,
    )

    db.add(reporting)
    await db.flush()
    await db.refresh(reporting)

    await emit(db, ModerationReportingCreated.from_reporting(reporting))
