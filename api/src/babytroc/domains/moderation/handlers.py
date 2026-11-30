from babytroc.domains.moderation import services as moderation_services
from babytroc.domains.moderation.events import ModerationReportingCreated
from babytroc.infrastructure.email_report import send_moderation_report_email
from babytroc.infrastructure.events import on
from babytroc.infrastructure.tasks import get_background_task_manager


@on(ModerationReportingCreated, critical=False)
async def send_emails_to_moderators_on_report_created(
    db,
    event: ModerationReportingCreated,
):

    reporting = await moderation_services.get_reporting(db, event.report_id)
    moderators = await moderation_services.get_all_moderators(db)
    task_manager = get_background_task_manager()

    for moderator in moderators:
        task_manager.add_task(
            send_moderation_report_email,
            app_name="...",
            moderator_email=moderator.email,
            report_type=event.report_type,
        )
