"""
Messaging system database models.

Contains models for conversations between users and lawyers,
and individual messages within those conversations.
"""

import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base, generate_uuid


class Conversation(Base):
    """
    A 1-on-1 messaging thread between a user and a lawyer for a specific case.

    Only lawyers who have unlocked contact info (LawyerCaseAccess.contact_unlocked)
    can initiate a conversation.
    """

    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("cases.id"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False, index=True)
    lawyer_id: Mapped[str] = mapped_column(String, ForeignKey("lawyers.id"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String, default="active", index=True)  # active, archived, closed
    last_message_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, index=True
    )
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), server_default=func.now()
    )

    # Relationships
    case = relationship("Case", backref="conversations")
    user = relationship("User", backref="conversations")
    lawyer = relationship("Lawyer", backref="conversations")
    messages = relationship("Message", back_populates="conversation", order_by="Message.created_at")

    __table_args__ = (UniqueConstraint("case_id", "user_id", "lawyer_id", name="uq_conversation_participants"),)

    def __repr__(self) -> str:
        return f"<Conversation(id={self.id}, case={self.case_id}, status={self.status})>"


class Message(Base):
    """
    Individual message within a conversation.

    Supports text messages and file attachments (images, documents).
    Tracks delivery status: sent → delivered → read.
    """

    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    conversation_id: Mapped[str] = mapped_column(String, ForeignKey("conversations.id"), nullable=False, index=True)
    sender_type: Mapped[str] = mapped_column(String, nullable=False)  # user, lawyer
    sender_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Message type and attachment
    message_type: Mapped[str] = mapped_column(String, default="text")  # text, image, file
    attachment_url: Mapped[str | None] = mapped_column(String, nullable=True)
    attachment_name: Mapped[str | None] = mapped_column(String, nullable=True)
    attachment_size: Mapped[int | None] = mapped_column(Integer, nullable=True)  # bytes

    # Delivery status
    status: Mapped[str] = mapped_column(String, default="sent", index=True)  # sent, delivered, read
    read_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")

    def __repr__(self) -> str:
        return f"<Message(id={self.id}, type={self.message_type}, sender={self.sender_type})>"
