"""
System integrity verification and data consistency checks.

Handles balance consistency validation, transaction sequence verification,
orphan detection, duplicate operation detection, and automated repair.
"""

# mypy: disable-error-code="attr-defined,assignment,arg-type,var-annotated,index,unreachable"
import logging
from datetime import datetime
from typing import Literal

from sqlalchemy import func as sql_func
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    LawyerPointAccount,
    PointTransaction,
    UserPointAccount,
)

logger = logging.getLogger(__name__)


class IntegrityMixin:
    """Mixin providing system integrity verification and repair."""

    async def verify_system_integrity(self, db: AsyncSession, fix_inconsistencies: bool = False) -> dict:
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
            "summary": {},
        }

        # Check 1: Balance consistency
        balance_check = await self.validate_all_accounts_consistency(db)
        integrity_results["checks_performed"].append("balance_consistency")
        integrity_results["summary"]["balance_consistency"] = {
            "consistent": balance_check["system_consistent"],
            "accounts_checked": balance_check["total_accounts_checked"],
            "inconsistent_count": balance_check["inconsistent_accounts_count"],
            "total_discrepancy": balance_check["total_discrepancy"],
        }

        if not balance_check["system_consistent"]:
            integrity_results["system_healthy"] = False
            for inconsistent_account in balance_check["inconsistent_accounts"]:
                integrity_results["issues_found"].append(
                    {
                        "type": "balance_inconsistency",
                        "account_type": inconsistent_account["account_type"],
                        "account_id": inconsistent_account["account_id"],
                        "current_balance": inconsistent_account["current_balance"],
                        "calculated_balance": inconsistent_account["calculated_balance"],
                        "discrepancy": inconsistent_account["discrepancy"],
                    }
                )

                if fix_inconsistencies:
                    repair_result = await self.repair_account_balance(
                        inconsistent_account["account_type"], inconsistent_account["account_id"], db
                    )
                    if repair_result["repaired"]:
                        integrity_results["fixes_applied"].append(
                            {
                                "type": "balance_repair",
                                "account_type": inconsistent_account["account_type"],
                                "account_id": inconsistent_account["account_id"],
                                "old_balance": repair_result["old_balance"],
                                "new_balance": repair_result["new_balance"],
                            }
                        )

        # Check 2: Transaction sequence integrity
        sequence_check = await self.verify_transaction_sequences(db)
        integrity_results["checks_performed"].append("transaction_sequences")
        integrity_results["summary"]["transaction_sequences"] = {
            "valid": sequence_check["all_sequences_valid"],
            "accounts_checked": sequence_check["accounts_checked"],
            "invalid_sequences": len(sequence_check["invalid_sequences"]),
        }

        if not sequence_check["all_sequences_valid"]:
            integrity_results["system_healthy"] = False
            for invalid_sequence in sequence_check["invalid_sequences"]:
                integrity_results["issues_found"].append(
                    {
                        "type": "transaction_sequence_error",
                        "account_type": invalid_sequence["account_type"],
                        "account_id": invalid_sequence["account_id"],
                        "error": invalid_sequence["error"],
                        "details": invalid_sequence["details"],
                    }
                )

        # Check 3: Orphaned transactions
        orphan_check = await self.find_orphaned_transactions(db)
        integrity_results["checks_performed"].append("orphaned_transactions")
        integrity_results["summary"]["orphaned_transactions"] = {
            "found": len(orphan_check["orphaned_transactions"]),
            "total_transactions_checked": orphan_check["total_transactions_checked"],
        }

        if orphan_check["orphaned_transactions"]:
            integrity_results["system_healthy"] = False
            for orphan in orphan_check["orphaned_transactions"]:
                integrity_results["issues_found"].append(
                    {
                        "type": "orphaned_transaction",
                        "transaction_id": orphan["transaction_id"],
                        "account_type": orphan["account_type"],
                        "account_id": orphan["account_id"],
                        "reason": orphan["reason"],
                    }
                )

        # Check 4: Duplicate operation IDs
        duplicate_check = await self.find_duplicate_operations(db)
        integrity_results["checks_performed"].append("duplicate_operations")
        integrity_results["summary"]["duplicate_operations"] = {
            "found": len(duplicate_check["duplicates"]),
            "total_operations_checked": duplicate_check["total_operations_checked"],
        }

        if duplicate_check["duplicates"]:
            integrity_results["system_healthy"] = False
            for duplicate in duplicate_check["duplicates"]:
                integrity_results["issues_found"].append(
                    {
                        "type": "duplicate_operation_id",
                        "operation_id": duplicate["operation_id"],
                        "transaction_count": duplicate["transaction_count"],
                        "transaction_ids": duplicate["transaction_ids"],
                    }
                )

        # Check 5: Balance constraint violations
        constraint_check = await self.verify_balance_constraints(db)
        integrity_results["checks_performed"].append("balance_constraints")
        integrity_results["summary"]["balance_constraints"] = {
            "violations_found": len(constraint_check["violations"]),
            "accounts_checked": constraint_check["accounts_checked"],
        }

        if constraint_check["violations"]:
            integrity_results["system_healthy"] = False
            for violation in constraint_check["violations"]:
                integrity_results["issues_found"].append(
                    {
                        "type": "balance_constraint_violation",
                        "account_type": violation["account_type"],
                        "account_id": violation["account_id"],
                        "current_balance": violation["current_balance"],
                        "violation_type": violation["violation_type"],
                        "details": violation["details"],
                    }
                )

        return integrity_results

    async def verify_transaction_sequences(self, db: AsyncSession) -> dict:
        """Verify that transaction sequences are valid for all accounts."""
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
            result = await db.execute(
                select(PointTransaction)
                .where(PointTransaction.account_type == account_type, PointTransaction.account_id == account_id)
                .order_by(PointTransaction.created_at)
            )
            transactions = list(result.scalars().all())

            if not transactions:
                continue

            for i, transaction in enumerate(transactions):
                if transaction.balance_before is None or transaction.balance_after is None:
                    invalid_sequences.append(
                        {
                            "account_type": account_type,
                            "account_id": account_id,
                            "transaction_id": transaction.id,
                            "error": "missing_balance_snapshots",
                            "details": "Transaction missing balance_before or balance_after",
                        }
                    )
                    continue

                expected_change = transaction.amount
                actual_change = transaction.balance_after - transaction.balance_before
                if expected_change != actual_change:
                    invalid_sequences.append(
                        {
                            "account_type": account_type,
                            "account_id": account_id,
                            "transaction_id": transaction.id,
                            "error": "balance_change_mismatch",
                            "details": f"Expected change {expected_change}, actual {actual_change}",
                        }
                    )

                if i > 0:
                    previous_transaction = transactions[i - 1]
                    if previous_transaction.balance_after != transaction.balance_before:
                        invalid_sequences.append(
                            {
                                "account_type": account_type,
                                "account_id": account_id,
                                "transaction_id": transaction.id,
                                "error": "sequence_gap",
                                "details": f"Previous balance_after {previous_transaction.balance_after} != current balance_before {transaction.balance_before}",
                            }
                        )

        return {
            "all_sequences_valid": len(invalid_sequences) == 0,
            "accounts_checked": accounts_checked,
            "invalid_sequences": invalid_sequences,
        }

    async def find_orphaned_transactions(self, db: AsyncSession) -> dict:
        """Find transactions that reference non-existent accounts."""
        result = await db.execute(select(PointTransaction))
        all_transactions = list(result.scalars().all())

        user_accounts_result = await db.execute(select(UserPointAccount.user_id))
        existing_user_ids = {row[0] for row in user_accounts_result.fetchall()}

        lawyer_accounts_result = await db.execute(select(LawyerPointAccount.lawyer_id))
        existing_lawyer_ids = {row[0] for row in lawyer_accounts_result.fetchall()}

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
                orphaned_transactions.append(
                    {
                        "transaction_id": transaction.id,
                        "account_type": transaction.account_type,
                        "account_id": transaction.account_id,
                        "amount": transaction.amount,
                        "created_at": transaction.created_at,
                        "reason": reason,
                    }
                )

        return {"orphaned_transactions": orphaned_transactions, "total_transactions_checked": len(all_transactions)}

    async def find_duplicate_operations(self, db: AsyncSession) -> dict:
        """Find transactions with duplicate operation IDs."""
        result = await db.execute(select(PointTransaction).where(PointTransaction.operation_id.isnot(None)))
        transactions_with_ops = list(result.scalars().all())

        operation_groups = {}
        for transaction in transactions_with_ops:
            op_id = transaction.operation_id
            if op_id not in operation_groups:
                operation_groups[op_id] = []
            operation_groups[op_id].append(transaction)

        duplicates = []
        for op_id, transactions in operation_groups.items():
            if len(transactions) > 1:
                duplicates.append(
                    {
                        "operation_id": op_id,
                        "transaction_count": len(transactions),
                        "transaction_ids": [t.id for t in transactions],
                        "accounts_affected": list({(t.account_type, t.account_id) for t in transactions}),
                    }
                )

        return {"duplicates": duplicates, "total_operations_checked": len(operation_groups)}

    async def verify_balance_constraints(self, db: AsyncSession) -> dict:
        """Verify that all account balances respect configured constraints."""
        violations = []
        accounts_checked = 0

        user_accounts_result = await db.execute(select(UserPointAccount))
        user_accounts = user_accounts_result.scalars().all()

        for account in user_accounts:
            accounts_checked += 1
            overdraft_settings = await self.get_overdraft_settings("user", db)

            if account.balance < 0:
                if not overdraft_settings["allow_overdraft"]:
                    violations.append(
                        {
                            "account_type": "user",
                            "account_id": account.user_id,
                            "current_balance": account.balance,
                            "violation_type": "negative_balance_not_allowed",
                            "details": f"Balance {account.balance} is negative but overdraft not allowed",
                        }
                    )
                elif abs(account.balance) > overdraft_settings["overdraft_limit"]:
                    violations.append(
                        {
                            "account_type": "user",
                            "account_id": account.user_id,
                            "current_balance": account.balance,
                            "violation_type": "overdraft_limit_exceeded",
                            "details": f"Balance {account.balance} exceeds overdraft limit {overdraft_settings['overdraft_limit']}",
                        }
                    )

        lawyer_accounts_result = await db.execute(select(LawyerPointAccount))
        lawyer_accounts = lawyer_accounts_result.scalars().all()

        for account in lawyer_accounts:
            accounts_checked += 1
            overdraft_settings = await self.get_overdraft_settings("lawyer", db)

            if account.balance < 0:
                if not overdraft_settings["allow_overdraft"]:
                    violations.append(
                        {
                            "account_type": "lawyer",
                            "account_id": account.lawyer_id,
                            "current_balance": account.balance,
                            "violation_type": "negative_balance_not_allowed",
                            "details": f"Balance {account.balance} is negative but overdraft not allowed",
                        }
                    )
                elif abs(account.balance) > overdraft_settings["overdraft_limit"]:
                    violations.append(
                        {
                            "account_type": "lawyer",
                            "account_id": account.lawyer_id,
                            "current_balance": account.balance,
                            "violation_type": "overdraft_limit_exceeded",
                            "details": f"Balance {account.balance} exceeds overdraft limit {overdraft_settings['overdraft_limit']}",
                        }
                    )

        return {"violations": violations, "accounts_checked": accounts_checked}

    async def run_automated_integrity_checks(self, db: AsyncSession, fix_issues: bool = False) -> dict:
        """
        Run automated integrity checks that can be scheduled periodically.

        Args:
            db: Database session
            fix_issues: Whether to automatically fix found issues

        Returns:
            Dict with check results and any fixes applied
        """
        check_results = await self.verify_system_integrity(db, fix_inconsistencies=fix_issues)

        check_results["check_timestamp"] = datetime.utcnow().isoformat()
        check_results["auto_fix_enabled"] = fix_issues
        check_results["check_type"] = "automated_integrity_check"

        if not check_results["system_healthy"]:
            logger.warning(
                f"System integrity check found {len(check_results['issues_found'])} issues. "
                f"Auto-fix enabled: {fix_issues}"
            )

            issue_counts = {}
            for issue in check_results["issues_found"]:
                issue_type = issue["type"]
                issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1

            logger.warning(f"Issue breakdown: {issue_counts}")
        else:
            logger.info("System integrity check passed - no issues found")

        return check_results

    # ==================== 数据一致性验证 ====================

    async def validate_account_balance_consistency(
        self, account_type: Literal["user", "lawyer"], account_id: str, db: AsyncSession
    ) -> dict:
        """验证单个账户的余额一致性"""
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
                "discrepancy": None,
            }

        current_balance = account.balance

        result = await db.execute(
            select(sql_func.sum(PointTransaction.amount)).where(
                PointTransaction.account_type == account_type, PointTransaction.account_id == account_id
            )
        )
        transaction_sum = result.scalar() or 0

        earliest_transaction_result = await db.execute(
            select(PointTransaction.balance_before)
            .where(PointTransaction.account_type == account_type, PointTransaction.account_id == account_id)
            .order_by(PointTransaction.created_at.asc())
            .limit(1)
        )
        earliest_balance_before = earliest_transaction_result.scalar()

        if earliest_balance_before is not None:
            calculated_balance = earliest_balance_before + transaction_sum
        else:
            calculated_balance = current_balance

        is_consistent = current_balance == calculated_balance
        discrepancy = current_balance - calculated_balance if not is_consistent else 0

        return {
            "account_type": account_type,
            "account_id": account_id,
            "consistent": is_consistent,
            "current_balance": current_balance,
            "calculated_balance": calculated_balance,
            "discrepancy": discrepancy,
            "error": None,
        }

    async def validate_all_accounts_consistency(self, db: AsyncSession) -> dict:
        """验证所有账户的余额一致性"""
        inconsistent_accounts = []
        total_accounts_checked = 0
        total_discrepancy = 0

        user_accounts_result = await db.execute(select(UserPointAccount))
        user_accounts = user_accounts_result.scalars().all()

        for account in user_accounts:
            total_accounts_checked += 1
            validation_result = await self.validate_account_balance_consistency("user", account.user_id, db)
            if not validation_result["consistent"]:
                inconsistent_accounts.append(validation_result)
                total_discrepancy += abs(validation_result["discrepancy"])

        lawyer_accounts_result = await db.execute(select(LawyerPointAccount))
        lawyer_accounts = lawyer_accounts_result.scalars().all()

        for account in lawyer_accounts:
            total_accounts_checked += 1
            validation_result = await self.validate_account_balance_consistency("lawyer", account.lawyer_id, db)
            if not validation_result["consistent"]:
                inconsistent_accounts.append(validation_result)
                total_discrepancy += abs(validation_result["discrepancy"])

        return {
            "system_consistent": len(inconsistent_accounts) == 0,
            "total_accounts_checked": total_accounts_checked,
            "inconsistent_accounts_count": len(inconsistent_accounts),
            "total_discrepancy": total_discrepancy,
            "inconsistent_accounts": inconsistent_accounts,
        }

    async def repair_account_balance(
        self, account_type: Literal["user", "lawyer"], account_id: str, db: AsyncSession
    ) -> dict:
        """修复账户余额不一致问题"""
        validation_result = await self.validate_account_balance_consistency(account_type, account_id, db)

        if validation_result["consistent"]:
            return {
                "repaired": False,
                "message": "Account balance is already consistent",
                "old_balance": validation_result["current_balance"],
                "new_balance": validation_result["current_balance"],
            }

        if account_type == "user":
            account = await self.get_user_account(account_id, db, for_update=True)
        else:
            account = await self.get_lawyer_account(account_id, db, for_update=True)

        if not account:
            return {"repaired": False, "message": "Account not found", "old_balance": None, "new_balance": None}

        old_balance = account.balance
        correct_balance = validation_result["calculated_balance"]

        account.balance = correct_balance
        account.version += 1

        await db.flush()

        return {
            "repaired": True,
            "message": f"Balance repaired from {old_balance} to {correct_balance}",
            "old_balance": old_balance,
            "new_balance": correct_balance,
            "discrepancy_fixed": old_balance - correct_balance,
        }
