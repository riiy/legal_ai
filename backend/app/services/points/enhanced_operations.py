"""
Enhanced and atomic operations, rollback validation, and system health.

Contains enhanced wrappers around core operations with rollback validation,
atomic transaction handling, and system health monitoring.
"""

# mypy: disable-error-code="attr-defined,assignment,misc,var-annotated"
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Literal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import PointTransaction
from app.services.points_metrics_collector import points_metrics_collector
from app.services.transaction_manager import RetryConfig, transaction_manager


class EnhancedOperationsMixin:
    """Mixin providing enhanced operations with rollback validation and system health."""

    # ==================== Error Rollback and Consistency ====================

    async def validate_operation_rollback(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession,
        expected_balance: int,
        expected_transaction_count: int,
    ) -> dict:
        """
        Validate that an operation rollback left the system in a consistent state.
        """
        if account_type == "user":
            account = await self.get_user_account(account_id, db)
        else:
            account = await self.get_lawyer_account(account_id, db)

        if not account:
            return {
                "consistent": False,
                "error": "Account not found",
                "balance_matches": False,
                "transaction_count_matches": False,
            }

        balance_matches = account.balance == expected_balance

        result = await db.execute(
            select(PointTransaction).where(
                PointTransaction.account_type == account_type, PointTransaction.account_id == account_id
            )
        )
        transactions = list(result.scalars().all())
        actual_transaction_count = len(transactions)
        transaction_count_matches = actual_transaction_count == expected_transaction_count

        is_consistent = balance_matches and transaction_count_matches

        return {
            "consistent": is_consistent,
            "balance_matches": balance_matches,
            "transaction_count_matches": transaction_count_matches,
            "expected_balance": expected_balance,
            "actual_balance": account.balance,
            "expected_transaction_count": expected_transaction_count,
            "actual_transaction_count": actual_transaction_count,
            "error": None,
        }

    async def execute_with_rollback_validation(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        operation: Callable[[AsyncSession], Awaitable[PointTransaction]],
        db: AsyncSession,
        operation_name: str = "unknown_operation",
    ) -> dict:
        """
        Execute a points operation with comprehensive rollback validation.
        """
        if account_type == "user":
            account_before = await self.get_user_account(account_id, db)
        else:
            account_before = await self.get_lawyer_account(account_id, db)

        if not account_before:
            return {"success": False, "error": "Account not found", "rollback_validated": False}

        balance_before = account_before.balance

        result_before = await db.execute(
            select(PointTransaction).where(
                PointTransaction.account_type == account_type, PointTransaction.account_id == account_id
            )
        )
        transactions_before = list(result_before.scalars().all())
        transaction_count_before = len(transactions_before)

        try:
            transaction = await operation(db)
            await db.commit()

            return {"success": True, "transaction": transaction, "rollback_validated": True, "error": None}

        except Exception as e:
            await db.rollback()

            rollback_validation = await self.validate_operation_rollback(
                account_type=account_type,
                account_id=account_id,
                db=db,
                expected_balance=balance_before,
                expected_transaction_count=transaction_count_before,
            )

            return {
                "success": False,
                "error": str(e),
                "rollback_validated": rollback_validation["consistent"],
                "rollback_details": rollback_validation,
                "operation_name": operation_name,
            }

    async def add_points_with_rollback_validation(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: str | None,
        description: str,
        db: AsyncSession,
        operation_id: str | None = None,
    ) -> dict:
        """Add points with comprehensive rollback validation on failure."""

        async def add_operation(session: AsyncSession) -> PointTransaction:
            return await self.add_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=session,
                operation_id=operation_id,
            )

        return await self.execute_with_rollback_validation(
            account_type=account_type,
            account_id=account_id,
            operation=add_operation,
            db=db,
            operation_name=f"add_points_{amount}",
        )

    async def consume_points_with_rollback_validation(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: str | None,
        description: str,
        db: AsyncSession,
        operation_id: str | None = None,
    ) -> dict:
        """Consume points with comprehensive rollback validation on failure."""

        async def consume_operation(session: AsyncSession) -> PointTransaction:
            return await self.consume_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=session,
                operation_id=operation_id,
            )

        return await self.execute_with_rollback_validation(
            account_type=account_type,
            account_id=account_id,
            operation=consume_operation,
            db=db,
            operation_name=f"consume_points_{amount}",
        )

    async def validate_system_error_state(self, db: AsyncSession) -> dict:
        """
        Validate that the entire system is in a consistent state after errors.
        """
        system_validation = await self.validate_all_accounts_consistency(db)

        error_indicators = []

        result = await db.execute(select(PointTransaction).order_by(PointTransaction.created_at))
        all_transactions = list(result.scalars().all())

        account_transactions = {}
        for transaction in all_transactions:
            key = (transaction.account_type, transaction.account_id)
            if key not in account_transactions:
                account_transactions[key] = []
            account_transactions[key].append(transaction)

        for (account_type, account_id), transactions in account_transactions.items():
            transactions.sort(key=lambda t: t.created_at)

            for i, transaction in enumerate(transactions):
                if transaction.balance_before is None or transaction.balance_after is None:
                    error_indicators.append(
                        {
                            "type": "missing_balance_snapshot",
                            "account_type": account_type,
                            "account_id": account_id,
                            "transaction_id": transaction.id,
                            "description": "Transaction missing balance_before or balance_after",
                        }
                    )
                    continue

                expected_balance_change = transaction.amount
                actual_balance_change = transaction.balance_after - transaction.balance_before

                if expected_balance_change != actual_balance_change:
                    error_indicators.append(
                        {
                            "type": "balance_change_mismatch",
                            "account_type": account_type,
                            "account_id": account_id,
                            "transaction_id": transaction.id,
                            "expected_change": expected_balance_change,
                            "actual_change": actual_balance_change,
                            "description": "Transaction amount doesn't match balance change",
                        }
                    )

                if i > 0:
                    previous_transaction = transactions[i - 1]
                    if previous_transaction.balance_after != transaction.balance_before:
                        error_indicators.append(
                            {
                                "type": "sequence_inconsistency",
                                "account_type": account_type,
                                "account_id": account_id,
                                "transaction_id": transaction.id,
                                "previous_transaction_id": previous_transaction.id,
                                "expected_balance_before": previous_transaction.balance_after,
                                "actual_balance_before": transaction.balance_before,
                                "description": "Transaction sequence has balance gap",
                            }
                        )

        return {
            "system_consistent": system_validation["system_consistent"] and len(error_indicators) == 0,
            "accounts_consistent": system_validation["system_consistent"],
            "error_indicators": error_indicators,
            "error_count": len(error_indicators),
            "system_validation": system_validation,
        }

    # ==================== Enhanced Atomic Operations ====================

    async def add_points_atomic(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: str | None,
        description: str,
        db: AsyncSession,
        operation_id: str | None = None,
        retry_config: RetryConfig | None = None,
    ) -> PointTransaction:
        """Add points with enhanced atomic transaction handling and retry logic."""

        async def atomic_operation() -> PointTransaction:
            return await self.add_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=db,
                operation_id=operation_id,
            )

        result = await transaction_manager.execute_with_retry(
            atomic_operation, operation_name=f"add_points_{account_type}_{account_id}_{amount}", config=retry_config
        )

        if not result.success:
            raise result.error

        return result.result

    async def consume_points_atomic(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: str | None,
        description: str,
        db: AsyncSession,
        operation_id: str | None = None,
        retry_config: RetryConfig | None = None,
    ) -> PointTransaction:
        """Consume points with enhanced atomic transaction handling and retry logic."""

        async def atomic_operation() -> PointTransaction:
            return await self.consume_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=db,
                operation_id=operation_id,
            )

        result = await transaction_manager.execute_with_retry(
            atomic_operation, operation_name=f"consume_points_{account_type}_{account_id}_{amount}", config=retry_config
        )

        if not result.success:
            raise result.error

        return result.result

    async def execute_points_operation_atomic(
        self,
        db: AsyncSession,
        operation: Callable[[AsyncSession], Awaitable[PointTransaction]],
        operation_name: str,
        retry_config: RetryConfig | None = None,
    ) -> PointTransaction:
        """Execute any points operation with atomic transaction handling."""
        result = await transaction_manager.execute_in_transaction(
            session=db, operation=operation, operation_name=operation_name, config=retry_config
        )

        if not result.success:
            raise result.error

        return result.result

    # ==================== Enhanced Integrated Operations ====================

    async def add_points_enhanced(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: str | None,
        description: str,
        db: AsyncSession,
        operation_id: str | None = None,
        retry_config: RetryConfig | None = None,
    ) -> dict:
        """Enhanced add points operation with full integration of all components."""
        try:
            transaction = await self.add_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=db,
                operation_id=operation_id,
            )

            if account_type == "user":
                account = await self.get_user_account(account_id, db)
            else:
                account = await self.get_lawyer_account(account_id, db)

            return {
                "success": True,
                "transaction": {
                    "id": transaction.id,
                    "operation_id": transaction.operation_id,
                    "amount": transaction.amount,
                    "balance_before": transaction.balance_before,
                    "balance_after": transaction.balance_after,
                    "transaction_type": transaction.transaction_type,
                    "reference_id": transaction.reference_id,
                    "description": transaction.description,
                    "created_at": transaction.created_at,
                },
                "account": {
                    "balance": account.balance,
                    "total_earned": account.total_earned,
                    "version": account.version,
                },
                "error": None,
            }

        except Exception as e:
            return {
                "success": False,
                "transaction": None,
                "account": None,
                "error": {"type": type(e).__name__, "message": str(e)},
            }

    async def consume_points_enhanced(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: str | None,
        description: str,
        db: AsyncSession,
        operation_id: str | None = None,
        retry_config: RetryConfig | None = None,
    ) -> dict:
        """Enhanced consume points operation with full integration of all components."""
        try:
            transaction = await self.consume_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=db,
                operation_id=operation_id,
            )

            if account_type == "user":
                account = await self.get_user_account(account_id, db)
            else:
                account = await self.get_lawyer_account(account_id, db)

            return {
                "success": True,
                "transaction": {
                    "id": transaction.id,
                    "operation_id": transaction.operation_id,
                    "amount": transaction.amount,
                    "balance_before": transaction.balance_before,
                    "balance_after": transaction.balance_after,
                    "transaction_type": transaction.transaction_type,
                    "reference_id": transaction.reference_id,
                    "description": transaction.description,
                    "created_at": transaction.created_at,
                },
                "account": {"balance": account.balance, "total_spent": account.total_spent, "version": account.version},
                "error": None,
            }

        except Exception as e:
            return {
                "success": False,
                "transaction": None,
                "account": None,
                "error": {"type": type(e).__name__, "message": str(e)},
            }

    # ==================== System Health ====================

    async def get_system_health_status(self, db: AsyncSession) -> dict:
        """Get comprehensive system health status including metrics and integrity checks."""
        metrics_summary = points_metrics_collector.get_system_health_summary()

        integrity_check = await self.verify_system_integrity(db, fix_inconsistencies=False)

        recent_discrepancies = points_metrics_collector.get_balance_discrepancies(hours_back=1)

        return {
            "timestamp": datetime.now(UTC).isoformat(),
            "system_healthy": integrity_check["system_healthy"]
            and (metrics_summary["total_operations"] == 0 or metrics_summary["overall_success_rate"] > 95.0),
            "metrics": metrics_summary,
            "integrity": {
                "system_healthy": integrity_check["system_healthy"],
                "issues_found": len(integrity_check["issues_found"]),
                "checks_performed": integrity_check["checks_performed"],
            },
            "recent_discrepancies": len(recent_discrepancies),
            "alerts": {
                "active_count": len(points_metrics_collector.system_alerts),
                "recent_critical": len(
                    [
                        a
                        for a in points_metrics_collector.system_alerts
                        if a.get("severity") == "critical"
                        and datetime.fromisoformat(a["timestamp"])
                        > datetime.now(UTC).replace(hour=datetime.now(UTC).hour - 1)
                    ]
                ),
            },
        }

    async def validate_and_repair_system(self, db: AsyncSession, auto_repair: bool = False) -> dict:
        """Comprehensive system validation and optional repair."""
        integrity_results = await self.verify_system_integrity(db, fix_inconsistencies=auto_repair)

        for issue in integrity_results["issues_found"]:
            if issue["type"] == "balance_inconsistency":
                points_metrics_collector.record_balance_discrepancy(
                    user_id=issue["account_id"],
                    account_type=issue["account_type"],
                    expected_balance=issue["calculated_balance"],
                    actual_balance=issue["current_balance"],
                    transaction_sum=0,
                    context={"detected_by": "system_validation", "auto_repair": auto_repair},
                )

        points_metrics_collector.cleanup_old_data(hours_to_keep=168)

        return {
            "validation_timestamp": datetime.now(UTC).isoformat(),
            "auto_repair_enabled": auto_repair,
            "integrity_results": integrity_results,
            "metrics_cleaned": True,
            "recommendations": self._generate_system_recommendations(integrity_results),
        }

    def _generate_system_recommendations(self, integrity_results: dict) -> list:
        """Generate recommendations based on system integrity results."""
        recommendations = []

        if not integrity_results["system_healthy"]:
            issue_counts = {}
            for issue in integrity_results["issues_found"]:
                issue_type = issue["type"]
                issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1

            if issue_counts.get("balance_inconsistency", 0) > 0:
                recommendations.append(
                    {
                        "priority": "high",
                        "category": "data_integrity",
                        "message": f"Found {issue_counts['balance_inconsistency']} balance inconsistencies. Consider running repair operation.",
                        "action": "Run validate_and_repair_system with auto_repair=True",
                    }
                )

            if issue_counts.get("transaction_sequence_error", 0) > 0:
                recommendations.append(
                    {
                        "priority": "medium",
                        "category": "data_integrity",
                        "message": f"Found {issue_counts['transaction_sequence_error']} transaction sequence errors. Review transaction history.",
                        "action": "Investigate transaction sequence integrity",
                    }
                )

            if issue_counts.get("duplicate_operation_id", 0) > 0:
                recommendations.append(
                    {
                        "priority": "medium",
                        "category": "data_integrity",
                        "message": f"Found {issue_counts['duplicate_operation_id']} duplicate operation IDs. Review idempotency implementation.",
                        "action": "Investigate duplicate operation handling",
                    }
                )

        metrics = points_metrics_collector.get_operation_metrics()
        for operation, op_metrics in metrics.items():
            if op_metrics["failure_rate"] > 5.0:
                recommendations.append(
                    {
                        "priority": "medium",
                        "category": "performance",
                        "message": f"High failure rate for {operation}: {op_metrics['failure_rate']:.2f}%",
                        "action": "Investigate error patterns and system load",
                    }
                )

            if op_metrics["retry_rate"] > 15.0:
                recommendations.append(
                    {
                        "priority": "low",
                        "category": "performance",
                        "message": f"High retry rate for {operation}: {op_metrics['retry_rate']:.2f}%",
                        "action": "Consider optimizing database connection pool or reducing contention",
                    }
                )

        if not recommendations:
            recommendations.append(
                {
                    "priority": "info",
                    "category": "system_health",
                    "message": "System is operating normally with no issues detected.",
                    "action": "Continue regular monitoring",
                }
            )

        return recommendations
