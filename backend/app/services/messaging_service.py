"""
Messaging service for managing conversations and messages.

Handles conversation creation, message sending, read receipts,
unread counts, and message search.
"""

import logging
from datetime import UTC, datetime

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Conversation, Lawyer, LawyerCaseAccess, Message, User

logger = logging.getLogger(__name__)


class MessagingService:
    async def create_conversation(self, db: AsyncSession, case_id: str, user_id: str, lawyer_id: str) -> Conversation:
        """
        Create a conversation between a user and lawyer for a specific case.
        Requires that the lawyer has unlocked contact info for the case.
        Returns existing conversation if one already exists.
        """
        # Check if conversation already exists
        result = await db.execute(
            select(Conversation).where(
                Conversation.case_id == case_id,
                Conversation.user_id == user_id,
                Conversation.lawyer_id == lawyer_id,
            )
        )
        existing = result.scalars().first()
        if existing:
            return existing

        # Verify lawyer has unlocked contact for this case
        access_result = await db.execute(
            select(LawyerCaseAccess).where(
                LawyerCaseAccess.lawyer_id == lawyer_id,
                LawyerCaseAccess.case_id == case_id,
                LawyerCaseAccess.contact_unlocked.is_(True),
            )
        )
        access = access_result.scalars().first()
        if not access:
            raise PermissionError("律师尚未解锁该案件的联系方式，无法发起对话")

        conversation = Conversation(
            case_id=case_id,
            user_id=user_id,
            lawyer_id=lawyer_id,
            status="active",
        )
        db.add(conversation)
        await db.flush()
        await db.refresh(conversation)

        logger.info(f"Created conversation {conversation.id} for case {case_id}")
        return conversation

    async def get_conversations(self, db: AsyncSession, participant_type: str, participant_id: str) -> list[dict]:
        """Get all conversations for a participant with unread counts and last message."""
        if participant_type == "user":
            filter_cond = Conversation.user_id == participant_id
        else:
            filter_cond = Conversation.lawyer_id == participant_id

        result = await db.execute(
            select(Conversation)
            .where(filter_cond, Conversation.status != "closed")
            .order_by(Conversation.last_message_at.desc().nullslast(), Conversation.created_at.desc())
        )
        conversations = result.scalars().all()

        conv_list = []
        for conv in conversations:
            # Get unread count
            unread = await self._get_unread_count_for_conversation(db, conv.id, participant_type, participant_id)

            # Get last message
            last_msg = await self._get_last_message(db, conv.id)

            # Get participant names
            user_name = await self._get_user_name(db, conv.user_id)
            lawyer_name = await self._get_lawyer_name(db, conv.lawyer_id)

            conv_dict = {
                "id": conv.id,
                "case_id": conv.case_id,
                "user_id": conv.user_id,
                "lawyer_id": conv.lawyer_id,
                "user_name": user_name,
                "lawyer_name": lawyer_name,
                "status": conv.status,
                "last_message": last_msg,
                "unread_count": unread,
                "last_message_at": conv.last_message_at,
                "created_at": conv.created_at,
            }
            conv_list.append(conv_dict)

        return conv_list

    async def send_message(
        self,
        db: AsyncSession,
        conversation_id: str,
        sender_type: str,
        sender_id: str,
        content: str | None = None,
        message_type: str = "text",
        attachment_url: str | None = None,
        attachment_name: str | None = None,
        attachment_size: int | None = None,
    ) -> dict:
        """Send a message in a conversation."""
        # Verify sender is a participant
        conv = await self._get_conversation_for_participant(db, conversation_id, sender_type, sender_id)
        if not conv:
            raise PermissionError("您没有权限在此对话中发送消息")

        if conv.status == "closed":
            raise ValueError("该对话已关闭，无法发送消息")

        message = Message(
            conversation_id=conversation_id,
            sender_type=sender_type,
            sender_id=sender_id,
            content=content,
            message_type=message_type,
            attachment_url=attachment_url,
            attachment_name=attachment_name,
            attachment_size=attachment_size,
            status="sent",
            created_at=datetime.now(UTC),
        )
        db.add(message)

        # Update conversation last_message_at
        conv.last_message_at = datetime.now(UTC)
        db.add(conv)

        await db.flush()
        await db.refresh(message)

        sender_name = await self._get_participant_name(db, sender_type, sender_id)

        return {
            "id": message.id,
            "conversation_id": message.conversation_id,
            "sender_type": message.sender_type,
            "sender_id": message.sender_id,
            "sender_name": sender_name,
            "content": message.content,
            "message_type": message.message_type,
            "attachment_url": message.attachment_url,
            "attachment_name": message.attachment_name,
            "attachment_size": message.attachment_size,
            "status": message.status,
            "read_at": message.read_at,
            "created_at": message.created_at,
        }

    async def get_messages(
        self,
        db: AsyncSession,
        conversation_id: str,
        participant_type: str,
        participant_id: str,
        before_id: str | None = None,
        since: str | None = None,
        limit: int = 50,
    ) -> tuple[list[dict], bool]:
        """
        Get messages for a conversation with pagination.
        Returns (messages, has_more).
        """
        conv = await self._get_conversation_for_participant(db, conversation_id, participant_type, participant_id)
        if not conv:
            raise PermissionError("您没有权限查看此对话的消息")

        query = select(Message).where(Message.conversation_id == conversation_id)

        if before_id:
            # Get the created_at of the before_id message
            before_result = await db.execute(select(Message.created_at).where(Message.id == before_id))
            before_time = before_result.scalar()
            if before_time:
                # Messages before this time, or same time but different ID
                query = query.where(
                    or_(
                        Message.created_at < before_time,
                        and_(Message.created_at == before_time, Message.id < before_id),
                    )
                )

        if since:
            # Poll for new messages since a given message ID
            since_result = await db.execute(select(Message.created_at).where(Message.id == since))
            since_time = since_result.scalar()
            if since_time:
                # Messages after this time, or same time but different ID
                query = query.where(
                    or_(
                        Message.created_at > since_time,
                        and_(Message.created_at == since_time, Message.id != since),
                    )
                )
                # Exclude the since message itself
                query = query.where(Message.id != since)

        # Fetch limit + 1 to determine has_more
        query = query.order_by(Message.created_at.asc()).limit(limit + 1)
        result = await db.execute(query)
        messages = list(result.scalars().all())

        has_more = len(messages) > limit
        if has_more:
            messages = messages[:limit]

        # Build response with sender names
        msg_list = []
        name_cache: dict[str, str] = {}
        for msg in messages:
            cache_key = f"{msg.sender_type}:{msg.sender_id}"
            if cache_key not in name_cache:
                name_cache[cache_key] = await self._get_participant_name(db, msg.sender_type, msg.sender_id)

            msg_list.append(
                {
                    "id": msg.id,
                    "conversation_id": msg.conversation_id,
                    "sender_type": msg.sender_type,
                    "sender_id": msg.sender_id,
                    "sender_name": name_cache[cache_key],
                    "content": msg.content,
                    "message_type": msg.message_type,
                    "attachment_url": msg.attachment_url,
                    "attachment_name": msg.attachment_name,
                    "attachment_size": msg.attachment_size,
                    "status": msg.status,
                    "read_at": msg.read_at,
                    "created_at": msg.created_at,
                }
            )

        return msg_list, has_more

    async def mark_as_read(
        self, db: AsyncSession, conversation_id: str, participant_type: str, participant_id: str
    ) -> int:
        """Mark all unread messages from the other party as read. Returns count of messages marked."""
        conv = await self._get_conversation_for_participant(db, conversation_id, participant_type, participant_id)
        if not conv:
            raise PermissionError("您没有权限操作此对话")

        # Determine the other party's sender_type
        other_type = "lawyer" if participant_type == "user" else "user"

        # Get unread messages from the other party
        result = await db.execute(
            select(Message).where(
                Message.conversation_id == conversation_id,
                Message.sender_type == other_type,
                Message.status != "read",
            )
        )
        messages = result.scalars().all()

        now = datetime.now(UTC)
        count = 0
        for msg in messages:
            msg.status = "read"
            msg.read_at = now
            count += 1

        if count > 0:
            await db.flush()

        return count

    async def get_total_unread_count(self, db: AsyncSession, participant_type: str, participant_id: str) -> int:
        """Get total unread message count across all conversations."""
        if participant_type == "user":
            filter_cond = Conversation.user_id == participant_id
            other_type = "lawyer"
        else:
            filter_cond = Conversation.lawyer_id == participant_id
            other_type = "user"

        result = await db.execute(
            select(func.count(Message.id))
            .join(Conversation, Message.conversation_id == Conversation.id)
            .where(
                filter_cond,
                Conversation.status != "closed",
                Message.sender_type == other_type,
                Message.status != "read",
            )
        )
        return result.scalar() or 0

    async def search_messages(
        self,
        db: AsyncSession,
        participant_type: str,
        participant_id: str,
        query: str,
        limit: int = 20,
    ) -> list[dict]:
        """Search messages across all conversations for a participant."""
        if participant_type == "user":
            filter_cond = Conversation.user_id == participant_id
        else:
            filter_cond = Conversation.lawyer_id == participant_id

        search_pattern = f"%{query}%"
        result = await db.execute(
            select(Message)
            .join(Conversation, Message.conversation_id == Conversation.id)
            .where(
                filter_cond,
                Message.content.ilike(search_pattern),
            )
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        messages = result.scalars().all()

        name_cache: dict[str, str] = {}
        msg_list = []
        for msg in messages:
            cache_key = f"{msg.sender_type}:{msg.sender_id}"
            if cache_key not in name_cache:
                name_cache[cache_key] = await self._get_participant_name(db, msg.sender_type, msg.sender_id)

            msg_list.append(
                {
                    "id": msg.id,
                    "conversation_id": msg.conversation_id,
                    "sender_type": msg.sender_type,
                    "sender_id": msg.sender_id,
                    "sender_name": name_cache[cache_key],
                    "content": msg.content,
                    "message_type": msg.message_type,
                    "attachment_url": msg.attachment_url,
                    "attachment_name": msg.attachment_name,
                    "attachment_size": msg.attachment_size,
                    "status": msg.status,
                    "read_at": msg.read_at,
                    "created_at": msg.created_at,
                }
            )

        return msg_list

    # ---- Private helpers ----

    async def _get_conversation_for_participant(
        self, db: AsyncSession, conversation_id: str, participant_type: str, participant_id: str
    ) -> Conversation | None:
        """Verify that a participant belongs to a conversation and return it."""
        if participant_type == "user":
            cond = and_(Conversation.id == conversation_id, Conversation.user_id == participant_id)
        else:
            cond = and_(Conversation.id == conversation_id, Conversation.lawyer_id == participant_id)

        result = await db.execute(select(Conversation).where(cond))
        return result.scalars().first()

    async def _get_unread_count_for_conversation(
        self, db: AsyncSession, conversation_id: str, participant_type: str, participant_id: str
    ) -> int:
        """Count unread messages from the other party in a conversation."""
        other_type = "lawyer" if participant_type == "user" else "user"
        result = await db.execute(
            select(func.count(Message.id)).where(
                Message.conversation_id == conversation_id,
                Message.sender_type == other_type,
                Message.status != "read",
            )
        )
        return result.scalar() or 0

    async def _get_last_message(self, db: AsyncSession, conversation_id: str) -> dict | None:
        """Get the most recent message in a conversation."""
        result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(1)
        )
        msg = result.scalars().first()
        if not msg:
            return None

        sender_name = await self._get_participant_name(db, msg.sender_type, msg.sender_id)

        return {
            "id": msg.id,
            "conversation_id": msg.conversation_id,
            "sender_type": msg.sender_type,
            "sender_id": msg.sender_id,
            "sender_name": sender_name,
            "content": msg.content,
            "message_type": msg.message_type,
            "attachment_url": msg.attachment_url,
            "attachment_name": msg.attachment_name,
            "attachment_size": msg.attachment_size,
            "status": msg.status,
            "read_at": msg.read_at,
            "created_at": msg.created_at,
        }

    async def _get_participant_name(self, db: AsyncSession, ptype: str, pid: str) -> str:
        if ptype == "user":
            return await self._get_user_name(db, pid)
        return await self._get_lawyer_name(db, pid)

    async def _get_user_name(self, db: AsyncSession, user_id: str) -> str:
        result = await db.execute(select(User.name).where(User.id == user_id))
        return result.scalar() or "用户"

    async def _get_lawyer_name(self, db: AsyncSession, lawyer_id: str) -> str:
        result = await db.execute(select(Lawyer.name).where(Lawyer.id == lawyer_id))
        return result.scalar() or "律师"


# Singleton
messaging_service = MessagingService()
