from typing import Any

from babytroc.shared.schemas import CreateBase

from .base import ModerationReportingBase


class ModerationReportingCreate(ModerationReportingBase, CreateBase):
    message: str
    context: dict[str, Any]
