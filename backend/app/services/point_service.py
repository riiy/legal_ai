"""
积分服务类

处理所有积分相关的业务逻辑
Enhanced with proper integration of TransactionManager, AuditLogger, and validation components
"""

import asyncio
import logging
import time
from datetime import date, datetime
from typing import Optional, Literal, Any, Callable, Awaitable
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func as sql_func
from sqlalchemy.exc import IntegrityError
from app.point_models import (
    UserPointAccount, LawyerPointAccount, PointTransaction,
    InvitationCode, InvitationUsage, DailyCheckin, CasePointUsage, LawyerCaseAccess
)
from app.models import Case, User
from app.services.settings_service import SettingsService
from app.services.transaction_manager import transaction_manager, RetryConfig
from app.services.points_audit_logger import points_audit_logger
from app.services.points_metrics_collector import points_metrics_collector
import uuid


class PointService:
    """积分服务"""
    
    def __init__(self):
        # 用于序列化关键操作的信号量
        self._operation_semaphore = asyncio.Semaphore(1)

    async def _retry_on_conflict(self, operation, max_retries: int = 3):
        """重试机制处理并发冲突"""
        for attempt in range(max_retries):
            try:
                return await operation()
            except (IntegrityError, Exception) as e:
                if attempt == max_retries - 1:
                    raise
                # 指数退避
                await asyncio.sleep(0.1 * (2 ** attempt))
        
    # Helper to get settings with fallback to legacy constants if needed
    async def _get_setting(self, key: str, db: AsyncSession) -> Any:
        return await SettingsService.get_setting(key, db=db)

    async def get_user_register_points(self, db: AsyncSession) -> int:
        return await self._get_setting("user_registration_points", db)

    async def get_lawyer_register_points(self, db: AsyncSession) -> int:
        return await self._get_setting("lawyer_registration_points", db)

    # ==================== 账户管理 ====================

    async def create_user_account(
        self,
        user_id: str,
        db: AsyncSession,
        initial_points: int = 0
    ) -> UserPointAccount:
        """创建用户积分账户"""
        account = UserPointAccount(
            user_id=user_id,
            balance=initial_points,
            total_earned=initial_points
        )
        db.add(account)
        await db.flush()
        return account

    async def create_lawyer_account(
        self,
        lawyer_id: str,
        db: AsyncSession,
        initial_points: int = 0
    ) -> LawyerPointAccount:
        """创建律师积分账户"""
        account = LawyerPointAccount(
            lawyer_id=lawyer_id,
            balance=initial_points,
            total_earned=initial_points
        )
        db.add(account)
        await db.flush()
        return account

    async def get_user_account(
        self,
        user_id: str,
        db: AsyncSession,
        for_update: bool = False
    ) -> Optional[UserPointAccount]:
        """获取用户积分账户"""
        query = select(UserPointAccount).where(UserPointAccount.user_id == user_id)
        if for_update:
            query = query.with_for_update()
        result = await db.execute(query)
        return result.scalars().first()

    async def get_lawyer_account(
        self,
        lawyer_id: str,
        db: AsyncSession,
        for_update: bool = False
    ) -> Optional[LawyerPointAccount]:
        """获取律师积分账户"""
        query = select(LawyerPointAccount).where(LawyerPointAccount.lawyer_id == lawyer_id)
        if for_update:
            query = query.with_for_update()
        result = await db.execute(query)
        return result.scalars().first()

    async def get_user_balance(self, user_id: str, db: AsyncSession) -> int:
        """获取用户积分余额"""
        account = await self.get_user_account(user_id, db)
        return account.balance if account else 0

    async def get_lawyer_balance(self, lawyer_id: str, db: AsyncSession) -> int:
        """获取律师积分余额"""
        account = await self.get_lawyer_account(lawyer_id, db)
        return account.balance if account else 0

    # ==================== Error Rollback and Consistency ====================

    async def validate_operation_rollback(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession,
        expected_balance: int,
        expected_transaction_count: int
    ) -> dict:
        """
        Validate that an operation rollback left the system in a consistent state.
        
        This method verifies that after a failed operation:
        1. Account balance matches expected value
        2. Transaction count matches expected value
        3. No partial state exists
        """
        # Get current account state
        if account_type == "user":
            account = await self.get_user_account(account_id, db)
        else:
            account = await self.get_lawyer_account(account_id, db)
        
        if not account:
            return {
                "consistent": False,
                "error": "Account not found",
                "balance_matches": False,
                "transaction_count_matches": False
            }
        
        # Check balance consistency
        balance_matches = account.balance == expected_balance
        
        # Check transaction count
        result = await db.execute(
            select(PointTransaction).where(
                PointTransaction.account_type == account_type,
                PointTransaction.account_id == account_id
            )
        )
        transactions = list(result.scalars().all())
        actual_transaction_count = len(transactions)
        transaction_count_matches = actual_transaction_count == expected_transaction_count
        
        # Overall consistency check
        is_consistent = balance_matches and transaction_count_matches
        
        return {
            "consistent": is_consistent,
            "balance_matches": balance_matches,
            "transaction_count_matches": transaction_count_matches,
            "expected_balance": expected_balance,
            "actual_balance": account.balance,
            "expected_transaction_count": expected_transaction_count,
            "actual_transaction_count": actual_transaction_count,
            "error": None
        }

    async def execute_with_rollback_validation(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        operation: Callable[[AsyncSession], Awaitable[PointTransaction]],
        db: AsyncSession,
        operation_name: str = "unknown_operation"
    ) -> dict:
        """
        Execute a points operation with comprehensive rollback validation.
        
        This method captures the state before operation, executes the operation,
        and validates rollback consistency if the operation fails.
        """
        # Capture state before operation
        if account_type == "user":
            account_before = await self.get_user_account(account_id, db)
        else:
            account_before = await self.get_lawyer_account(account_id, db)
        
        if not account_before:
            return {
                "success": False,
                "error": "Account not found",
                "rollback_validated": False
            }
        
        balance_before = account_before.balance
        
        # Count transactions before
        result_before = await db.execute(
            select(PointTransaction).where(
                PointTransaction.account_type == account_type,
                PointTransaction.account_id == account_id
            )
        )
        transactions_before = list(result_before.scalars().all())
        transaction_count_before = len(transactions_before)
        
        try:
            # Execute the operation
            transaction = await operation(db)
            await db.commit()
            
            return {
                "success": True,
                "transaction": transaction,
                "rollback_validated": True,  # No rollback needed
                "error": None
            }
            
        except Exception as e:
            # Ensure rollback occurs
            await db.rollback()
            
            # Validate rollback consistency
            rollback_validation = await self.validate_operation_rollback(
                account_type=account_type,
                account_id=account_id,
                db=db,
                expected_balance=balance_before,
                expected_transaction_count=transaction_count_before
            )
            
            return {
                "success": False,
                "error": str(e),
                "rollback_validated": rollback_validation["consistent"],
                "rollback_details": rollback_validation,
                "operation_name": operation_name
            }

    async def add_points_with_rollback_validation(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: Optional[str],
        description: str,
        db: AsyncSession,
        operation_id: Optional[str] = None
    ) -> dict:
        """
        Add points with comprehensive rollback validation on failure.
        """
        async def add_operation(session: AsyncSession) -> PointTransaction:
            return await self.add_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=session,
                operation_id=operation_id
            )
        
        return await self.execute_with_rollback_validation(
            account_type=account_type,
            account_id=account_id,
            operation=add_operation,
            db=db,
            operation_name=f"add_points_{amount}"
        )

    async def consume_points_with_rollback_validation(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: Optional[str],
        description: str,
        db: AsyncSession,
        operation_id: Optional[str] = None
    ) -> dict:
        """
        Consume points with comprehensive rollback validation on failure.
        """
        async def consume_operation(session: AsyncSession) -> PointTransaction:
            return await self.consume_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=session,
                operation_id=operation_id
            )
        
        return await self.execute_with_rollback_validation(
            account_type=account_type,
            account_id=account_id,
            operation=consume_operation,
            db=db,
            operation_name=f"consume_points_{amount}"
        )

    async def validate_system_error_state(self, db: AsyncSession) -> dict:
        """
        Validate that the entire system is in a consistent state after errors.
        
        This method performs a comprehensive check to ensure no partial
        operations or inconsistent states exist in the system.
        """
        # Get all accounts and validate consistency
        system_validation = await self.validate_all_accounts_consistency(db)
        
        # Additional error state checks
        error_indicators = []
        
        # Check for orphaned transactions (transactions without corresponding balance changes)
        # This would indicate a partial rollback failure
        result = await db.execute(
            select(PointTransaction).order_by(PointTransaction.created_at)
        )
        all_transactions = list(result.scalars().all())
        
        # Group transactions by account
        account_transactions = {}
        for transaction in all_transactions:
            key = (transaction.account_type, transaction.account_id)
            if key not in account_transactions:
                account_transactions[key] = []
            account_transactions[key].append(transaction)
        
        # Validate each account's transaction sequence
        for (account_type, account_id), transactions in account_transactions.items():
            # Sort by creation time
            transactions.sort(key=lambda t: t.created_at)
            
            # Check for balance progression consistency
            for i, transaction in enumerate(transactions):
                if transaction.balance_before is None or transaction.balance_after is None:
                    error_indicators.append({
                        "type": "missing_balance_snapshot",
                        "account_type": account_type,
                        "account_id": account_id,
                        "transaction_id": transaction.id,
                        "description": "Transaction missing balance_before or balance_after"
                    })
                    continue
                
                # Check balance change matches transaction amount
                expected_balance_change = transaction.amount
                actual_balance_change = transaction.balance_after - transaction.balance_before
                
                if expected_balance_change != actual_balance_change:
                    error_indicators.append({
                        "type": "balance_change_mismatch",
                        "account_type": account_type,
                        "account_id": account_id,
                        "transaction_id": transaction.id,
                        "expected_change": expected_balance_change,
                        "actual_change": actual_balance_change,
                        "description": "Transaction amount doesn't match balance change"
                    })
                
                # Check sequence consistency (balance_after of previous should equal balance_before of current)
                if i > 0:
                    previous_transaction = transactions[i-1]
                    if previous_transaction.balance_after != transaction.balance_before:
                        error_indicators.append({
                            "type": "sequence_inconsistency",
                            "account_type": account_type,
                            "account_id": account_id,
                            "transaction_id": transaction.id,
                            "previous_transaction_id": previous_transaction.id,
                            "expected_balance_before": previous_transaction.balance_after,
                            "actual_balance_before": transaction.balance_before,
                            "description": "Transaction sequence has balance gap"
                        })
        
        return {
            "system_consistent": system_validation["system_consistent"] and len(error_indicators) == 0,
            "accounts_consistent": system_validation["system_consistent"],
            "error_indicators": error_indicators,
            "error_count": len(error_indicators),
            "system_validation": system_validation
        }

    # ==================== Enhanced Atomic Operations ====================

    async def add_points_atomic(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: Optional[str],
        description: str,
        db: AsyncSession,
        operation_id: Optional[str] = None,
        retry_config: Optional[RetryConfig] = None
    ) -> PointTransaction:
        """
        Add points with enhanced atomic transaction handling and retry logic.
        
        This method ensures that balance updates and transaction records are
        created atomically with proper rollback on any failure.
        """
        async def atomic_operation() -> PointTransaction:
            return await self.add_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=db,
                operation_id=operation_id
            )
        
        result = await transaction_manager.execute_with_retry(
            atomic_operation,
            operation_name=f"add_points_{account_type}_{account_id}_{amount}",
            config=retry_config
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
        reference_id: Optional[str],
        description: str,
        db: AsyncSession,
        operation_id: Optional[str] = None,
        retry_config: Optional[RetryConfig] = None
    ) -> PointTransaction:
        """
        Consume points with enhanced atomic transaction handling and retry logic.
        
        This method ensures that balance updates and transaction records are
        created atomically with proper rollback on any failure.
        """
        async def atomic_operation() -> PointTransaction:
            return await self.consume_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=db,
                operation_id=operation_id
            )
        
        result = await transaction_manager.execute_with_retry(
            atomic_operation,
            operation_name=f"consume_points_{account_type}_{account_id}_{amount}",
            config=retry_config
        )
        
        if not result.success:
            raise result.error
        
        return result.result

    async def execute_points_operation_atomic(
        self,
        db: AsyncSession,
        operation: Callable[[AsyncSession], Awaitable[PointTransaction]],
        operation_name: str,
        retry_config: Optional[RetryConfig] = None
    ) -> PointTransaction:
        """
        Execute any points operation with atomic transaction handling.
        
        This is a generic method that can wrap any points operation to ensure
        proper transaction handling and rollback on failure.
        """
        result = await transaction_manager.execute_in_transaction(
            session=db,
            operation=operation,
            operation_name=operation_name,
            config=retry_config
        )
        
        if not result.success:
            raise result.error
        
        return result.result

    # ==================== 积分操作 ====================

    async def add_points(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: Optional[str],
        description: str,
        db: AsyncSession,
        operation_id: Optional[str] = None
    ) -> PointTransaction:
        """增加积分（使用完整的增强流程：事务管理、审计日志、指标收集）"""
        if amount <= 0:
            raise ValueError("积分增加数量必须大于0")

        # Generate operation_id if not provided for idempotency
        if operation_id is None:
            operation_id = str(uuid.uuid4())

        # Start audit logging and metrics collection
        start_time = points_metrics_collector.record_operation_start(
            operation_id=operation_id,
            user_id=account_id,
            operation="add_points",
            amount=amount,
            transaction_type=transaction_type
        )

        await points_audit_logger.log_operation_start(
            user_id=account_id,
            operation="add_points",
            amount=amount,
            transaction_type=transaction_type,
            reference_id=reference_id,
            description=description,
            context={
                "operation_id": operation_id,
                "account_type": account_type
            }
        )

        try:
            # Check for duplicate operation_id to prevent duplicate transactions
            existing_transaction = await self._check_duplicate_operation(operation_id, db)
            if existing_transaction:
                # Log successful completion of duplicate operation
                await points_audit_logger.log_operation_success(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="add_points",
                    amount=amount,
                    balance_before=existing_transaction.balance_before,
                    balance_after=existing_transaction.balance_after,
                    transaction_id=str(existing_transaction.id),
                    transaction_type=transaction_type,
                    reference_id=reference_id,
                    description=description,
                    retry_count=0,
                    execution_time_ms=(time.time() - start_time) * 1000
                )
                
                points_metrics_collector.record_operation_success(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="add_points",
                    amount=amount,
                    transaction_type=transaction_type,
                    start_time=start_time,
                    retry_count=0
                )
                
                return existing_transaction

            # Validate operation constraints before proceeding
            validation_result = await self.validate_operation_constraints(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                operation_type="add",
                db=db
            )
            
            if not validation_result["valid"]:
                error_msg = f"Operation validation failed: {validation_result['error']}"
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
                    execution_time_ms=(time.time() - start_time) * 1000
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
                    retry_count=0
                )
                
                raise ValueError(error_msg)

            # Execute the operation with transaction manager and retry logic
            async def atomic_add_operation() -> PointTransaction:
                # 使用信号量确保同一时间只有一个操作在执行
                async with self._operation_semaphore:
                    # 使用 SELECT FOR UPDATE 获取账户并加锁
                    if account_type == "user":
                        account = await self.get_user_account(account_id, db, for_update=True)
                        if not account:
                            raise ValueError("用户积分账户不存在")
                        balance_before = account.balance
                        new_balance = account.balance + amount
                        
                        # Validate final balance constraints
                        final_validation = await self.validate_balance_non_negative(
                            account_type=account_type,
                            account_id=account_id,
                            proposed_balance=new_balance,
                            db=db,
                            allow_overdraft=False,  # Add operations should never create negative balances
                            overdraft_limit=0
                        )
                        
                        if not final_validation["valid"]:
                            raise ValueError(f"Balance constraint violation: {final_validation['message']}")
                        
                        # Update account atomically
                        account.balance = new_balance
                        account.total_earned += amount
                        account.version += 1
                    else:
                        account = await self.get_lawyer_account(account_id, db, for_update=True)
                        if not account:
                            raise ValueError("律师积分账户不存在")
                        balance_before = account.balance
                        new_balance = account.balance + amount
                        
                        # Validate final balance constraints
                        final_validation = await self.validate_balance_non_negative(
                            account_type=account_type,
                            account_id=account_id,
                            proposed_balance=new_balance,
                            db=db,
                            allow_overdraft=False,  # Add operations should never create negative balances
                            overdraft_limit=0
                        )
                        
                        if not final_validation["valid"]:
                            raise ValueError(f"Balance constraint violation: {final_validation['message']}")
                        
                        # Update account atomically
                        account.balance = new_balance
                        account.total_earned += amount
                        account.version += 1

                    # 创建交易记录 - must be created in same transaction as balance update
                    transaction = PointTransaction(
                        account_type=account_type,
                        account_id=account_id,
                        amount=amount,
                        balance_before=balance_before,
                        balance_after=new_balance,
                        transaction_type=transaction_type,
                        reference_id=reference_id,
                        description=description,
                        operation_id=operation_id
                    )
                    db.add(transaction)
                    
                    # Flush to ensure both operations are in same transaction
                    # If either fails, both will be rolled back
                    await db.flush()
                    return transaction

            # Execute with retry logic
            result = await transaction_manager.execute_with_retry(
                atomic_add_operation,
                operation_name=f"add_points_{account_type}_{account_id}_{amount}",
                config=RetryConfig(max_retries=3)
            )

            if not result.success:
                # Log failure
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
                    execution_time_ms=(time.time() - start_time) * 1000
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
                    retry_count=result.retry_count
                )
                
                raise result.error

            transaction = result.result

            # Log successful completion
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
                execution_time_ms=(time.time() - start_time) * 1000
            )
            
            points_metrics_collector.record_operation_success(
                operation_id=operation_id,
                user_id=account_id,
                operation="add_points",
                amount=amount,
                transaction_type=transaction_type,
                start_time=start_time,
                retry_count=result.retry_count
            )

            return transaction

        except Exception as e:
            # Log failure for any unhandled exceptions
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
                execution_time_ms=(time.time() - start_time) * 1000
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
                retry_count=0
            )
            
            raise

    async def consume_points(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: Optional[str],
        description: str,
        db: AsyncSession,
        operation_id: Optional[str] = None
    ) -> PointTransaction:
        """消耗积分（使用完整的增强流程：事务管理、审计日志、指标收集）"""
        if amount < 0:
            raise ValueError("积分消耗数量不能小于0")

        # Generate operation_id if not provided for idempotency
        if operation_id is None:
            operation_id = str(uuid.uuid4())

        # Start audit logging and metrics collection
        start_time = points_metrics_collector.record_operation_start(
            operation_id=operation_id,
            user_id=account_id,
            operation="consume_points",
            amount=amount,
            transaction_type=transaction_type
        )

        await points_audit_logger.log_operation_start(
            user_id=account_id,
            operation="consume_points",
            amount=amount,
            transaction_type=transaction_type,
            reference_id=reference_id,
            description=description,
            context={
                "operation_id": operation_id,
                "account_type": account_type
            }
        )

        try:
            # Check for duplicate operation_id to prevent duplicate transactions
            existing_transaction = await self._check_duplicate_operation(operation_id, db)
            if existing_transaction:
                # Log successful completion of duplicate operation
                await points_audit_logger.log_operation_success(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="consume_points",
                    amount=amount,
                    balance_before=existing_transaction.balance_before,
                    balance_after=existing_transaction.balance_after,
                    transaction_id=str(existing_transaction.id),
                    transaction_type=transaction_type,
                    reference_id=reference_id,
                    description=description,
                    retry_count=0,
                    execution_time_ms=(time.time() - start_time) * 1000
                )
                
                points_metrics_collector.record_operation_success(
                    operation_id=operation_id,
                    user_id=account_id,
                    operation="consume_points",
                    amount=amount,
                    transaction_type=transaction_type,
                    start_time=start_time,
                    retry_count=0
                )
                
                return existing_transaction

            # Validate operation constraints before proceeding
            validation_result = await self.validate_operation_constraints(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                operation_type="consume",
                db=db
            )
            
            if not validation_result["valid"]:
                error_msg = f"Operation validation failed: {validation_result['error']}"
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
                    execution_time_ms=(time.time() - start_time) * 1000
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
                    retry_count=0
                )
                
                raise ValueError(error_msg)

            # Execute the operation with transaction manager and retry logic
            async def atomic_consume_operation() -> PointTransaction:
                # 使用信号量确保同一时间只有一个操作在执行
                async with self._operation_semaphore:
                    # 使用 SELECT FOR UPDATE 获取账户并加锁
                    if account_type == "user":
                        account = await self.get_user_account(account_id, db, for_update=True)
                        if not account:
                            raise ValueError("用户积分账户不存在")
                        
                        # Get overdraft settings and validate balance constraints
                        overdraft_settings = await self.get_overdraft_settings(account_type, db)
                        balance_before = account.balance
                        new_balance = account.balance - amount
                        
                        # Validate balance constraints with overdraft settings
                        balance_validation = await self.validate_balance_non_negative(
                            account_type=account_type,
                            account_id=account_id,
                            proposed_balance=new_balance,
                            db=db,
                            allow_overdraft=overdraft_settings["allow_overdraft"],
                            overdraft_limit=overdraft_settings["overdraft_limit"]
                        )
                        
                        if not balance_validation["valid"]:
                            raise ValueError(f"Insufficient points: {balance_validation['message']}")
                        
                        # Update account atomically
                        account.balance = new_balance
                        account.total_spent += amount
                        account.version += 1
                    else:
                        account = await self.get_lawyer_account(account_id, db, for_update=True)
                        if not account:
                            raise ValueError("律师积分账户不存在")
                        
                        # Get overdraft settings and validate balance constraints
                        overdraft_settings = await self.get_overdraft_settings(account_type, db)
                        balance_before = account.balance
                        new_balance = account.balance - amount
                        
                        # Validate balance constraints with overdraft settings
                        balance_validation = await self.validate_balance_non_negative(
                            account_type=account_type,
                            account_id=account_id,
                            proposed_balance=new_balance,
                            db=db,
                            allow_overdraft=overdraft_settings["allow_overdraft"],
                            overdraft_limit=overdraft_settings["overdraft_limit"]
                        )
                        
                        if not balance_validation["valid"]:
                            raise ValueError(f"Insufficient points: {balance_validation['message']}")
                        
                        # Update account atomically
                        account.balance = new_balance
                        account.total_spent += amount
                        account.version += 1

                    # 创建交易记录（负数表示支出）- must be created in same transaction as balance update
                    transaction = PointTransaction(
                        account_type=account_type,
                        account_id=account_id,
                        amount=-amount,
                        balance_before=balance_before,
                        balance_after=new_balance,
                        transaction_type=transaction_type,
                        reference_id=reference_id,
                        description=description,
                        operation_id=operation_id
                    )
                    db.add(transaction)
                    
                    # Flush to ensure both operations are in same transaction
                    # If either fails, both will be rolled back
                    await db.flush()
                    return transaction

            # Execute with retry logic
            result = await transaction_manager.execute_with_retry(
                atomic_consume_operation,
                operation_name=f"consume_points_{account_type}_{account_id}_{amount}",
                config=RetryConfig(max_retries=3)
            )

            if not result.success:
                # Log failure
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
                    execution_time_ms=(time.time() - start_time) * 1000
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
                    retry_count=result.retry_count
                )
                
                raise result.error

            transaction = result.result

            # Log successful completion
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
                execution_time_ms=(time.time() - start_time) * 1000
            )
            
            points_metrics_collector.record_operation_success(
                operation_id=operation_id,
                user_id=account_id,
                operation="consume_points",
                amount=amount,
                transaction_type=transaction_type,
                start_time=start_time,
                retry_count=result.retry_count
            )

            return transaction

        except Exception as e:
            # Log failure for any unhandled exceptions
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
                execution_time_ms=(time.time() - start_time) * 1000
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
                retry_count=0
            )
            
            raise

    # ==================== Enhanced Integrated Operations ====================

    async def add_points_enhanced(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: Optional[str],
        description: str,
        db: AsyncSession,
        operation_id: Optional[str] = None,
        retry_config: Optional[RetryConfig] = None
    ) -> dict:
        """
        Enhanced add points operation with full integration of all components.
        
        Returns comprehensive result including transaction details, metrics, and validation results.
        """
        try:
            transaction = await self.add_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=db,
                operation_id=operation_id
            )
            
            # Get updated balance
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
                    "created_at": transaction.created_at
                },
                "account": {
                    "balance": account.balance,
                    "total_earned": account.total_earned,
                    "version": account.version
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "transaction": None,
                "account": None,
                "error": {
                    "type": type(e).__name__,
                    "message": str(e)
                }
            }

    async def consume_points_enhanced(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: Optional[str],
        description: str,
        db: AsyncSession,
        operation_id: Optional[str] = None,
        retry_config: Optional[RetryConfig] = None
    ) -> dict:
        """
        Enhanced consume points operation with full integration of all components.
        
        Returns comprehensive result including transaction details, metrics, and validation results.
        """
        try:
            transaction = await self.consume_points(
                account_type=account_type,
                account_id=account_id,
                amount=amount,
                transaction_type=transaction_type,
                reference_id=reference_id,
                description=description,
                db=db,
                operation_id=operation_id
            )
            
            # Get updated balance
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
                    "created_at": transaction.created_at
                },
                "account": {
                    "balance": account.balance,
                    "total_spent": account.total_spent,
                    "version": account.version
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "transaction": None,
                "account": None,
                "error": {
                    "type": type(e).__name__,
                    "message": str(e)
                }
            }

    async def get_system_health_status(self, db: AsyncSession) -> dict:
        """
        Get comprehensive system health status including metrics and integrity checks.
        """
        # Get metrics summary
        metrics_summary = points_metrics_collector.get_system_health_summary()
        
        # Run quick integrity check
        integrity_check = await self.verify_system_integrity(db, fix_inconsistencies=False)
        
        # Get recent balance discrepancies
        recent_discrepancies = points_metrics_collector.get_balance_discrepancies(hours_back=1)
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "system_healthy": integrity_check["system_healthy"] and (metrics_summary["total_operations"] == 0 or metrics_summary["overall_success_rate"] > 95.0),
            "metrics": metrics_summary,
            "integrity": {
                "system_healthy": integrity_check["system_healthy"],
                "issues_found": len(integrity_check["issues_found"]),
                "checks_performed": integrity_check["checks_performed"]
            },
            "recent_discrepancies": len(recent_discrepancies),
            "alerts": {
                "active_count": len(points_metrics_collector.system_alerts),
                "recent_critical": len([a for a in points_metrics_collector.system_alerts 
                                     if a.get("severity") == "critical" and 
                                     datetime.fromisoformat(a["timestamp"]) > datetime.utcnow().replace(hour=datetime.utcnow().hour-1)])
            }
        }

    async def validate_and_repair_system(self, db: AsyncSession, auto_repair: bool = False) -> dict:
        """
        Comprehensive system validation and optional repair.
        
        Args:
            db: Database session
            auto_repair: Whether to automatically repair found issues
            
        Returns:
            Dict with validation results and repair actions taken
        """
        # Run comprehensive integrity check
        integrity_results = await self.verify_system_integrity(db, fix_inconsistencies=auto_repair)
        
        # Check for balance discrepancies and alert if found
        for issue in integrity_results["issues_found"]:
            if issue["type"] == "balance_inconsistency":
                points_metrics_collector.record_balance_discrepancy(
                    user_id=issue["account_id"],
                    account_type=issue["account_type"],
                    expected_balance=issue["calculated_balance"],
                    actual_balance=issue["current_balance"],
                    transaction_sum=0,  # Will be calculated by the method
                    context={"detected_by": "system_validation", "auto_repair": auto_repair}
                )
        
        # Clean up old metrics data
        points_metrics_collector.cleanup_old_data(hours_to_keep=168)  # Keep 1 week
        
        return {
            "validation_timestamp": datetime.utcnow().isoformat(),
            "auto_repair_enabled": auto_repair,
            "integrity_results": integrity_results,
            "metrics_cleaned": True,
            "recommendations": self._generate_system_recommendations(integrity_results)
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
                recommendations.append({
                    "priority": "high",
                    "category": "data_integrity",
                    "message": f"Found {issue_counts['balance_inconsistency']} balance inconsistencies. Consider running repair operation.",
                    "action": "Run validate_and_repair_system with auto_repair=True"
                })
            
            if issue_counts.get("transaction_sequence_error", 0) > 0:
                recommendations.append({
                    "priority": "medium",
                    "category": "data_integrity",
                    "message": f"Found {issue_counts['transaction_sequence_error']} transaction sequence errors. Review transaction history.",
                    "action": "Investigate transaction sequence integrity"
                })
            
            if issue_counts.get("duplicate_operation_id", 0) > 0:
                recommendations.append({
                    "priority": "medium",
                    "category": "data_integrity",
                    "message": f"Found {issue_counts['duplicate_operation_id']} duplicate operation IDs. Review idempotency implementation.",
                    "action": "Investigate duplicate operation handling"
                })
        
        # Check metrics for performance issues
        metrics = points_metrics_collector.get_operation_metrics()
        for operation, op_metrics in metrics.items():
            if op_metrics["failure_rate"] > 5.0:
                recommendations.append({
                    "priority": "medium",
                    "category": "performance",
                    "message": f"High failure rate for {operation}: {op_metrics['failure_rate']:.2f}%",
                    "action": "Investigate error patterns and system load"
                })
            
            if op_metrics["retry_rate"] > 15.0:
                recommendations.append({
                    "priority": "low",
                    "category": "performance",
                    "message": f"High retry rate for {operation}: {op_metrics['retry_rate']:.2f}%",
                    "action": "Consider optimizing database connection pool or reducing contention"
                })
        
        if not recommendations:
            recommendations.append({
                "priority": "info",
                "category": "system_health",
                "message": "System is operating normally with no issues detected.",
                "action": "Continue regular monitoring"
            })
        
        return recommendations

    async def _check_duplicate_operation(
        self,
        operation_id: str,
        db: AsyncSession
    ) -> Optional[PointTransaction]:
        """检查是否存在重复的操作ID"""
        result = await db.execute(
            select(PointTransaction).where(
                PointTransaction.operation_id == operation_id
            )
        )
        return result.scalars().first()

    async def is_operation_duplicate(
        self,
        operation_id: str,
        db: AsyncSession
    ) -> bool:
        """检查操作是否为重复操作"""
        existing_transaction = await self._check_duplicate_operation(operation_id, db)
        return existing_transaction is not None

    async def get_operation_result(
        self,
        operation_id: str,
        db: AsyncSession
    ) -> Optional[PointTransaction]:
        """获取已执行操作的结果"""
        return await self._check_duplicate_operation(operation_id, db)

    # ==================== 邀请系统 ====================

    async def generate_invitation_code(
        self,
        inviter_type: Literal["user", "lawyer"],
        inviter_id: str,
        invitee_type: Literal["user", "lawyer"], # Kept for API compatibility, but logic ignores strict type binding
        db: AsyncSession
    ) -> InvitationCode:
        """生成邀请码（每个用户/律师只有一个）"""
        # Check if code already exists
        result = await db.execute(
            select(InvitationCode).where(
                InvitationCode.inviter_type == inviter_type,
                InvitationCode.inviter_id == inviter_id
            )
        )
        existing = result.scalars().first()
        if existing:
            return existing

        invitation = InvitationCode(
            inviter_type=inviter_type,
            inviter_id=inviter_id,
            invitee_type="any", # Generic code
            points_awarded=0 # Determine at usage time based on config
        )
        db.add(invitation)
        await db.flush()
        return invitation

    async def get_invitation_code(
        self,
        code: str,
        db: AsyncSession
    ) -> Optional[InvitationCode]:
        """获取邀请码信息"""
        result = await db.execute(
            select(InvitationCode).where(InvitationCode.code == code)
        )
        return result.scalars().first()

    async def use_invitation_code(
        self,
        code: str,
        invitee_id: str,
        invitee_type: Literal["user", "lawyer"],
        db: AsyncSession
    ) -> bool:
        """使用邀请码"""
        invitation = await self.get_invitation_code(code, db)
        
        if not invitation:
            return False
        # No status check needed as codes are reusable
        
        # Determine points based on invitee type
        if invitee_type == "lawyer":
            points = await self._get_setting("lawyer_invite_points", db)
        else:
            points = await self._get_setting("user_invite_points", db)

        # Record usage
        usage = InvitationUsage(
            invitation_code=code,
            invitee_type=invitee_type,
            invitee_id=invitee_id,
            points_awarded=points
        )
        db.add(usage)

        # 给邀请人增加积分
        await self.add_points(
            invitation.inviter_type,
            invitation.inviter_id,
            points,
            "invite",
            code,
            f"邀请{'律师' if invitee_type == 'lawyer' else '用户'}成功",
            db,
            operation_id=f"invite_{code}_{invitee_id}"  # Unique operation ID for invite
        )

        return True

    async def get_user_invitation_codes(
        self,
        inviter_type: Literal["user", "lawyer"],
        inviter_id: str,
        db: AsyncSession
    ) -> list[InvitationCode]:
        """获取用户的所有邀请码"""
        result = await db.execute(
            select(InvitationCode)
            .where(
                InvitationCode.inviter_type == inviter_type,
                InvitationCode.inviter_id == inviter_id
            )
            .order_by(InvitationCode.created_at.desc())
        )
        return list(result.scalars().all())

    # ==================== 每日打卡 ====================

    async def check_today_checkin(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession
    ) -> bool:
        """检查今天是否已打卡"""
        today = date.today()
        result = await db.execute(
            select(DailyCheckin).where(
                DailyCheckin.account_type == account_type,
                DailyCheckin.account_id == account_id,
                DailyCheckin.checkin_date == today
            )
        )
        return result.scalars().first() is not None

    async def daily_checkin(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession
    ) -> dict:
        """每日打卡"""
        today = date.today()

        # 检查是否已打卡
        if await self.check_today_checkin(account_type, account_id, db):
            return {
                "success": False,
                "points_awarded": 0,
                "message": "今天已经打卡过了",
                "today_checked": True
            }

        points_awarded = await self._get_setting("daily_checkin_points", db)

        # 创建打卡记录
        checkin = DailyCheckin(
            account_type=account_type,
            account_id=account_id,
            checkin_date=today,
            points_awarded=points_awarded
        )
        db.add(checkin)

        # 增加积分
        await self.add_points(
            account_type,
            account_id,
            points_awarded,
            "checkin",
            str(today),
            "每日打卡",
            db,
            operation_id=f"checkin_{account_type}_{account_id}_{today}"  # Unique operation ID for daily checkin
        )

        return {
            "success": True,
            "points_awarded": points_awarded,
            "message": f"打卡成功！获得{points_awarded}积分",
            "today_checked": True
        }

    # ==================== 案件积分 ====================

    def calculate_points_from_tokens(self, tokens: int, tokens_per_point: int) -> int:
        """根据token数计算积分消耗"""
        return (tokens + tokens_per_point - 1) // tokens_per_point  # 向上取整

    async def can_user_create_case(self, user_id: str, db: AsyncSession) -> bool:
        """检查用户是否有足够积分创建案件"""
        balance = await self.get_user_balance(user_id, db)
        return balance > 0

    async def consume_case_tokens(
        self,
        user_id: str,
        case_id: str,
        tokens_used: int,
        db: AsyncSession
    ) -> Optional[CasePointUsage]:
        """消耗案件创建的token并扣除积分"""
        tokens_per_point = await self._get_setting("token_cost_ratio", db)
        points_cost = self.calculate_points_from_tokens(tokens_used, tokens_per_point)
        
        if points_cost <= 0:
            return None

        # 扣除积分
        await self.consume_points(
            "user",
            user_id,
            points_cost,
            "case_chat",
            case_id,
            f"案件对话消耗{tokens_used}tokens",
            db,
            operation_id=f"case_chat_{case_id}_{user_id}_{tokens_used}"  # Unique operation ID for case chat
        )

        # 记录消耗
        usage = CasePointUsage(
            case_id=case_id,
            user_id=user_id,
            tokens_used=tokens_used,
            points_consumed=points_cost
        )
        db.add(usage)

        # 更新案件的积分统计
        result = await db.execute(select(Case).where(Case.id == case_id))
        case = result.scalars().first()
        if case:
            case.total_tokens_used = (case.total_tokens_used or 0) + tokens_used
            case.total_points_cost = (case.total_points_cost or 0) + points_cost

        await db.flush()
        return usage

    # ==================== 律师案件访问 ====================

    async def get_case_access(
        self,
        lawyer_id: str,
        case_id: str,
        db: AsyncSession
    ) -> Optional[LawyerCaseAccess]:
        """获取律师对案件的访问记录"""
        result = await db.execute(
            select(LawyerCaseAccess).where(
                LawyerCaseAccess.lawyer_id == lawyer_id,
                LawyerCaseAccess.case_id == case_id
            )
        )
        return result.scalars().first()

    async def get_case_points_cost(self, case_id: str, db: AsyncSession) -> int:
        """获取案件的积分价值"""
        result = await db.execute(select(Case).where(Case.id == case_id))
        case = result.scalars().first()
        if not case:
            return 0
        return case.total_points_cost or 0

    async def unlock_case_detail(
        self,
        lawyer_id: str,
        case_id: str,
        db: AsyncSession
    ) -> dict:
        """律师解锁案件详情（扣除50%积分）"""
        # 检查是否已解锁
        access = await self.get_case_access(lawyer_id, case_id, db)
        if access and access.detail_unlocked:
            return {
                "success": True,
                "points_spent": 0,
                "new_balance": await self.get_lawyer_balance(lawyer_id, db),
                "message": "已解锁"
            }

        # 计算需要的积分（案件积分的50%）
        case_points = await self.get_case_points_cost(case_id, db)
        unlock_ratio = await self._get_setting("case_unlock_ratio", db)
        points_needed = max(1, int(case_points * unlock_ratio))  # 至少1积分

        # 检查余额
        balance = await self.get_lawyer_balance(lawyer_id, db)
        if balance < points_needed:
            return {
                "success": False,
                "points_spent": 0,
                "new_balance": balance,
                "message": f"积分不足，需要{points_needed}积分，当前余额{balance}"
            }

        # 扣除积分
        await self.consume_points(
            "lawyer",
            lawyer_id,
            points_needed,
            "case_view",
            case_id,
            "解锁案件详情",
            db,
            operation_id=f"case_view_{lawyer_id}_{case_id}"  # Unique operation ID for case view
        )

        # 更新或创建访问记录
        if not access:
            access = LawyerCaseAccess(
                lawyer_id=lawyer_id,
                case_id=case_id,
                detail_unlocked=True,
                detail_points_paid=points_needed
            )
            db.add(access)
        else:
            access.detail_unlocked = True
            access.detail_points_paid = points_needed

        await db.flush()

        return {
            "success": True,
            "points_spent": points_needed,
            "new_balance": await self.get_lawyer_balance(lawyer_id, db),
            "message": f"解锁成功，消耗{points_needed}积分"
        }

    async def unlock_case_contact(
        self,
        lawyer_id: str,
        case_id: str,
        db: AsyncSession
    ) -> dict:
        """律师解锁用户联系方式（扣除另外50%积分）"""
        # 必须先解锁详情
        access = await self.get_case_access(lawyer_id, case_id, db)
        if not access or not access.detail_unlocked:
            return {
                "success": False,
                "points_spent": 0,
                "new_balance": await self.get_lawyer_balance(lawyer_id, db),
                "message": "请先解锁案件详情"
            }

        if access.contact_unlocked:
            return {
                "success": True,
                "points_spent": 0,
                "new_balance": await self.get_lawyer_balance(lawyer_id, db),
                "message": "已解锁联系方式"
            }

        # 计算需要的积分（案件积分的50%）
        case_points = await self.get_case_points_cost(case_id, db)
        contact_ratio = await self._get_setting("contact_unlock_ratio", db)
        points_needed = max(1, int(case_points * contact_ratio))

        # 检查余额
        balance = await self.get_lawyer_balance(lawyer_id, db)
        if balance < points_needed:
            return {
                "success": False,
                "points_spent": 0,
                "new_balance": balance,
                "message": f"积分不足，需要{points_needed}积分，当前余额{balance}"
            }

        # 扣除积分
        await self.consume_points(
            "lawyer",
            lawyer_id,
            points_needed,
            "case_contact",
            case_id,
            "解锁用户联系方式",
            db,
            operation_id=f"case_contact_{lawyer_id}_{case_id}"  # Unique operation ID for case contact
        )

        # 更新访问记录
        access.contact_unlocked = True
        access.contact_points_paid = points_needed

        await db.flush()

        return {
            "success": True,
            "points_spent": points_needed,
            "new_balance": await self.get_lawyer_balance(lawyer_id, db),
            "message": f"解锁成功，消耗{points_needed}积分"
        }

    # ==================== 律师充值 ====================

    async def recharge_lawyer(
        self,
        lawyer_id: str,
        amount_yuan: int,
        order_id: str,
        db: AsyncSession
    ) -> dict:
        """律师充值"""
        recharge_rate = await self._get_setting("lawyer_recharge_rate", db)
        points_to_add = amount_yuan * recharge_rate

        # 获取账户
        account = await self.get_lawyer_account(lawyer_id, db)
        if not account:
            raise ValueError("律师积分账户不存在")

        # 增加积分
        await self.add_points(
            "lawyer",
            lawyer_id,
            points_to_add,
            "recharge",
            order_id,
            f"充值{amount_yuan}元",
            db,
            operation_id=f"recharge_{lawyer_id}_{order_id}"  # Unique operation ID for recharge
        )

        # 更新充值统计
        account.total_recharged += amount_yuan

        return {
            "success": True,
            "points_added": points_to_add,
            "new_balance": account.balance,
            "order_id": order_id,
            "message": f"充值成功，获得{points_to_add}积分"
        }

    # ==================== 交易记录查询 ====================

    async def get_transactions(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession,
        limit: int = 50,
        offset: int = 0
    ) -> tuple[list[PointTransaction], int]:
        """获取交易记录"""
        # 查询总数
        count_result = await db.execute(
            select(sql_func.count(PointTransaction.id)).where(
                PointTransaction.account_type == account_type,
                PointTransaction.account_id == account_id
            )
        )
        total = count_result.scalar() or 0

        # 查询记录
        result = await db.execute(
            select(PointTransaction)
            .where(
                PointTransaction.account_type == account_type,
                PointTransaction.account_id == account_id
            )
            .order_by(PointTransaction.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        transactions = list(result.scalars().all())

        return transactions, total

    # ==================== Balance Validation and Constraints ====================

    async def validate_balance_non_negative(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        proposed_balance: int,
        db: AsyncSession,
        allow_overdraft: bool = False,
        overdraft_limit: int = 0
    ) -> dict:
        """
        Validate that a proposed balance change would not result in negative balance.
        
        Args:
            account_type: Type of account ("user" or "lawyer")
            account_id: Account identifier
            proposed_balance: The balance that would result from the operation
            db: Database session
            allow_overdraft: Whether to allow negative balances up to a limit
            overdraft_limit: Maximum negative balance allowed (positive number)
        
        Returns:
            Dict with validation result and details
        """
        # Check if proposed balance would be negative
        if proposed_balance >= 0:
            return {
                "valid": True,
                "proposed_balance": proposed_balance,
                "allow_overdraft": allow_overdraft,
                "overdraft_limit": overdraft_limit,
                "message": "Balance is non-negative"
            }
        
        # If negative balance and overdraft not allowed
        if not allow_overdraft:
            return {
                "valid": False,
                "proposed_balance": proposed_balance,
                "allow_overdraft": allow_overdraft,
                "overdraft_limit": overdraft_limit,
                "message": f"Operation would result in negative balance: {proposed_balance}. Overdraft not allowed."
            }
        
        # If overdraft allowed, check against limit
        if abs(proposed_balance) <= overdraft_limit:
            return {
                "valid": True,
                "proposed_balance": proposed_balance,
                "allow_overdraft": allow_overdraft,
                "overdraft_limit": overdraft_limit,
                "message": f"Negative balance {proposed_balance} within overdraft limit of {overdraft_limit}"
            }
        else:
            return {
                "valid": False,
                "proposed_balance": proposed_balance,
                "allow_overdraft": allow_overdraft,
                "overdraft_limit": overdraft_limit,
                "message": f"Proposed balance {proposed_balance} exceeds overdraft limit of {overdraft_limit}"
            }

    async def get_overdraft_settings(
        self,
        account_type: Literal["user", "lawyer"],
        db: AsyncSession
    ) -> dict:
        """
        Get overdraft settings for the specified account type.
        
        Returns:
            Dict with overdraft configuration
        """
        if account_type == "user":
            allow_overdraft = await self._get_setting("user_allow_overdraft", db) or False
            overdraft_limit = await self._get_setting("user_overdraft_limit", db) or 0
        else:
            allow_overdraft = await self._get_setting("lawyer_allow_overdraft", db) or False
            overdraft_limit = await self._get_setting("lawyer_overdraft_limit", db) or 0
        
        return {
            "allow_overdraft": allow_overdraft,
            "overdraft_limit": overdraft_limit
        }

    async def enforce_balance_constraints(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        current_balance: int,
        amount_change: int,
        db: AsyncSession
    ) -> dict:
        """
        Enforce balance constraints before executing a points operation.
        
        Args:
            account_type: Type of account
            account_id: Account identifier  
            current_balance: Current account balance
            amount_change: Proposed change (positive for add, negative for consume)
            db: Database session
            
        Returns:
            Dict with enforcement result
        """
        proposed_balance = current_balance + amount_change
        
        # Get overdraft settings for this account type
        overdraft_settings = await self.get_overdraft_settings(account_type, db)
        
        # Validate the proposed balance
        validation_result = await self.validate_balance_non_negative(
            account_type=account_type,
            account_id=account_id,
            proposed_balance=proposed_balance,
            db=db,
            allow_overdraft=overdraft_settings["allow_overdraft"],
            overdraft_limit=overdraft_settings["overdraft_limit"]
        )
        
        return {
            "allowed": validation_result["valid"],
            "current_balance": current_balance,
            "amount_change": amount_change,
            "proposed_balance": proposed_balance,
            "validation_details": validation_result,
            "overdraft_settings": overdraft_settings
        }

    async def validate_operation_constraints(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        operation_type: Literal["add", "consume"],
        db: AsyncSession
    ) -> dict:
        """
        Validate that a points operation meets all constraints before execution.
        
        Args:
            account_type: Type of account
            account_id: Account identifier
            amount: Amount to add or consume (always positive)
            operation_type: Type of operation ("add" or "consume")
            db: Database session
            
        Returns:
            Dict with validation result and details
        """
        # Get current account
        if account_type == "user":
            account = await self.get_user_account(account_id, db)
        else:
            account = await self.get_lawyer_account(account_id, db)
        
        if not account:
            return {
                "valid": False,
                "error": f"{account_type.title()} account not found",
                "account_exists": False
            }
        
        current_balance = account.balance
        
        # Calculate amount change (negative for consume operations)
        amount_change = amount if operation_type == "add" else -amount
        
        # Enforce balance constraints
        constraint_result = await self.enforce_balance_constraints(
            account_type=account_type,
            account_id=account_id,
            current_balance=current_balance,
            amount_change=amount_change,
            db=db
        )
        
        return {
            "valid": constraint_result["allowed"],
            "account_exists": True,
            "operation_type": operation_type,
            "amount": amount,
            "constraint_result": constraint_result,
            "error": None if constraint_result["allowed"] else constraint_result["validation_details"]["message"]
        }

    # ==================== System Integrity Verification ====================

    async def verify_system_integrity(
        self,
        db: AsyncSession,
        fix_inconsistencies: bool = False
    ) -> dict:
        """
        Perform comprehensive system integrity verification across all accounts.
        
        Args:
            db: Database session
            fix_inconsistencies: Whether to automatically fix found inconsistencies
            
        Returns:
            Dict with comprehensive integrity check results
        """
        integrity_results = {
            "system_healthy": True,
            "checks_performed": [],
            "issues_found": [],
            "fixes_applied": [],
            "summary": {}
        }
        
        # Check 1: Balance consistency across all accounts
        balance_check = await self.validate_all_accounts_consistency(db)
        integrity_results["checks_performed"].append("balance_consistency")
        integrity_results["summary"]["balance_consistency"] = {
            "consistent": balance_check["system_consistent"],
            "accounts_checked": balance_check["total_accounts_checked"],
            "inconsistent_count": balance_check["inconsistent_accounts_count"],
            "total_discrepancy": balance_check["total_discrepancy"]
        }
        
        if not balance_check["system_consistent"]:
            integrity_results["system_healthy"] = False
            for inconsistent_account in balance_check["inconsistent_accounts"]:
                integrity_results["issues_found"].append({
                    "type": "balance_inconsistency",
                    "account_type": inconsistent_account["account_type"],
                    "account_id": inconsistent_account["account_id"],
                    "current_balance": inconsistent_account["current_balance"],
                    "calculated_balance": inconsistent_account["calculated_balance"],
                    "discrepancy": inconsistent_account["discrepancy"]
                })
                
                # Fix if requested
                if fix_inconsistencies:
                    repair_result = await self.repair_account_balance(
                        inconsistent_account["account_type"],
                        inconsistent_account["account_id"],
                        db
                    )
                    if repair_result["repaired"]:
                        integrity_results["fixes_applied"].append({
                            "type": "balance_repair",
                            "account_type": inconsistent_account["account_type"],
                            "account_id": inconsistent_account["account_id"],
                            "old_balance": repair_result["old_balance"],
                            "new_balance": repair_result["new_balance"]
                        })
        
        # Check 2: Transaction sequence integrity
        sequence_check = await self.verify_transaction_sequences(db)
        integrity_results["checks_performed"].append("transaction_sequences")
        integrity_results["summary"]["transaction_sequences"] = {
            "valid": sequence_check["all_sequences_valid"],
            "accounts_checked": sequence_check["accounts_checked"],
            "invalid_sequences": len(sequence_check["invalid_sequences"])
        }
        
        if not sequence_check["all_sequences_valid"]:
            integrity_results["system_healthy"] = False
            for invalid_sequence in sequence_check["invalid_sequences"]:
                integrity_results["issues_found"].append({
                    "type": "transaction_sequence_error",
                    "account_type": invalid_sequence["account_type"],
                    "account_id": invalid_sequence["account_id"],
                    "error": invalid_sequence["error"],
                    "details": invalid_sequence["details"]
                })
        
        # Check 3: Orphaned transactions
        orphan_check = await self.find_orphaned_transactions(db)
        integrity_results["checks_performed"].append("orphaned_transactions")
        integrity_results["summary"]["orphaned_transactions"] = {
            "found": len(orphan_check["orphaned_transactions"]),
            "total_transactions_checked": orphan_check["total_transactions_checked"]
        }
        
        if orphan_check["orphaned_transactions"]:
            integrity_results["system_healthy"] = False
            for orphan in orphan_check["orphaned_transactions"]:
                integrity_results["issues_found"].append({
                    "type": "orphaned_transaction",
                    "transaction_id": orphan["transaction_id"],
                    "account_type": orphan["account_type"],
                    "account_id": orphan["account_id"],
                    "reason": orphan["reason"]
                })
        
        # Check 4: Duplicate operation IDs
        duplicate_check = await self.find_duplicate_operations(db)
        integrity_results["checks_performed"].append("duplicate_operations")
        integrity_results["summary"]["duplicate_operations"] = {
            "found": len(duplicate_check["duplicates"]),
            "total_operations_checked": duplicate_check["total_operations_checked"]
        }
        
        if duplicate_check["duplicates"]:
            integrity_results["system_healthy"] = False
            for duplicate in duplicate_check["duplicates"]:
                integrity_results["issues_found"].append({
                    "type": "duplicate_operation_id",
                    "operation_id": duplicate["operation_id"],
                    "transaction_count": duplicate["transaction_count"],
                    "transaction_ids": duplicate["transaction_ids"]
                })
        
        # Check 5: Balance constraint violations
        constraint_check = await self.verify_balance_constraints(db)
        integrity_results["checks_performed"].append("balance_constraints")
        integrity_results["summary"]["balance_constraints"] = {
            "violations_found": len(constraint_check["violations"]),
            "accounts_checked": constraint_check["accounts_checked"]
        }
        
        if constraint_check["violations"]:
            integrity_results["system_healthy"] = False
            for violation in constraint_check["violations"]:
                integrity_results["issues_found"].append({
                    "type": "balance_constraint_violation",
                    "account_type": violation["account_type"],
                    "account_id": violation["account_id"],
                    "current_balance": violation["current_balance"],
                    "violation_type": violation["violation_type"],
                    "details": violation["details"]
                })
        
        return integrity_results

    async def verify_transaction_sequences(self, db: AsyncSession) -> dict:
        """
        Verify that transaction sequences are valid for all accounts.
        
        Returns:
            Dict with sequence validation results
        """
        # Get all accounts
        user_accounts_result = await db.execute(select(UserPointAccount))
        user_accounts = user_accounts_result.scalars().all()
        
        lawyer_accounts_result = await db.execute(select(LawyerPointAccount))
        lawyer_accounts = lawyer_accounts_result.scalars().all()
        
        all_accounts = []
        for account in user_accounts:
            all_accounts.append(("user", account.user_id))
        for account in lawyer_accounts:
            all_accounts.append(("lawyer", account.lawyer_id))
        
        invalid_sequences = []
        accounts_checked = len(all_accounts)
        
        for account_type, account_id in all_accounts:
            # Get all transactions for this account in chronological order
            result = await db.execute(
                select(PointTransaction).where(
                    PointTransaction.account_type == account_type,
                    PointTransaction.account_id == account_id
                ).order_by(PointTransaction.created_at)
            )
            transactions = list(result.scalars().all())
            
            if not transactions:
                continue
            
            # Verify sequence integrity
            for i, transaction in enumerate(transactions):
                # Check if balance_before and balance_after are set
                if transaction.balance_before is None or transaction.balance_after is None:
                    invalid_sequences.append({
                        "account_type": account_type,
                        "account_id": account_id,
                        "transaction_id": transaction.id,
                        "error": "missing_balance_snapshots",
                        "details": f"Transaction missing balance_before or balance_after"
                    })
                    continue
                
                # Check if balance change matches transaction amount
                expected_change = transaction.amount
                actual_change = transaction.balance_after - transaction.balance_before
                if expected_change != actual_change:
                    invalid_sequences.append({
                        "account_type": account_type,
                        "account_id": account_id,
                        "transaction_id": transaction.id,
                        "error": "balance_change_mismatch",
                        "details": f"Expected change {expected_change}, actual {actual_change}"
                    })
                
                # Check sequence continuity (except for first transaction)
                if i > 0:
                    previous_transaction = transactions[i-1]
                    if previous_transaction.balance_after != transaction.balance_before:
                        invalid_sequences.append({
                            "account_type": account_type,
                            "account_id": account_id,
                            "transaction_id": transaction.id,
                            "error": "sequence_gap",
                            "details": f"Previous balance_after {previous_transaction.balance_after} != current balance_before {transaction.balance_before}"
                        })
        
        return {
            "all_sequences_valid": len(invalid_sequences) == 0,
            "accounts_checked": accounts_checked,
            "invalid_sequences": invalid_sequences
        }

    async def find_orphaned_transactions(self, db: AsyncSession) -> dict:
        """
        Find transactions that reference non-existent accounts.
        
        Returns:
            Dict with orphaned transaction information
        """
        # Get all transactions
        result = await db.execute(select(PointTransaction))
        all_transactions = list(result.scalars().all())
        
        # Get all existing account IDs
        user_accounts_result = await db.execute(select(UserPointAccount.user_id))
        existing_user_ids = set(row[0] for row in user_accounts_result.fetchall())
        
        lawyer_accounts_result = await db.execute(select(LawyerPointAccount.lawyer_id))
        existing_lawyer_ids = set(row[0] for row in lawyer_accounts_result.fetchall())
        
        orphaned_transactions = []
        
        for transaction in all_transactions:
            is_orphaned = False
            reason = ""
            
            if transaction.account_type == "user":
                if transaction.account_id not in existing_user_ids:
                    is_orphaned = True
                    reason = "User account does not exist"
            elif transaction.account_type == "lawyer":
                if transaction.account_id not in existing_lawyer_ids:
                    is_orphaned = True
                    reason = "Lawyer account does not exist"
            else:
                is_orphaned = True
                reason = f"Invalid account type: {transaction.account_type}"
            
            if is_orphaned:
                orphaned_transactions.append({
                    "transaction_id": transaction.id,
                    "account_type": transaction.account_type,
                    "account_id": transaction.account_id,
                    "amount": transaction.amount,
                    "created_at": transaction.created_at,
                    "reason": reason
                })
        
        return {
            "orphaned_transactions": orphaned_transactions,
            "total_transactions_checked": len(all_transactions)
        }

    async def find_duplicate_operations(self, db: AsyncSession) -> dict:
        """
        Find transactions with duplicate operation IDs.
        
        Returns:
            Dict with duplicate operation information
        """
        # Get all transactions with operation IDs
        result = await db.execute(
            select(PointTransaction).where(
                PointTransaction.operation_id.isnot(None)
            )
        )
        transactions_with_ops = list(result.scalars().all())
        
        # Group by operation_id
        operation_groups = {}
        for transaction in transactions_with_ops:
            op_id = transaction.operation_id
            if op_id not in operation_groups:
                operation_groups[op_id] = []
            operation_groups[op_id].append(transaction)
        
        # Find duplicates
        duplicates = []
        for op_id, transactions in operation_groups.items():
            if len(transactions) > 1:
                duplicates.append({
                    "operation_id": op_id,
                    "transaction_count": len(transactions),
                    "transaction_ids": [t.id for t in transactions],
                    "accounts_affected": list(set((t.account_type, t.account_id) for t in transactions))
                })
        
        return {
            "duplicates": duplicates,
            "total_operations_checked": len(operation_groups)
        }

    async def verify_balance_constraints(self, db: AsyncSession) -> dict:
        """
        Verify that all account balances respect configured constraints.
        
        Returns:
            Dict with constraint violation information
        """
        violations = []
        accounts_checked = 0
        
        # Check user accounts
        user_accounts_result = await db.execute(select(UserPointAccount))
        user_accounts = user_accounts_result.scalars().all()
        
        for account in user_accounts:
            accounts_checked += 1
            
            # Get overdraft settings for users
            overdraft_settings = await self.get_overdraft_settings("user", db)
            
            # Check if balance violates constraints
            if account.balance < 0:
                if not overdraft_settings["allow_overdraft"]:
                    violations.append({
                        "account_type": "user",
                        "account_id": account.user_id,
                        "current_balance": account.balance,
                        "violation_type": "negative_balance_not_allowed",
                        "details": f"Balance {account.balance} is negative but overdraft not allowed"
                    })
                elif abs(account.balance) > overdraft_settings["overdraft_limit"]:
                    violations.append({
                        "account_type": "user",
                        "account_id": account.user_id,
                        "current_balance": account.balance,
                        "violation_type": "overdraft_limit_exceeded",
                        "details": f"Balance {account.balance} exceeds overdraft limit {overdraft_settings['overdraft_limit']}"
                    })
        
        # Check lawyer accounts
        lawyer_accounts_result = await db.execute(select(LawyerPointAccount))
        lawyer_accounts = lawyer_accounts_result.scalars().all()
        
        for account in lawyer_accounts:
            accounts_checked += 1
            
            # Get overdraft settings for lawyers
            overdraft_settings = await self.get_overdraft_settings("lawyer", db)
            
            # Check if balance violates constraints
            if account.balance < 0:
                if not overdraft_settings["allow_overdraft"]:
                    violations.append({
                        "account_type": "lawyer",
                        "account_id": account.lawyer_id,
                        "current_balance": account.balance,
                        "violation_type": "negative_balance_not_allowed",
                        "details": f"Balance {account.balance} is negative but overdraft not allowed"
                    })
                elif abs(account.balance) > overdraft_settings["overdraft_limit"]:
                    violations.append({
                        "account_type": "lawyer",
                        "account_id": account.lawyer_id,
                        "current_balance": account.balance,
                        "violation_type": "overdraft_limit_exceeded",
                        "details": f"Balance {account.balance} exceeds overdraft limit {overdraft_settings['overdraft_limit']}"
                    })
        
        return {
            "violations": violations,
            "accounts_checked": accounts_checked
        }

    async def run_automated_integrity_checks(
        self,
        db: AsyncSession,
        fix_issues: bool = False
    ) -> dict:
        """
        Run automated integrity checks that can be scheduled periodically.
        
        Args:
            db: Database session
            fix_issues: Whether to automatically fix found issues
            
        Returns:
            Dict with check results and any fixes applied
        """
        check_results = await self.verify_system_integrity(db, fix_inconsistencies=fix_issues)
        
        # Add timestamp and check metadata
        from datetime import datetime
        check_results["check_timestamp"] = datetime.utcnow().isoformat()
        check_results["auto_fix_enabled"] = fix_issues
        check_results["check_type"] = "automated_integrity_check"
        
        # Log results for monitoring
        if not check_results["system_healthy"]:
            logging.warning(
                f"System integrity check found {len(check_results['issues_found'])} issues. "
                f"Auto-fix enabled: {fix_issues}"
            )
            
            # Log each issue type count
            issue_counts = {}
            for issue in check_results["issues_found"]:
                issue_type = issue["type"]
                issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1
            
            logging.warning(f"Issue breakdown: {issue_counts}")
        else:
            logging.info("System integrity check passed - no issues found")
        
        return check_results

    # ==================== 数据一致性验证 ====================

    async def validate_account_balance_consistency(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession
    ) -> dict:
        """验证单个账户的余额一致性"""
        # 获取当前账户余额
        if account_type == "user":
            account = await self.get_user_account(account_id, db)
        else:
            account = await self.get_lawyer_account(account_id, db)
        
        if not account:
            return {
                "account_type": account_type,
                "account_id": account_id,
                "consistent": False,
                "error": "Account not found",
                "current_balance": None,
                "calculated_balance": None,
                "discrepancy": None
            }

        current_balance = account.balance

        # 计算基于交易记录的余额
        # 注意：我们需要考虑初始余额，因为交易记录只记录变化
        result = await db.execute(
            select(sql_func.sum(PointTransaction.amount)).where(
                PointTransaction.account_type == account_type,
                PointTransaction.account_id == account_id
            )
        )
        transaction_sum = result.scalar() or 0

        # 获取账户的初始余额（通过查看最早的交易记录的balance_before）
        earliest_transaction_result = await db.execute(
            select(PointTransaction.balance_before).where(
                PointTransaction.account_type == account_type,
                PointTransaction.account_id == account_id
            ).order_by(PointTransaction.created_at.asc()).limit(1)
        )
        earliest_balance_before = earliest_transaction_result.scalar()
        
        if earliest_balance_before is not None:
            # 如果有交易记录，计算的余额应该是初始余额加上所有交易的总和
            calculated_balance = earliest_balance_before + transaction_sum
        else:
            # 如果没有交易记录，计算的余额就是当前余额（应该是初始余额）
            calculated_balance = current_balance

        # 检查一致性
        is_consistent = current_balance == calculated_balance
        discrepancy = current_balance - calculated_balance if not is_consistent else 0

        return {
            "account_type": account_type,
            "account_id": account_id,
            "consistent": is_consistent,
            "current_balance": current_balance,
            "calculated_balance": calculated_balance,
            "discrepancy": discrepancy,
            "error": None
        }

    async def validate_all_accounts_consistency(
        self,
        db: AsyncSession
    ) -> dict:
        """验证所有账户的余额一致性"""
        inconsistent_accounts = []
        total_accounts_checked = 0
        total_discrepancy = 0

        # 检查所有用户账户
        user_accounts_result = await db.execute(select(UserPointAccount))
        user_accounts = user_accounts_result.scalars().all()
        
        for account in user_accounts:
            total_accounts_checked += 1
            validation_result = await self.validate_account_balance_consistency(
                "user", account.user_id, db
            )
            if not validation_result["consistent"]:
                inconsistent_accounts.append(validation_result)
                total_discrepancy += abs(validation_result["discrepancy"])

        # 检查所有律师账户
        lawyer_accounts_result = await db.execute(select(LawyerPointAccount))
        lawyer_accounts = lawyer_accounts_result.scalars().all()
        
        for account in lawyer_accounts:
            total_accounts_checked += 1
            validation_result = await self.validate_account_balance_consistency(
                "lawyer", account.lawyer_id, db
            )
            if not validation_result["consistent"]:
                inconsistent_accounts.append(validation_result)
                total_discrepancy += abs(validation_result["discrepancy"])

        return {
            "system_consistent": len(inconsistent_accounts) == 0,
            "total_accounts_checked": total_accounts_checked,
            "inconsistent_accounts_count": len(inconsistent_accounts),
            "total_discrepancy": total_discrepancy,
            "inconsistent_accounts": inconsistent_accounts
        }

    async def repair_account_balance(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession
    ) -> dict:
        """修复账户余额不一致问题"""
        # 首先验证当前状态
        validation_result = await self.validate_account_balance_consistency(
            account_type, account_id, db
        )
        
        if validation_result["consistent"]:
            return {
                "repaired": False,
                "message": "Account balance is already consistent",
                "old_balance": validation_result["current_balance"],
                "new_balance": validation_result["current_balance"]
            }

        # 获取账户并使用行锁
        if account_type == "user":
            account = await self.get_user_account(account_id, db, for_update=True)
        else:
            account = await self.get_lawyer_account(account_id, db, for_update=True)

        if not account:
            return {
                "repaired": False,
                "message": "Account not found",
                "old_balance": None,
                "new_balance": None
            }

        old_balance = account.balance
        correct_balance = validation_result["calculated_balance"]

        # 更新余额
        account.balance = correct_balance
        account.version += 1
        
        await db.flush()

        return {
            "repaired": True,
            "message": f"Balance repaired from {old_balance} to {correct_balance}",
            "old_balance": old_balance,
            "new_balance": correct_balance,
            "discrepancy_fixed": old_balance - correct_balance
        }


# 单例服务实例
point_service = PointService()
