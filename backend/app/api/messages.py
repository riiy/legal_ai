"""
Messaging API router.

Provides REST endpoints for conversations and messages.
Supports both user and lawyer authentication via a dual-auth helper.
"""

import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_lawyer, get_current_user
from app.database import get_db
from app.models import Case, Lawyer, User
from app.schemas.messaging import (
    ConversationCreateRequest,
    ConversationListResponse,
    MessageSendRequest,
    MessagesListResponse,
    UnreadCountResponse,
)
from app.services.file_upload_service import file_upload_service
from app.services.messaging_service import messaging_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/messages", tags=["messages"])


# ---- Auth helpers ----


async def get_participant_from_user(
    current_user: User = Depends(get_current_user),
) -> tuple[str, str, str]:
    """Extract participant info from user token."""
    return ("user", current_user.id, current_user.name)


async def get_participant_from_lawyer(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
) -> tuple[str, str, str]:
    """Extract participant info from lawyer token."""
    return ("lawyer", current_lawyer.id, current_lawyer.name)


# ---- User endpoints ----


@router.get("/user/conversations", response_model=ConversationListResponse)
async def get_user_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all conversations for the current user."""
    conversations = await messaging_service.get_conversations(db, "user", current_user.id)
    total_unread = sum(c["unread_count"] for c in conversations)
    return {"conversations": conversations, "total_unread": total_unread}


@router.get("/user/conversations/{conversation_id}/messages", response_model=MessagesListResponse)
async def get_user_messages(
    conversation_id: str,
    before: str | None = None,
    since: str | None = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get messages for a conversation (user view). Supports polling via ?since= param."""
    try:
        messages, has_more = await messaging_service.get_messages(
            db,
            conversation_id,
            "user",
            current_user.id,
            before_id=before,
            since=since,
            limit=min(limit, 100),
        )
        return {"messages": messages, "has_more": has_more}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.post("/user/conversations/{conversation_id}/messages")
async def send_user_message(
    conversation_id: str,
    msg: MessageSendRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a text message as a user."""
    try:
        result = await messaging_service.send_message(
            db,
            conversation_id,
            "user",
            current_user.id,
            content=msg.content,
            message_type=msg.message_type,
        )
        await db.commit()
        return result
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/user/conversations/{conversation_id}/messages/upload")
async def upload_user_attachment(
    conversation_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload a file attachment as a user."""
    try:
        url, name, size, msg_type = await file_upload_service.save_upload(file)
        result = await messaging_service.send_message(
            db,
            conversation_id,
            "user",
            current_user.id,
            content=name,
            message_type=msg_type,
            attachment_url=url,
            attachment_name=name,
            attachment_size=size,
        )
        await db.commit()
        return result
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/user/conversations/{conversation_id}/read")
async def mark_user_read(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Mark all messages in a conversation as read (user side)."""
    try:
        count = await messaging_service.mark_as_read(db, conversation_id, "user", current_user.id)
        await db.commit()
        return {"marked_count": count}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.get("/user/unread-count", response_model=UnreadCountResponse)
async def get_user_unread_count(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get total unread message count for badge display."""
    total = await messaging_service.get_total_unread_count(db, "user", current_user.id)
    return {"total_unread": total}


@router.get("/user/search")
async def search_user_messages(
    q: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Search messages across all user conversations."""
    if not q or len(q.strip()) == 0:
        raise HTTPException(status_code=400, detail="搜索关键词不能为空")
    messages = await messaging_service.search_messages(db, "user", current_user.id, q.strip())
    return {"messages": messages}


# ---- Lawyer endpoints ----


@router.post("/lawyer/conversations")
async def create_lawyer_conversation(
    req: ConversationCreateRequest,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Lawyer creates a conversation for an unlocked case."""
    from sqlalchemy import select

    # Get case to find user_id
    result = await db.execute(select(Case).where(Case.id == req.case_id))
    case = result.scalars().first()
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")

    try:
        lawyer_name = current_lawyer.name
        conv = await messaging_service.create_conversation(db, req.case_id, case.user_id, current_lawyer.id)
        await db.commit()
        await db.refresh(conv)
        return {
            "id": conv.id,
            "case_id": conv.case_id,
            "user_id": conv.user_id,
            "lawyer_id": conv.lawyer_id,
            "user_name": "",
            "lawyer_name": lawyer_name,
            "status": conv.status,
            "last_message": None,
            "unread_count": 0,
            "last_message_at": conv.last_message_at,
            "created_at": conv.created_at,
        }
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.get("/lawyer/conversations", response_model=ConversationListResponse)
async def get_lawyer_conversations(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Get all conversations for the current lawyer."""
    conversations = await messaging_service.get_conversations(db, "lawyer", current_lawyer.id)
    total_unread = sum(c["unread_count"] for c in conversations)
    return {"conversations": conversations, "total_unread": total_unread}


@router.get("/lawyer/conversations/{conversation_id}/messages", response_model=MessagesListResponse)
async def get_lawyer_messages(
    conversation_id: str,
    before: str | None = None,
    since: str | None = None,
    limit: int = 50,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Get messages for a conversation (lawyer view). Supports polling via ?since= param."""
    try:
        messages, has_more = await messaging_service.get_messages(
            db,
            conversation_id,
            "lawyer",
            current_lawyer.id,
            before_id=before,
            since=since,
            limit=min(limit, 100),
        )
        return {"messages": messages, "has_more": has_more}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.post("/lawyer/conversations/{conversation_id}/messages")
async def send_lawyer_message(
    conversation_id: str,
    msg: MessageSendRequest,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Send a text message as a lawyer."""
    try:
        result = await messaging_service.send_message(
            db,
            conversation_id,
            "lawyer",
            current_lawyer.id,
            content=msg.content,
            message_type=msg.message_type,
        )
        await db.commit()
        return result
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/lawyer/conversations/{conversation_id}/messages/upload")
async def upload_lawyer_attachment(
    conversation_id: str,
    file: UploadFile = File(...),
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Upload a file attachment as a lawyer."""
    try:
        url, name, size, msg_type = await file_upload_service.save_upload(file)
        result = await messaging_service.send_message(
            db,
            conversation_id,
            "lawyer",
            current_lawyer.id,
            content=name,
            message_type=msg_type,
            attachment_url=url,
            attachment_name=name,
            attachment_size=size,
        )
        await db.commit()
        return result
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/lawyer/conversations/{conversation_id}/read")
async def mark_lawyer_read(
    conversation_id: str,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Mark all messages in a conversation as read (lawyer side)."""
    try:
        count = await messaging_service.mark_as_read(db, conversation_id, "lawyer", current_lawyer.id)
        await db.commit()
        return {"marked_count": count}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.get("/lawyer/unread-count", response_model=UnreadCountResponse)
async def get_lawyer_unread_count(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Get total unread message count for badge display."""
    total = await messaging_service.get_total_unread_count(db, "lawyer", current_lawyer.id)
    return {"total_unread": total}


@router.get("/lawyer/search")
async def search_lawyer_messages(
    q: str,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Search messages across all lawyer conversations."""
    if not q or len(q.strip()) == 0:
        raise HTTPException(status_code=400, detail="搜索关键词不能为空")
    messages = await messaging_service.search_messages(db, "lawyer", current_lawyer.id, q.strip())
    return {"messages": messages}
