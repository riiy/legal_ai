"""
Admin API routes for Prompt Metrics dashboard.

All routes require admin authentication.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.admin.auth import get_current_admin
from app.database import get_db
from app.schemas.prompt_metric_schemas import (
    CreateExperimentRequest,
)
from app.services.experiment_service import experiment_service
from app.services.prompt_metrics_service import prompt_metrics_service

router = APIRouter(prefix="/prompt-metrics", tags=["admin-prompt-metrics"])


# ── Metrics Queries ──────────────────────────────────────────────────────


@router.get("/overview")
async def get_metrics_overview(
    hours_back: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
    _admin=Depends(get_current_admin),
):
    """Dashboard overview with aggregated metrics per prompt type/version."""
    return await prompt_metrics_service.get_overview(db, hours_back=hours_back)


@router.get("/trend")
async def get_metrics_trend(
    prompt_type: str | None = Query(None),
    hours_back: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
    _admin=Depends(get_current_admin),
):
    """Time-series trend data bucketed by hour."""
    return await prompt_metrics_service.get_trend(db, prompt_type=prompt_type, hours_back=hours_back)


@router.get("/compare")
async def get_version_comparison(
    prompt_type: str = Query(...),
    days_back: int = Query(7, ge=1, le=90),
    db: AsyncSession = Depends(get_db),
    _admin=Depends(get_current_admin),
):
    """Compare metrics across different prompt versions."""
    return await prompt_metrics_service.get_version_comparison(db, prompt_type=prompt_type, days_back=days_back)


@router.get("/quality")
async def get_quality_report(
    prompt_type: str | None = Query(None),
    hours_back: int = Query(24, ge=1, le=720),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    _admin=Depends(get_current_admin),
):
    """Quality-focused report: parse failures, errors, low scores."""
    return await prompt_metrics_service.get_quality_report(
        db, prompt_type=prompt_type, hours_back=hours_back, limit=limit
    )


# ── Experiments ──────────────────────────────────────────────────────────


@router.get("/experiments")
async def list_experiments(
    status: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    _admin=Depends(get_current_admin),
):
    """List all A/B testing experiments."""
    return await experiment_service.list_experiments(db, status=status)


@router.post("/experiments")
async def create_experiment(
    request: CreateExperimentRequest,
    db: AsyncSession = Depends(get_db),
    _admin=Depends(get_current_admin),
):
    """Create a new prompt A/B testing experiment."""
    try:
        return await experiment_service.create_experiment(
            db,
            name=request.name,
            prompt_type=request.prompt_type,
            control_version=request.control_version,
            treatment_version=request.treatment_version,
            traffic_split=request.traffic_split,
            min_sample_size=request.min_sample_size,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/experiments/{experiment_id}/start")
async def start_experiment(
    experiment_id: str,
    db: AsyncSession = Depends(get_db),
    _admin=Depends(get_current_admin),
):
    """Start a draft experiment."""
    try:
        return await experiment_service.start_experiment(db, experiment_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/experiments/{experiment_id}/stop")
async def stop_experiment(
    experiment_id: str,
    db: AsyncSession = Depends(get_db),
    _admin=Depends(get_current_admin),
):
    """Stop a running experiment."""
    try:
        return await experiment_service.stop_experiment(db, experiment_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/experiments/{experiment_id}/results")
async def get_experiment_results(
    experiment_id: str,
    db: AsyncSession = Depends(get_db),
    _admin=Depends(get_current_admin),
):
    """Get results for a specific experiment."""
    try:
        return await experiment_service.get_experiment_results(db, experiment_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
