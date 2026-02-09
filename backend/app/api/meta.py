from fastapi import APIRouter
from typing import List, Dict, Any
from app.services.case_tags_service import CaseTagsService

router = APIRouter(prefix="/meta", tags=["meta"])


@router.get("/case-tags", response_model=List[Dict[str, Any]])
def get_case_tags():
    """
    Get the hierarchical structure of case tags (causes of action).
    """
    service = CaseTagsService()
    return service.get_tags(max_depth=3)
