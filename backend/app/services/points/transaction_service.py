"""
Core points transaction operations: add_points and consume_points.

Contains the main add/consume logic with full integration of
transaction management, audit logging, and metrics collection.
"""

# mypy: disable-error-code="assignment,arg-type,misc"
import time
import uuid
from typing import Literal

from sqlalchemy import func as sql_func
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import PointTransaction
from app.services.points.validation_service import ValidationMixin
from app.services.points_audit_logger import points_audit_logger
from app.services.points_metrics_collector import points_metrics_collector
from app.services.transaction_manager import RetryConfig, transaction_manager


class TransactionService(ValidationMixin):
    """Core points transaction operations with audit logging and metrics."""

    async def add_points(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: str | None,
        description: str,
        db: AsyncSession,
        operation_id: str | None = None,
    ) -> PointTransaction:
        """增加积分（使用完整的增强流程：事务管理、审计日志、指标收集）"""
        if amount <= 0:
            raise ValueError("积分增加数量必须大于0")

        if operation_id is None:
            operation_id = str(uuid.uuid4())

        start_time = points_metrics_collector.record_operation_start(
            operation_id=operation_id,
            user_id=account_id,
            operation="add_points",
            amount=amount,
            transaction_type=transaction_type,
        )

        await points_audit_logger.log_operation_start(
            user_id=account_id,
            operation="add_points",
            amount=amount,
            transaction_type=transaction_type,
            reference_id=reference_id,
            description=description,
            context={"operation_id": operation_id, "account_type": account_type},
        )

        try:
            validation_result = await self.validate_operation_constraints(
                account_type=account_type, account_id=account_id, amount=amount, operation_type="add", db=db
            )

            if not validation_result["valid"]:
                error_msg = validation_result["error"]
                await points_audit_logger.log_operation_failure(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="add_points",
                    amount=amount,
                    error=ValueError(error_msg),
                    error_type="validation_error",
                    transaction_type=transaction_type,
                    reference_id=reference_id,
                    description=description,
                    retry_count=0,
                    will_retry=False,
                    execution_time_ms=(time.time() - start_time) * 1000,
                )

                points_metrics_collector.record_operation_failure(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="add_points",
                    amount=amount,
                    transaction_type=transaction_type,
                    error_type="validation_error",
                    error_message=error_msg,
                    start_time=start_time,
                    retry_count=0,
                )

                raise ValueError(error_msg)

            async def atomic_add_operation() -> PointTransaction:
                async with self._operation_semaphore:
                    # Check for duplicate outside the SAVEPOINT to ensure we see committed data
                    existing_transaction = await self._check_duplicate_operation(operation_id, db)
                    if existing_transaction:
                        # Safety check: ensure it belongs to the same account
                        if (
                            existing_transaction.account_id != account_id
                            or existing_transaction.account_type != account_type
                        ):
                            raise ValueError(f"Operation ID collision: {operation_id} already used by another account")
                        return existing_transaction

                    async with db.begin_nested():
                        if account_type == "user":
                            account = await self.get_user_account(account_id, db, for_update=True)
                            if not account:
                                raise ValueError("用户积分账户不存在")
                        else:
                            account = await self.get_lawyer_account(account_id, db, for_update=True)
                            if not account:
                                raise ValueError("律师积分账户不存在")

                        balance_before = account.balance
                        new_balance = account.balance + amount

                        final_validation = await self.validate_balance_non_negative(
                            account_type=account_type,
                            account_id=account_id,
                            proposed_balance=new_balance,
                            db=db,
                            allow_overdraft=False,
                            overdraft_limit=0,
                        )

                        if not final_validation["valid"]:
                            raise ValueError(f"Balance constraint violation: {final_validation['message']}")

                        account.balance = new_balance
                        account.total_earned += amount
                        account.version += 1

                        transaction = PointTransaction(
                            account_type=account_type,
                            account_id=account_id,
                            amount=amount,
                            balance_before=balance_before,
                            balance_after=new_balance,
                            transaction_type=transaction_type,
                            reference_id=reference_id,
                            description=description,
                            operation_id=operation_id,
                        )
                        db.add(transaction)
                        await db.flush()
                        return transaction

            result = await transaction_manager.execute_with_retry(
                atomic_add_operation,
                operation_name=f"add_points_{account_type}_{account_id}_{amount}",
                config=RetryConfig(max_retries=3, retry_on_integrity_error=True),
            )

            if not result.success:
                await points_audit_logger.log_operation_failure(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="add_points",
                    amount=amount,
                    error=result.error,
                    error_type="transaction_error",
                    transaction_type=transaction_type,
                    reference_id=reference_id,
                    description=description,
                    retry_count=result.retry_count,
                    will_retry=False,
                    execution_time_ms=(time.time() - start_time) * 1000,
                )

                points_metrics_collector.record_operation_failure(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="add_points",
                    amount=amount,
                    transaction_type=transaction_type,
                    error_type="transaction_error",
                    error_message=str(result.error),
                    start_time=start_time,
                    retry_count=result.retry_count,
                )

                raise result.error

            transaction = result.result

            await points_audit_logger.log_operation_success(
                operation_id=operation_id,
                user_id=account_id,
                operation="add_points",
                amount=amount,
                balance_before=transaction.balance_before,
                balance_after=transaction.balance_after,
                transaction_id=str(transaction.id),
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                retry_count=result.retry_count,
                execution_time_ms=(time.time() - start_time) * 1000,
            )

            points_metrics_collector.record_operation_success(
                operation_id=operation_id,
                user_id=account_id,
                operation="add_points",
                amount=amount,
                transaction_type=transaction_type,
                start_time=start_time,
                retry_count=result.retry_count,
            )

            return transaction

        except Exception as e:
            await points_audit_logger.log_operation_failure(
                operation_id=operation_id,
                user_id=account_id,
                operation="add_points",
                amount=amount,
                error=e,
                error_type="unexpected_error",
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                retry_count=0,
                will_retry=False,
                execution_time_ms=(time.time() - start_time) * 1000,
            )

            points_metrics_collector.record_operation_failure(
                operation_id=operation_id,
                user_id=account_id,
                operation="add_points",
                amount=amount,
                transaction_type=transaction_type,
                error_type="unexpected_error",
                error_message=str(e),
                start_time=start_time,
                retry_count=0,
            )

            raise

    async def consume_points(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: str | None,
        description: str,
        db: AsyncSession,
        operation_id: str | None = None,
    ) -> PointTransaction:
        """消耗积分（使用完整的增强流程：事务管理、审计日志、指标收集）"""
        if amount < 0:
            raise ValueError("积分消耗数量不能小于0")

        if operation_id is None:
            operation_id = str(uuid.uuid4())

        start_time = points_metrics_collector.record_operation_start(
            operation_id=operation_id,
            user_id=account_id,
            operation="consume_points",
            amount=amount,
            transaction_type=transaction_type,
        )

        await points_audit_logger.log_operation_start(
            user_id=account_id,
            operation="consume_points",
            amount=amount,
            transaction_type=transaction_type,
            reference_id=reference_id,
            description=description,
            context={"operation_id": operation_id, "account_type": account_type},
        )

        try:
            validation_result = await self.validate_operation_constraints(
                account_type=account_type, account_id=account_id, amount=amount, operation_type="consume", db=db
            )

            if not validation_result["valid"]:
                error_msg = validation_result["error"]
                await points_audit_logger.log_operation_failure(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="consume_points",
                    amount=amount,
                    error=ValueError(error_msg),
                    error_type="validation_error",
                    transaction_type=transaction_type,
                    reference_id=reference_id,
                    description=description,
                    retry_count=0,
                    will_retry=False,
                    execution_time_ms=(time.time() - start_time) * 1000,
                )

                points_metrics_collector.record_operation_failure(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="consume_points",
                    amount=amount,
                    transaction_type=transaction_type,
                    error_type="validation_error",
                    error_message=error_msg,
                    start_time=start_time,
                    retry_count=0,
                )

                raise ValueError(error_msg)

            async def atomic_consume_operation() -> PointTransaction:
                async with self._operation_semaphore:
                    async with db.begin_nested():
                        existing_transaction = await self._check_duplicate_operation(operation_id, db)
                        if existing_transaction:
                            # Safety check: ensure it belongs to the same account
                            if (
                                existing_transaction.account_id != account_id
                                or existing_transaction.account_type != account_type
                            ):
                                raise ValueError(
                                    f"Operation ID collision: {operation_id} already used by another account"
                                )
                            return existing_transaction

                        if account_type == "user":
                            account = await self.get_user_account(account_id, db, for_update=True)
                            if not account:
                                raise ValueError("用户积分账户不存在")
                        else:
                            account = await self.get_lawyer_account(account_id, db, for_update=True)
                            if not account:
                                raise ValueError("律师积分账户不存在")

                        overdraft_settings = await self.get_overdraft_settings(account_type, db)
                        balance_before = account.balance
                        new_balance = account.balance - amount

                        balance_validation = await self.validate_balance_non_negative(
                            account_type=account_type,
                            account_id=account_id,
                            proposed_balance=new_balance,
                            db=db,
                            allow_overdraft=overdraft_settings["allow_overdraft"],
                            overdraft_limit=overdraft_settings["overdraft_limit"],
                        )

                        if not balance_validation["valid"]:
                            raise ValueError("积分余额不足")

                        account.balance = new_balance
                        account.total_spent += amount
                        account.version += 1

                        transaction = PointTransaction(
                            account_type=account_type,
                            account_id=account_id,
                            amount=-amount,
                            balance_before=balance_before,
                            balance_after=new_balance,
                            transaction_type=transaction_type,
                            reference_id=reference_id,
                            description=description,
                            operation_id=operation_id,
                        )
                        db.add(transaction)
                        await db.flush()
                        return transaction

            result = await transaction_manager.execute_with_retry(
                atomic_consume_operation,
                operation_name=f"consume_points_{account_type}_{account_id}_{amount}",
                config=RetryConfig(max_retries=3, retry_on_integrity_error=True),
            )

            if not result.success:
                await points_audit_logger.log_operation_failure(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="consume_points",
                    amount=amount,
                    error=result.error,
                    error_type="transaction_error",
                    transaction_type=transaction_type,
                    reference_id=reference_id,
                    description=description,
                    retry_count=result.retry_count,
                    will_retry=False,
                    execution_time_ms=(time.time() - start_time) * 1000,
                )

                points_metrics_collector.record_operation_failure(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="consume_points",
                    amount=amount,
                    transaction_type=transaction_type,
                    error_type="transaction_error",
                    error_message=str(result.error),
                    start_time=start_time,
                    retry_count=result.retry_count,
                )

                raise result.error

            transaction = result.result

            await points_audit_logger.log_operation_success(
                operation_id=operation_id,
                user_id=account_id,
                operation="consume_points",
                amount=amount,
                balance_before=transaction.balance_before,
                balance_after=transaction.balance_after,
                transaction_id=str(transaction.id),
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                retry_count=result.retry_count,
                execution_time_ms=(time.time() - start_time) * 1000,
            )

            points_metrics_collector.record_operation_success(
                operation_id=operation_id,
                user_id=account_id,
                operation="consume_points",
                amount=amount,
                transaction_type=transaction_type,
                start_time=start_time,
                retry_count=result.retry_count,
            )

            return transaction

        except Exception as e:
            await points_audit_logger.log_operation_failure(
                operation_id=operation_id,
                user_id=account_id,
                operation="consume_points",
                amount=amount,
                error=e,
                error_type="unexpected_error",
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                retry_count=0,
                will_retry=False,
                execution_time_ms=(time.time() - start_time) * 1000,
            )

            points_metrics_collector.record_operation_failure(
                operation_id=operation_id,
                user_id=account_id,
                operation="consume_points",
                amount=amount,
                transaction_type=transaction_type,
                error_type="unexpected_error",
                error_message=str(e),
                start_time=start_time,
                retry_count=0,
            )

            raise

    # ==================== 交易记录查询 ====================

    async def get_transactions(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[PointTransaction], int]:
        """获取交易记录"""

        count_result = await db.execute(
            select(sql_func.count(PointTransaction.id)).where(
                PointTransaction.account_type == account_type, PointTransaction.account_id == account_id
            )
        )
        total = count_result.scalar() or 0

        result = await db.execute(
            select(PointTransaction)
            .where(PointTransaction.account_type == account_type, PointTransaction.account_id == account_id)
            .order_by(PointTransaction.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        transactions = list(result.scalars().all())

        return transactions, total
