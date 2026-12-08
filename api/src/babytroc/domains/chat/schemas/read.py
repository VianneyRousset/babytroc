from datetime import datetime
from typing import Self

from pydantic import model_validator

from babytroc.domains.chat.enums import ChatMessageType
from babytroc.domains.item.schemas.preview import ItemPreviewRead
from babytroc.domains.user.schemas.preview import UserPreviewRead
from babytroc.shared.schemas import ReadBase

from .base import ChatBase, ChatId


class ChatRead(ChatBase, ReadBase):
    id: ChatId
    borrower: UserPreviewRead
    owner: UserPreviewRead
    item: ItemPreviewRead
    last_message_id: int | None


class ChatMessageRead(ChatBase, ReadBase):
    id: int
    chat_id: ChatId
    message_type: ChatMessageType
    sender_id: int
    creation_date: datetime
    seen: bool
    text: str | None
    loan_request_id: int | None
    loan_id: int | None
    item_id: int
    borrower_id: int


class ChatMessageExpendedRead(ChatBase, ReadBase):
    id: int
    chat: ChatRead
    message_type: ChatMessageType
    sender: UserPreviewRead
    creation_date: datetime
    seen: bool
    text: str | None
    loan_request_id: int | None
    loan_id: int | None

    @model_validator(mode="after")
    def check_sender_is_member_of_chat(self) -> Self:
        if (
            self.sender.id != self.chat.owner.id
            and self.sender.id != self.chat.borrower.id
        ):
            msg = "The sender is not a member of the chat."
            raise ValueError(msg)

        return self

    @property
    def receiver(self) -> UserPreviewRead:
        return (
            self.chat.borrower
            if self.sender.id == self.chat.owner.id
            else self.chat.owner
        )
