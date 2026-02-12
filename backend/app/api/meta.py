from typing import Any

from fastapi import APIRouter

from app.services.case_tags_service import CaseTagsService

router = APIRouter(prefix="/meta", tags=["meta"])


@router.get("/case-tags", response_model=list[dict[str, Any]])
def get_case_tags():
    """
    Get the hierarchical structure of case tags (causes of action).
    """
    service = CaseTagsService()
    return service.get_tags(max_depth=3)
