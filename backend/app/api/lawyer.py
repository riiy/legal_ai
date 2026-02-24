import ipaddress
import logging

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_lawyer
from app.database import get_db
from app.models import Lawyer
from app.schemas import (
    AuthResponse,
    LawyerCreate,
    LawyerLogin,
    LawyerResponse,
    LawyerUpdate,
    RecommendationExplanation,
    RecommendedLawyerResponse,
    RecommendRequest,
)
from app.services.auth_service import login_account, register_account
from app.services.rate_limit_service import check_rate_limit
from app.services.recommendation_service import RecommendationService
from app.utils.ip_utils import get_location_from_ip

router = APIRouter(prefix="/lawyer", tags=["lawyer"])

logger = logging.getLogger(__name__)


@router.post("/auth/register", response_model=AuthResponse)
async def register_lawyer(
    lawyer: LawyerCreate,
    db: AsyncSession = Depends(get_db),
    invitation_code: str | None = Query(None, description="邀请码"),
):
    new_lawyer, access_token = await register_account(
        role="lawyer",
        email=lawyer.email,
        password=lawyer.password,
        name=lawyer.name or "",
        invitation_code=invitation_code,
        db=db,
        law_firm=lawyer.law_firm or "",
        license_number=lawyer.license_number or "",
        specialties=lawyer.specialties or [],
        phone=lawyer.phone or "",
    )

    return {"lawyer": new_lawyer, "session": {"access_token": access_token, "token_type": "bearer"}}


@router.post("/auth/login", response_model=AuthResponse)
async def login_lawyer(credentials: LawyerLogin, db: AsyncSession = Depends(get_db)):
    return await login_account(
        role="lawyer",
        email=credentials.email,
        password=credentials.password,
        db=db,
    )


@router.get("/auth/me", response_model=LawyerResponse)
async def read_lawyer_me(current_lawyer: Lawyer = Depends(get_current_lawyer)):
    return current_lawyer


@router.put("/profile", response_model=LawyerResponse)
async def update_lawyer_profile(
    update_data: LawyerUpdate, current_lawyer: Lawyer = Depends(get_current_lawyer), db: AsyncSession = Depends(get_db)
):
    # Only update provided fields
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(current_lawyer, key, value)

    db.add(current_lawyer)
    await db.commit()
    await db.refresh(current_lawyer)
    return current_lawyer


@router.post("/recommend", response_model=list[RecommendedLawyerResponse])
async def recommend_lawyers(request: RecommendRequest, req: Request, db: AsyncSession = Depends(get_db)):
    """Recommend lawyers based on case details, returning scored results with explainability."""
    # Rate limiting for this unauthenticated endpoint
    client_ip = req.client.host if req.client else "unknown"
    forwarded = req.headers.get("X-Forwarded-For")
    if forwarded:
        candidate_ip = forwarded.split(",")[0].strip()
        try:
            ipaddress.ip_address(candidate_ip)
            client_ip = candidate_ip
        except ValueError:
            pass  # Ignore malformed X-Forwarded-For; fall back to direct client IP

    if not await check_rate_limit(client_ip, db, limit=30):
        raise HTTPException(status_code=429, detail="请求过于频繁，请稍后再试")

    # 如果请求中未包含位置信息，尝试通过 IP 获取
    user_location = request.user_location
    if not user_location:
        location = await get_location_from_ip(client_ip)
        if location:
            user_location = location

    try:
        scored_lawyers = await RecommendationService.get_scored_recommendations(
            db,
            request,
            user_location_override=user_location,
        )
    except Exception:
        logger.exception("Recommendation engine error for field=%s", request.legal_field)
        raise HTTPException(status_code=500, detail="推荐服务暂时不可用，请稍后再试")

    # Convert ScoredLawyer to RecommendedLawyerResponse
    results = []
    for sl in scored_lawyers:
        lawyer_data = sl.to_lawyer()
        response = RecommendedLawyerResponse.model_validate(lawyer_data)
        response.match_score = sl.match_score_percent
        response.match_highlights = sl.match_highlights
        response.explanations = [
            RecommendationExplanation(
                dimension=r.dimension,
                score=round(r.score, 3),
                weight=round(r.weight, 3),
                weighted_score=round(r.weighted_score, 4),
                reason=r.explanation,
            )
            for r in sl.results
        ]
        results.append(response)

    return results


# Public endpoint (mounted at /lawyers in main.py, but here we define logic)
# To keep structure clean, lets define a separate function or router for public lawyers if needed.
# For now, I will add a separate router for public endpoints or just mount this one carefully.
# Given the requirement, I will add it here but with a different path prefix logic in main.py or just use absolute path in router
