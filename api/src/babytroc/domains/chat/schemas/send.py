from typing import Annotated, Literal

from pydantic import Field, TypeAdapter

from babytroc.domains.chat.enums import ChatMessageType
from babytroc.shared.schemas import BaseModel

from .base import ChatId


class SendChatMessageBase(BaseModel):
    type: ChatMessageType
    chat_id: ChatId
    sender_id: int
    text: str | None = None
    loan_request_id: int | None = None
    loan_id: int | None = None


class SendChatMessageText(SendChatMessageBase):
    type: Literal[ChatMessageType.text] = ChatMessageType.text
    sender_id: int
    text: str


class SendChatMessageLoanRequestCreated(SendChatMessageBase):
    type: Literal[ChatMessageType.loan_request_created] = (
        ChatMessageType.loan_request_created
    )
    sender_id: int
    loan_request_id: int


class SendChatMessageLoanRequestCancelled(SendChatMessageBase):
    type: Literal[ChatMessageType.loan_request_cancelled] = (
        ChatMessageType.loan_request_cancelled
    )
    sender_id: int
    loan_request_id: int


class SendChatMessageLoanRequestAccepted(SendChatMessageBase):
    type: Literal[ChatMessageType.loan_request_accepted] = (
        ChatMessageType.loan_request_accepted
    )
    sender_id: int
    loan_request_id: int


class SendChatMessageLoanRequestRejected(SendChatMessageBase):
    type: Literal[ChatMessageType.loan_request_rejected] = (
        ChatMessageType.loan_request_rejected
    )
    sender_id: int
    loan_request_id: int


class SendChatMessageLoanStarted(SendChatMessageBase):
    type: Literal[ChatMessageType.loan_started] = ChatMessageType.loan_started
    sender_id: int
    loan_id: int


class SendChatMessageLoanEnded(SendChatMessageBase):
    type: Literal[ChatMessageType.loan_ended] = ChatMessageType.loan_ended
    sender_id: int
    loan_id: int


class SendChatMessageItemNotAvailable(SendChatMessageBase):
    type: Literal[ChatMessageType.item_not_available] = (
        ChatMessageType.item_not_available
    )
    sender_id: int


class SendChatMessageItemAvailable(SendChatMessageBase):
    type: Literal[ChatMessageType.item_available] = ChatMessageType.item_available
    sender_id: int


SendChatMessage = (
    SendChatMessageText
    | SendChatMessageLoanRequestCreated
    | SendChatMessageLoanRequestCancelled
    | SendChatMessageLoanRequestAccepted
    | SendChatMessageLoanRequestRejected
    | SendChatMessageLoanStarted
    | SendChatMessageLoanEnded
    | SendChatMessageItemNotAvailable
    | SendChatMessageItemAvailable
)

SendChatMessageTypeAdapter: TypeAdapter[SendChatMessage] = TypeAdapter(
    Annotated[SendChatMessage, Field(discriminator="type")]
)
