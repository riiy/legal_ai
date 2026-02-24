"""
Messaging system Pydantic schemas.

Request/response models for conversations and messages between users and lawyers.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

# --- Request Schemas ---


class ConversationCreateRequest(BaseModel):
    """Lawyer initiates a conversation for an unlocked case."""

    case_id: str


class MessageSendRequest(BaseModel):
    """Send a text message in a conversation."""

    content: str = Field(..., min_length=1, max_length=5000)
    message_type: str = "text"


class MessageSearchRequest(BaseModel):
    """Search messages by keyword."""

    query: str = Field(..., min_length=1, max_length=200)


# --- Response Schemas ---


class MessageResponse(BaseModel):
    """Single message in a conversation."""

    id: str
    conversation_id: str
    sender_type: str
    sender_id: str
    sender_name: str = ""
    content: str | None = None
    message_type: str = "text"
    attachment_url: str | None = None
    attachment_name: str | None = None
    attachment_size: int | None = None
    status: str = "sent"
    read_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationResponse(BaseModel):
    """Conversation summary for list views."""

    id: str
    case_id: str
    user_id: str
    lawyer_id: str
    user_name: str = ""
    lawyer_name: str = ""
    status: str = "active"
    last_message: MessageResponse | None = None
    unread_count: int = 0
    last_message_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationListResponse(BaseModel):
    """List of conversations."""

    conversations: list[ConversationResponse]
    total_unread: int = 0


class ConversationDetailResponse(BaseModel):
    """Conversation with messages."""

    conversation: ConversationResponse
    messages: list[MessageResponse]


class MessagesListResponse(BaseModel):
    """Paginated list of messages."""

    messages: list[MessageResponse]
    has_more: bool = False


class UnreadCountResponse(BaseModel):
    """Total unread message count across all conversations."""

    total_unread: int
