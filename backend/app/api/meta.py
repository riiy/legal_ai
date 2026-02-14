from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.case_tags_service import CaseTagsService

router = APIRouter(prefix="/meta", tags=["meta"])


@router.get("/case-tags", response_model=list[dict[str, Any]])
async def get_case_tags(db: AsyncSession = Depends(get_db)):
    """
    Get the hierarchical structure of case tags (causes of action).
    """
    service = CaseTagsService()
    return await service.get_tags(db, max_depth=3)
