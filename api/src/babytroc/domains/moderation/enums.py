from babytroc.shared.enums import EnumWithMetadata


class ModerationReportingType(int, EnumWithMetadata):
    user = 1
    item = 2
    chat = 3


class ModerationReportingQueryTreated(str, EnumWithMetadata):
    yes = "y"
    no = "n"
    all = "a"
