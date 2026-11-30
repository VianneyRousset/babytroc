from dataclasses import dataclass


@dataclass(frozen=True)
class ModerationReportingCreated:
    moderation_reporting_id: int
