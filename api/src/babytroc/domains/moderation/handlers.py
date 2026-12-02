import json

from fastapi_mail import FastMail

from babytroc.domains.moderation import services as moderation_services
from babytroc.domains.moderation.events import ModerationReportingCreated
from babytroc.infrastructure.config import Config
from babytroc.infrastructure.email_report import send_moderation_reporting_email
from babytroc.infrastructure.events import on
from babytroc.infrastructure.tasks import BackgroundTaskManager


@on(ModerationReportingCreated, critical=False)
async def send_emails_to_moderators_on_report_created(
    db,
    event: ModerationReportingCreated,
    config: Config,
    background_task_manager: BackgroundTaskManager,
    email_client: FastMail,
):

    reporting = await moderation_services.get_reporting(
        db,
        event.moderation_reporting_id,
    )
    moderators = await moderation_services.get_all_moderators(db)

    print("Send reporting email to all moderators")

    for moderator in moderators:
        background_task_manager.add_task(
            send_moderation_reporting_email(
                email_client=email_client,
                app_name=config.app_name,
                moderator_email=moderator.email,
                reporting_type=reporting.type,
                reporter_name=reporting.reporter.name,
                description=reporting.description,
                saved_info=json.dumps(reporting.saved_info),
                context=json.dumps(reporting.context),
            )
        )
