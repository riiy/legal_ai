"""
Prompt Metrics Service

Three-tier architecture for zero-impact metrics collection:
  1. In-memory deque buffer (sync, O(1) append in AI call path)
  2. Background periodic flush (async, every N seconds)
  3. Batch INSERT to PostgreSQL (independent session)

Also provides aggregation queries and quality evaluation utilities.
"""

from __future__ import annotations

import asyncio
import logging
import uuid
from collections import deque
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import case, func, insert, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import SessionLocal
from app.models.prompt_metric import PromptMetric

logger = logging.getLogger(__name__)


# ═════════════════════════════════════════════════════════════════════════════
# Cost Pricing Table
# ═════════════════════════════════════════════════════════════════════════════

MODEL_PRICING: dict[str, dict[str, float]] = {
    "gpt-4o": {"input": 2.50 / 1_000_000, "output": 10.00 / 1_000_000},
    "gpt-4o-mini": {"input": 0.15 / 1_000_000, "output": 0.60 / 1_000_000},
    "o1": {"input": 15.00 / 1_000_000, "output": 60.00 / 1_000_000},
    "o1-mini": {"input": 3.00 / 1_000_000, "output": 12.00 / 1_000_000},
    "gemini-2.0-flash": {"input": 0.10 / 1_000_000, "output": 0.40 / 1_000_000},
    "gemini-2.5-pro-preview-03-25": {"input": 1.25 / 1_000_000, "output": 10.00 / 1_000_000},
}


def estimate_cost(model: str, input_tokens: int = 0, output_tokens: int = 0) -> float:
    """Estimate USD cost for a request. Returns 0.0 for unknown models."""
    pricing = MODEL_PRICING.get(model, {})
    if not pricing:
        return 0.0
    return input_tokens * pricing.get("input", 0) + output_tokens * pricing.get("output", 0)


# ═════════════════════════════════════════════════════════════════════════════
# Quality Evaluation (pure in-memory, <0.1ms)
# ═════════════════════════════════════════════════════════════════════════════

# Required fields per prompt type for completeness scoring
REQUIRED_FIELDS: dict[str, list[str]] = {
    "case_analysis": [
        "title",
        "summary",
        "win_rate",
        "legal_field",
        "dispute_focus",
        "logic_chain",
        "evidence_evaluation",
        "verdict_forecast",
        "next_steps",
    ],
    "evidence_analysis": ["item", "status", "proof_objective"],
    "chat_system": ["response", "suggested_replies"],
    "verdict_generation": [],  # Free-form text, no required fields
}


def evaluate_quality(
    prompt_type: str,
    parsed_result: Any,
    json_parse_success: bool,
    json_repair_used: bool,
) -> dict[str, Any]:
    """
    Evaluate output quality. Pure dict operations, no IO.

    Returns dict with schema_validation_score (0-100) and
    output_completeness (0.0-1.0).
    """
    required = REQUIRED_FIELDS.get(prompt_type, [])
    if not required:
        return {
            "schema_validation_score": 100 if json_parse_success else 0,
            "output_completeness": 1.0 if json_parse_success else 0.0,
        }

    if isinstance(parsed_result, dict):
        present = sum(1 for f in required if f in parsed_result and parsed_result[f])
        completeness = present / len(required) if required else 1.0
        score = int(completeness * 100)
    elif isinstance(parsed_result, list):
        # For list outputs (evidence_analysis), check first item
        if parsed_result and isinstance(parsed_result[0], dict):
            item = parsed_result[0]
            present = sum(1 for f in required if f in item and item[f])
            completeness = present / len(required) if required else 1.0
            score = int(completeness * 100)
        else:
            completeness = 0.0
            score = 0
    else:
        completeness = 0.0
        score = 0

    return {
        "schema_validation_score": score,
        "output_completeness": round(completeness, 3),
    }


# ═════════════════════════════════════════════════════════════════════════════
# Metrics Buffer (sync, zero-latency)
# ═════════════════════════════════════════════════════════════════════════════


class MetricsBuffer:
    """Thread-safe in-memory buffer. Only append() is called in the AI path."""

    def __init__(self, max_size: int = 10_000):
        self._buffer: deque[dict[str, Any]] = deque(maxlen=max_size)
        self._lock = asyncio.Lock()
        self._overflow_count = 0

    def append(self, metric: dict[str, Any]) -> None:
        """O(1), never blocks. Drops oldest if buffer full."""
        if len(self._buffer) >= (self._buffer.maxlen or 10_000):
            self._overflow_count += 1
        self._buffer.append(metric)

    async def drain(self) -> list[dict[str, Any]]:
        """Atomically take all items from buffer."""
        async with self._lock:
            items = list(self._buffer)
            self._buffer.clear()
            return items

    @property
    def size(self) -> int:
        return len(self._buffer)

    @property
    def overflow_count(self) -> int:
        return self._overflow_count


# ═════════════════════════════════════════════════════════════════════════════
# Metrics Flusher (background coroutine)
# ═════════════════════════════════════════════════════════════════════════════


class MetricsFlusher:
    """Periodically drains buffer and batch-inserts into PostgreSQL."""

    def __init__(
        self,
        buffer: MetricsBuffer,
        flush_interval_s: float = 30.0,
        batch_size: int = 500,
    ):
        self.buffer = buffer
        self.interval = flush_interval_s
        self.batch_size = batch_size
        self._task: asyncio.Task | None = None
        self._total_flushed = 0
        self._flush_errors = 0

    async def start(self) -> None:
        """Start background flush loop. Call from FastAPI lifespan."""
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._flush_loop(), name="metrics_flusher")
            logger.info(f"MetricsFlusher started (interval={self.interval}s, batch={self.batch_size})")

    async def stop(self) -> None:
        """Stop flush loop and do a final flush. Call from FastAPI lifespan."""
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        # Final flush to avoid data loss on shutdown
        await self._flush_once()
        logger.info(f"MetricsFlusher stopped. Total flushed: {self._total_flushed}")

    async def _flush_loop(self) -> None:
        """Main loop — runs until cancelled."""
        while True:
            try:
                await asyncio.sleep(self.interval)
                await self._flush_once()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._flush_errors += 1
                logger.error(f"MetricsFlusher error: {e}", exc_info=True)
                # Continue running despite errors
                await asyncio.sleep(5)

    async def _flush_once(self) -> None:
        """Drain buffer and batch INSERT into DB."""
        items = await self.buffer.drain()
        if not items:
            return

        # Process in batches to avoid oversized SQL statements
        for i in range(0, len(items), self.batch_size):
            batch = items[i : i + self.batch_size]
            try:
                async with SessionLocal() as session:
                    await session.execute(insert(PromptMetric), batch)
                    await session.commit()
                self._total_flushed += len(batch)
            except Exception as e:
                self._flush_errors += 1
                logger.error(
                    f"Failed to flush {len(batch)} metrics to DB: {e}",
                    exc_info=True,
                )
                # Data is lost for this batch, but service continues

        if items:
            logger.info(f"Flushed {len(items)} prompt metrics to DB")

    @property
    def stats(self) -> dict[str, Any]:
        return {
            "total_flushed": self._total_flushed,
            "flush_errors": self._flush_errors,
            "buffer_size": self.buffer.size,
            "buffer_overflow_count": self.buffer.overflow_count,
        }


# ═════════════════════════════════════════════════════════════════════════════
# Prompt Metrics Service (main entry point)
# ═════════════════════════════════════════════════════════════════════════════


class PromptMetricsService:
    """
    Main service for prompt metrics collection and analysis.

    Usage in AIService:
        self.metrics_service.collect(...)  # sync, <0.01ms
    """

    def __init__(self):
        self.enabled = settings.METRICS_ENABLED
        self.buffer = MetricsBuffer(max_size=settings.METRICS_BUFFER_SIZE)
        self.flusher = MetricsFlusher(
            buffer=self.buffer,
            flush_interval_s=settings.METRICS_FLUSH_INTERVAL_S,
            batch_size=settings.METRICS_BATCH_INSERT_SIZE,
        )

    def collect(
        self,
        *,
        prompt_type: str,
        prompt_version: str,
        total_tokens: int = 0,
        input_tokens: int = 0,
        output_tokens: int = 0,
        latency_ms: float = 0.0,
        provider: str = "",
        model: str = "",
        json_parse_success: bool | None = None,
        json_repair_used: bool | None = None,
        parsed_result: Any = None,
        is_success: bool = True,
        error_type: str | None = None,
        error_message: str | None = None,
        raw_output_sample: str | None = None,
        case_id: str | None = None,
        user_id: str | None = None,
        experiment_id: str | None = None,
        variant: str | None = None,
    ) -> None:
        """
        Record a metric. Called synchronously in the AI request path.
        Only appends to in-memory deque — O(1), no IO, <0.01ms.
        """
        if not self.enabled:
            return

        # Quality evaluation (pure in-memory)
        quality = {}
        if json_parse_success is not None and parsed_result is not None:
            quality = evaluate_quality(prompt_type, parsed_result, json_parse_success, json_repair_used or False)

        # Cost estimation (pure arithmetic)
        cost = estimate_cost(model, input_tokens, output_tokens)

        # Truncate raw output for debug storage
        sample = None
        if raw_output_sample:
            sample = raw_output_sample[:500]

        metric = {
            "id": str(uuid.uuid4()),
            "request_id": str(uuid.uuid4()),
            "case_id": case_id,
            "user_id": user_id,
            "prompt_type": prompt_type,
            "prompt_version": prompt_version,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens or (input_tokens + output_tokens),
            "latency_ms": round(latency_ms, 2),
            "estimated_cost_usd": round(cost, 8),
            "provider": provider,
            "model": model,
            "json_parse_success": json_parse_success,
            "json_repair_used": json_repair_used,
            "schema_validation_score": quality.get("schema_validation_score"),
            "output_completeness": quality.get("output_completeness"),
            "experiment_id": experiment_id,
            "variant": variant,
            "error_type": error_type,
            "error_message": error_message,
            "is_success": is_success,
            "raw_output_sample": sample,
            "created_at": datetime.now(UTC),
        }

        self.buffer.append(metric)

    # ── Aggregation Queries ─────────────────────────────────────────────

    async def get_overview(self, db: AsyncSession, hours_back: int = 24) -> dict[str, Any]:
        """Dashboard overview: aggregated metrics for the last N hours."""
        cutoff = datetime.now(UTC) - timedelta(hours=hours_back)

        result = await db.execute(
            select(
                PromptMetric.prompt_type,
                PromptMetric.prompt_version,
                func.count().label("total_requests"),
                func.avg(
                    case(
                        (PromptMetric.is_success.is_(True), 1.0),
                        else_=0.0,
                    )
                ).label("success_rate"),
                func.avg(PromptMetric.latency_ms).label("avg_latency_ms"),
                func.sum(PromptMetric.total_tokens).label("total_tokens"),
                func.sum(PromptMetric.estimated_cost_usd).label("total_cost_usd"),
                func.avg(PromptMetric.schema_validation_score).label("avg_schema_score"),
                func.avg(PromptMetric.output_completeness).label("avg_completeness"),
            )
            .where(PromptMetric.created_at >= cutoff)
            .group_by(PromptMetric.prompt_type, PromptMetric.prompt_version)
            .order_by(PromptMetric.prompt_type, PromptMetric.prompt_version)
        )

        rows = result.all()
        return {
            "hours_back": hours_back,
            "groups": [
                {
                    "prompt_type": r.prompt_type,
                    "prompt_version": r.prompt_version,
                    "total_requests": r.total_requests,
                    "success_rate": round(float(r.success_rate or 0), 4),
                    "avg_latency_ms": round(float(r.avg_latency_ms or 0), 2),
                    "total_tokens": int(r.total_tokens or 0),
                    "total_cost_usd": round(float(r.total_cost_usd or 0), 6),
                    "avg_schema_score": round(float(r.avg_schema_score or 0), 1),
                    "avg_completeness": round(float(r.avg_completeness or 0), 4),
                }
                for r in rows
            ],
            "flusher_stats": self.flusher.stats,
        }

    async def get_trend(
        self,
        db: AsyncSession,
        prompt_type: str | None = None,
        hours_back: int = 24,
        bucket_hours: int = 1,
    ) -> list[dict[str, Any]]:
        """Time-series trend data bucketed by hour."""
        cutoff = datetime.now(UTC) - timedelta(hours=hours_back)

        bucket_expr = func.date_trunc("hour", PromptMetric.created_at)

        query = (
            select(
                bucket_expr.label("bucket"),
                func.count().label("total"),
                func.sum(case((PromptMetric.is_success.is_(True), 1), else_=0)).label("success"),
                func.sum(case((PromptMetric.is_success.is_(False), 1), else_=0)).label("failed"),
                func.avg(PromptMetric.latency_ms).label("avg_latency_ms"),
                func.sum(PromptMetric.total_tokens).label("total_tokens"),
                func.sum(PromptMetric.estimated_cost_usd).label("total_cost_usd"),
            )
            .where(PromptMetric.created_at >= cutoff)
            .group_by(bucket_expr)
            .order_by(bucket_expr)
        )

        if prompt_type:
            query = query.where(PromptMetric.prompt_type == prompt_type)

        result = await db.execute(query)
        return [
            {
                "bucket": r.bucket.isoformat() if r.bucket else None,
                "total": r.total,
                "success": r.success,
                "failed": r.failed,
                "avg_latency_ms": round(float(r.avg_latency_ms or 0), 2),
                "total_tokens": int(r.total_tokens or 0),
                "total_cost_usd": round(float(r.total_cost_usd or 0), 6),
            }
            for r in result.all()
        ]

    async def get_version_comparison(
        self,
        db: AsyncSession,
        prompt_type: str,
        days_back: int = 7,
    ) -> list[dict[str, Any]]:
        """Compare metrics across versions for a given prompt type."""
        cutoff = datetime.now(UTC) - timedelta(days=days_back)

        result = await db.execute(
            select(
                PromptMetric.prompt_version,
                func.count().label("n"),
                func.avg(PromptMetric.latency_ms).label("avg_latency"),
                func.avg(
                    case(
                        (PromptMetric.json_parse_success.is_(True), 1.0),
                        else_=0.0,
                    )
                ).label("json_success_rate"),
                func.avg(PromptMetric.schema_validation_score).label("avg_schema_score"),
                func.avg(PromptMetric.output_completeness).label("avg_completeness"),
                func.avg(PromptMetric.estimated_cost_usd).label("avg_cost"),
                func.avg(PromptMetric.total_tokens).label("avg_tokens"),
            )
            .where(
                PromptMetric.prompt_type == prompt_type,
                PromptMetric.created_at >= cutoff,
            )
            .group_by(PromptMetric.prompt_version)
            .order_by(PromptMetric.prompt_version)
        )

        return [
            {
                "prompt_version": r.prompt_version,
                "sample_count": r.n,
                "avg_latency_ms": round(float(r.avg_latency or 0), 2),
                "json_success_rate": round(float(r.json_success_rate or 0), 4),
                "avg_schema_score": round(float(r.avg_schema_score or 0), 1),
                "avg_completeness": round(float(r.avg_completeness or 0), 4),
                "avg_cost_usd": round(float(r.avg_cost or 0), 8),
                "avg_tokens": round(float(r.avg_tokens or 0), 1),
            }
            for r in result.all()
        ]

    async def get_quality_report(
        self,
        db: AsyncSession,
        prompt_type: str | None = None,
        hours_back: int = 24,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Quality-focused report: parse failures, low scores, errors."""
        cutoff = datetime.now(UTC) - timedelta(hours=hours_back)

        # Recent errors
        error_query = (
            select(PromptMetric)
            .where(
                PromptMetric.created_at >= cutoff,
                PromptMetric.is_success.is_(False),
            )
            .order_by(PromptMetric.created_at.desc())
            .limit(limit)
        )
        if prompt_type:
            error_query = error_query.where(PromptMetric.prompt_type == prompt_type)

        errors_result = await db.execute(error_query)
        errors = errors_result.scalars().all()

        # Parse failure stats
        parse_query = (
            select(
                PromptMetric.prompt_type,
                PromptMetric.prompt_version,
                func.count().label("total"),
                func.sum(case((PromptMetric.json_parse_success.is_(True), 1), else_=0)).label("parse_ok"),
                func.sum(case((PromptMetric.json_repair_used.is_(True), 1), else_=0)).label("repair_used"),
                func.sum(
                    case(
                        (PromptMetric.json_parse_success.is_(False), 1),
                        else_=0,
                    )
                ).label("parse_failed"),
            )
            .where(
                PromptMetric.created_at >= cutoff,
                PromptMetric.json_parse_success.isnot(None),
            )
            .group_by(PromptMetric.prompt_type, PromptMetric.prompt_version)
        )
        if prompt_type:
            parse_query = parse_query.where(PromptMetric.prompt_type == prompt_type)

        parse_result = await db.execute(parse_query)

        return {
            "hours_back": hours_back,
            "parse_stats": [
                {
                    "prompt_type": r.prompt_type,
                    "prompt_version": r.prompt_version,
                    "total": r.total,
                    "parse_ok": r.parse_ok,
                    "repair_used": r.repair_used,
                    "parse_failed": r.parse_failed,
                }
                for r in parse_result.all()
            ],
            "recent_errors": [
                {
                    "id": e.id,
                    "prompt_type": e.prompt_type,
                    "prompt_version": e.prompt_version,
                    "error_type": e.error_type,
                    "error_message": e.error_message,
                    "latency_ms": e.latency_ms,
                    "created_at": e.created_at.isoformat() if e.created_at else None,
                }
                for e in errors
            ],
        }

    async def cleanup_old_metrics(self, db: AsyncSession, days_to_keep: int = 90) -> int:
        """Delete metrics older than N days. Returns count deleted."""
        cutoff = datetime.now(UTC) - timedelta(days=days_to_keep)
        result = await db.execute(
            text("DELETE FROM prompt_metrics WHERE created_at < :cutoff RETURNING id"),
            {"cutoff": cutoff},
        )
        await db.commit()
        count = result.rowcount or 0
        logger.info(f"Cleaned up {count} prompt metrics older than {days_to_keep} days")
        return count


# ── Global singleton ─────────────────────────────────────────────────────

prompt_metrics_service = PromptMetricsService()
