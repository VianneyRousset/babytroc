from babytroc.shared.enums import EnumWithMetadata


class ModerationReportingType(int, EnumWithMetadata):
    user = 1
    item = 2
    chat = 3
