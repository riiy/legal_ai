"""
Experiment Service — A/B testing framework for prompt versions.

Uses deterministic user-id hashing for traffic splitting,
ensuring each user always sees the same variant.
"""

from __future__ import annotations

import hashlib
import logging
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.prompt_metric import PromptExperiment, PromptMetric

logger = logging.getLogger(__name__)


def _hash_user_to_bucket(user_id: str, experiment_id: str) -> int:
    """Deterministic hash: same user+experiment always returns same bucket (0-99)."""
    digest = hashlib.md5(f"{user_id}:{experiment_id}".encode()).hexdigest()
    return int(digest, 16) % 100


class ExperimentService:
    """Manages prompt A/B testing experiments."""

    def __init__(self):
        # In-memory cache of running experiments (refreshed on query)
        self._running_cache: dict[str, PromptExperiment] = {}

    # ── Experiment Lifecycle ────────────────────────────────────────────

    async def create_experiment(
        self,
        db: AsyncSession,
        name: str,
        prompt_type: str,
        control_version: str,
        treatment_version: str,
        traffic_split: float = 0.5,
        min_sample_size: int = 100,
    ) -> dict[str, Any]:
        """Create a new experiment in draft status."""
        experiment = PromptExperiment(
            name=name,
            prompt_type=prompt_type,
            control_version=control_version,
            treatment_version=treatment_version,
            traffic_split=traffic_split,
            min_sample_size=min_sample_size,
            status="draft",
        )
        db.add(experiment)
        await db.commit()
        await db.refresh(experiment)
        logger.info(f"Created experiment: {name} ({control_version} vs {treatment_version})")
        return self._to_dict(experiment)

    async def start_experiment(self, db: AsyncSession, experiment_id: str) -> dict[str, Any]:
        """Start an experiment — sets status to running."""
        exp = await self._get_experiment(db, experiment_id)
        if exp.status != "draft":
            raise ValueError(f"Cannot start experiment in '{exp.status}' status")

        exp.status = "running"
        exp.start_time = datetime.now(UTC)
        await db.commit()
        await db.refresh(exp)

        # Update cache
        self._running_cache[exp.prompt_type] = exp
        logger.info(f"Started experiment: {exp.name}")
        return self._to_dict(exp)

    async def stop_experiment(self, db: AsyncSession, experiment_id: str) -> dict[str, Any]:
        """Stop an experiment."""
        exp = await self._get_experiment(db, experiment_id)
        if exp.status != "running":
            raise ValueError(f"Cannot stop experiment in '{exp.status}' status")

        exp.status = "completed"
        exp.end_time = datetime.now(UTC)
        await db.commit()
        await db.refresh(exp)

        # Remove from cache
        self._running_cache.pop(exp.prompt_type, None)
        logger.info(f"Stopped experiment: {exp.name}")
        return self._to_dict(exp)

    # ── Traffic Routing ─────────────────────────────────────────────────

    def get_variant(
        self,
        prompt_type: str,
        user_id: str | None,
        default_version: str,
    ) -> tuple[str, str | None, str | None]:
        """
        Determine which version a user should see.

        Returns (version, experiment_id, variant_name).
        Pure computation, no IO. <0.01ms.
        """
        if not user_id:
            return default_version, None, None

        exp = self._running_cache.get(prompt_type)
        if not exp:
            return default_version, None, None

        bucket = _hash_user_to_bucket(user_id, exp.id)
        if bucket < int(exp.traffic_split * 100):
            return exp.treatment_version, exp.id, "treatment"
        return exp.control_version, exp.id, "control"

    async def refresh_cache(self, db: AsyncSession) -> None:
        """Reload running experiments from DB into memory cache."""
        result = await db.execute(select(PromptExperiment).where(PromptExperiment.status == "running"))
        experiments = result.scalars().all()
        self._running_cache = {exp.prompt_type: exp for exp in experiments}
        logger.info(f"Refreshed experiment cache: {len(experiments)} running experiments")

    # ── Analysis ────────────────────────────────────────────────────────

    async def get_experiment_results(self, db: AsyncSession, experiment_id: str) -> dict[str, Any]:
        """Get experiment results with per-variant metrics."""
        exp = await self._get_experiment(db, experiment_id)

        # Query metrics for each variant
        results = {}
        for variant_name in ("control", "treatment"):
            result = await db.execute(
                select(
                    PromptMetric.variant,
                    PromptMetric.prompt_version,
                    func.count().label("n"),
                    func.avg(PromptMetric.latency_ms).label("avg_latency"),
                    func.avg(PromptMetric.total_tokens).label("avg_tokens"),
                    func.avg(PromptMetric.estimated_cost_usd).label("avg_cost"),
                    func.avg(PromptMetric.schema_validation_score).label("avg_schema"),
                    func.avg(PromptMetric.output_completeness).label("avg_completeness"),
                    func.avg(case((PromptMetric.is_success.is_(True), 1.0), else_=0.0)).label("success_rate"),
                )
                .where(
                    PromptMetric.experiment_id == experiment_id,
                    PromptMetric.variant == variant_name,
                )
                .group_by(PromptMetric.variant, PromptMetric.prompt_version)
            )
            row = result.first()
            if row:
                results[variant_name] = {
                    "version": row.prompt_version,
                    "sample_count": row.n,
                    "avg_latency_ms": round(float(row.avg_latency or 0), 2),
                    "avg_tokens": round(float(row.avg_tokens or 0), 1),
                    "avg_cost_usd": round(float(row.avg_cost or 0), 8),
                    "avg_schema_score": round(float(row.avg_schema or 0), 1),
                    "avg_completeness": round(float(row.avg_completeness or 0), 4),
                    "success_rate": round(float(row.success_rate or 0), 4),
                }
            else:
                results[variant_name] = {"version": None, "sample_count": 0}

        return {
            "experiment": self._to_dict(exp),
            "results": results,
            "is_significant": self._check_sample_size(results, exp.min_sample_size),
        }

    async def list_experiments(self, db: AsyncSession, status: str | None = None) -> list[dict[str, Any]]:
        """List all experiments, optionally filtered by status."""
        query = select(PromptExperiment).order_by(PromptExperiment.created_at.desc())
        if status:
            query = query.where(PromptExperiment.status == status)
        result = await db.execute(query)
        return [self._to_dict(exp) for exp in result.scalars().all()]

    # ── Helpers ──────────────────────────────────────────────────────────

    async def _get_experiment(self, db: AsyncSession, experiment_id: str) -> PromptExperiment:
        result = await db.execute(select(PromptExperiment).where(PromptExperiment.id == experiment_id))
        exp = result.scalar_one_or_none()
        if not exp:
            raise ValueError(f"Experiment not found: {experiment_id}")
        return exp

    @staticmethod
    def _check_sample_size(results: dict, min_size: int) -> bool:
        """Check if both variants have enough samples."""
        for variant in ("control", "treatment"):
            if results.get(variant, {}).get("sample_count", 0) < min_size:
                return False
        return True

    @staticmethod
    def _to_dict(exp: PromptExperiment) -> dict[str, Any]:
        return {
            "id": exp.id,
            "name": exp.name,
            "prompt_type": exp.prompt_type,
            "control_version": exp.control_version,
            "treatment_version": exp.treatment_version,
            "traffic_split": exp.traffic_split,
            "status": exp.status,
            "min_sample_size": exp.min_sample_size,
            "start_time": exp.start_time.isoformat() if exp.start_time else None,
            "end_time": exp.end_time.isoformat() if exp.end_time else None,
            "conclusion": exp.conclusion,
            "created_at": exp.created_at.isoformat() if exp.created_at else None,
        }


# Global singleton
experiment_service = ExperimentService()
