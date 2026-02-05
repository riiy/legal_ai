"""
Legal Cases API - Similar Case Search Endpoints

Provides endpoints for searching and retrieving similar legal cases.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.database import get_db
from app.services.case_search_service import case_search_service
from app.schemas import (
    SimilarCaseSearchRequest,
    SimilarCaseSearchResponse,
    SimilarCaseDetail,
    LegalProvision,
)
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/legal-cases", tags=["legal-cases"])


@router.post("/search", response_model=SimilarCaseSearchResponse)
async def search_similar_cases(
    request: SimilarCaseSearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Search for similar legal cases based on a query.
    
    Uses hybrid search combining semantic similarity (embeddings) and
    keyword matching (full-text search) for optimal results.
    
    - **query**: The case description or search text (min 10 characters)
    - **caseType**: Optional filter by case type (e.g., "民事案件", "刑事案件")
    - **limit**: Number of results to return (1-20, default 5)
    """
    try:
        results = await case_search_service.search_similar_cases(
            db=db,
            query_text=request.query,
            case_type=request.case_type,
            limit=request.limit
        )
        
        # Convert results to response schema
        cases = []
        for r in results:
            legal_provisions = [
                LegalProvision(tkx=p.get("tkx"), fgid=p.get("fgid"), fgmc=p.get("fgmc"))
                for p in (r.get("legal_provisions") or [])
            ]
            
            cases.append(SimilarCaseDetail(
                id=r["id"],
                case_number=r["case_number"],
                title=r["title"],
                court_name=r.get("court_name"),
                case_type=r.get("case_type"),
                procedure_stage=r.get("procedure_stage"),
                judgment_date=r.get("judgment_date"),
                case_categories=r.get("case_categories", []),
                keywords=r.get("keywords", []),
                similarity_score=r.get("similarity_score", 0),
                facts_summary=r.get("facts_summary"),
                court_opinion=r.get("court_opinion"),
                judgment_result=r.get("judgment_result"),
                legal_provisions=legal_provisions,
                semantic_score=r.get("semantic_score"),
                keyword_score=r.get("keyword_score"),
            ))
        
        return SimilarCaseSearchResponse(
            cases=cases,
            total=len(cases),
            query=request.query
        )
        
    except Exception as e:
        logger.error(f"Error searching similar cases: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="搜索失败，请稍后重试"
        )


@router.get("/{case_id}", response_model=SimilarCaseDetail)
async def get_legal_case(
    case_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed information about a specific legal case.
    """
    case = await case_search_service.get_case_by_id(db, case_id)
    
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="案例不存在"
        )
    
    legal_provisions = [
        LegalProvision(tkx=p.get("tkx"), fgid=p.get("fgid"), fgmc=p.get("fgmc"))
        for p in (case.legal_provisions or [])
    ]
    
    return SimilarCaseDetail(
        id=case.id,
        case_number=case.case_number,
        title=case.title,
        court_name=case.court_name,
        case_type=case.case_type,
        procedure_stage=case.procedure_stage,
        judgment_date=str(case.judgment_date) if case.judgment_date else None,
        case_categories=case.case_category_texts or [],
        keywords=case.keywords or [],
        similarity_score=0,  # Not applicable for direct lookup
        facts_summary=case.facts_summary,
        court_opinion=case.court_opinion,
        judgment_result=case.judgment_result,
        legal_provisions=legal_provisions,
    )


@router.get("/count/total")
async def get_case_count(db: AsyncSession = Depends(get_db)):
    """Get total number of legal cases in the database."""
    count = await case_search_service.get_case_count(db)
    return {"count": count}
