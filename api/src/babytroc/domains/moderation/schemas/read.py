from datetime import datetime

from pydantic import EmailStr

from babytroc.domains.moderation.enums import ModerationReportingType
from babytroc.domains.user.schemas.preview import UserPreviewRead
from babytroc.shared.schemas import ReadBase


class ModerationPrivilegeRead(ReadBase):
    user_id: int
    name: str
    email: EmailStr
    admin: bool
    moderator: bool


class ModerationReportingRead(ReadBase):
    id: int
    description: str
    type: ModerationReportingType
    reporter: UserPreviewRead
    creation_date: datetime
    saved_info: dict
    context: dict
    treated: bool
