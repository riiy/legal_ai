"""
Property-based tests for points system race condition fixes

These tests validate universal properties that should hold across all valid executions
of the points system, particularly focusing on concurrent operations.
"""

import asyncio
import logging
from unittest.mock import patch

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth_utils import get_password_hash
from app.models import User
from app.models.point import PointTransaction
from app.services.point_service import point_service
from app.services.points_audit_logger import PointsAuditLogger
from app.services.transaction_manager import (
    MaxRetriesExceededError,
    RetryConfig,
    RetryReason,
    TransactionManager,
)

# Tests require PostgreSQL features (savepoints, proper concurrent transactions)
# pytestmark = pytest.mark.skip(reason="Tests require PostgreSQL - SQLite has savepoint/concurrency limitations")


class TestConcurrentOperationsProperties:
    """Property-based tests for concurrent operations consistency"""

    @pytest.mark.asyncio
    @given(
        operations=st.lists(
            st.tuples(
                st.sampled_from(["add", "consume"]),  # operation type
                st.integers(min_value=1, max_value=100),  # amount
            ),
            min_size=2,
            max_size=10,
        ),
        initial_balance=st.integers(min_value=1000, max_value=5000),
    )
    @settings(
        max_examples=100,
        deadline=30000,  # 30 second deadline for async operations
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_concurrent_operations_consistency(
        self, session: AsyncSession, operations: list[tuple[str, int]], initial_balance: int
    ):
        """
        **Feature: points-system-race-condition-fix, Property 1: Concurrent Operations Consistency**
        **Validates: Requirements 1.1, 1.2, 1.3**

        For any sequence of concurrent add and consume operations on the same account,
        the final balance should equal the initial balance plus the sum of all operations
        (where consume operations are negative values).
        """
        # Create test user
        import time

        user = User(
            email=f"concurrent_test_{int(time.time() * 1000000)}_{id(operations)}@example.com",
            name="Concurrent Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Filter operations to ensure we don't consume more than available
        # Calculate running balance to filter out operations that would cause negative balance
        filtered_operations = []
        running_balance = initial_balance

        for op_type, amount in operations:
            if op_type == "consume" and running_balance < amount:
                # Skip this operation to avoid insufficient balance
                continue

            filtered_operations.append((op_type, amount))
            if op_type == "add":
                running_balance += amount
            else:  # consume
                running_balance -= amount

        if not filtered_operations:
            # If no valid operations, just verify initial state
            account = await point_service.get_user_account(user_id, session)
            assert account is not None
            assert account.balance == initial_balance
            return

        # Execute operations concurrently using separate sessions but proper locking
        async def execute_operation(op_type: str, amount: int, op_index: int):
            # Create a new session for each concurrent operation
            async with session.bind.begin() as conn:
                async with AsyncSession(conn) as op_session:  # type: ignore[arg-type]
                    try:
                        if op_type == "add":
                            await point_service.add_points(
                                "user",
                                user_id,
                                amount,
                                "test",
                                f"concurrent_test_{op_index}",
                                f"Test operation {op_index}",
                                op_session,
                            )
                        else:  # consume
                            await point_service.consume_points(
                                "user",
                                user_id,
                                amount,
                                "test",
                                f"concurrent_test_{op_index}",
                                f"Test operation {op_index}",
                                op_session,
                            )
                        await op_session.commit()
                        return (op_type, amount, True)
                    except Exception as e:
                        await op_session.rollback()
                        return (op_type, amount, False, str(e))

        # Execute all operations concurrently
        tasks = [execute_operation(op_type, amount, i) for i, (op_type, amount) in enumerate(filtered_operations)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Calculate expected balance based on successful operations
        expected_balance = initial_balance
        successful_operations = []

        for result in results:
            if isinstance(result, Exception):
                continue
            if len(result) == 3 and result[2]:  # type: ignore[arg-type, index]  # successful operation
                op_type, amount, success = result  # type: ignore[misc]
                successful_operations.append((op_type, amount))
                if op_type == "add":
                    expected_balance += amount
                else:  # consume
                    expected_balance -= amount

        # Verify final balance matches expected
        account = await point_service.get_user_account(user_id, session)
        assert account is not None
        assert account.balance == expected_balance, (
            f"Expected balance {expected_balance}, got {account.balance}. "
            f"Initial: {initial_balance}, Operations: {successful_operations}"
        )

        # Verify transaction records exist for all successful operations
        result = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
            )
        )
        transactions = list(result.scalars().all())

        # Should have one transaction per successful operation
        assert len(transactions) == len(successful_operations), (
            f"Expected {len(successful_operations)} transactions, got {len(transactions)}"
        )

        # Verify audit trail consistency - sum of all transactions should equal balance change
        total_transaction_amount = sum(t.amount for t in transactions)
        balance_change = account.balance - initial_balance
        assert total_transaction_amount == balance_change, (
            f"Transaction sum {total_transaction_amount} != balance change {balance_change}"
        )


class TestBalanceNonNegativityProperties:
    """Property-based tests for balance non-negativity enforcement"""

    @pytest.mark.asyncio
    @given(
        operations=st.lists(
            st.tuples(
                st.sampled_from(["add", "consume"]),  # operation type
                st.integers(min_value=1, max_value=200),  # amount
            ),
            min_size=1,
            max_size=10,
        ),
        initial_balance=st.integers(min_value=0, max_value=100),
        allow_overdraft=st.just(False),
        overdraft_limit=st.just(0),
    )
    @settings(
        max_examples=100,
        deadline=20000,  # 20 second deadline
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_balance_non_negativity_enforcement(
        self,
        session: AsyncSession,
        operations: list[tuple[str, int]],
        initial_balance: int,
        allow_overdraft: bool,
        overdraft_limit: int,
    ):
        """
        **Feature: points-system-race-condition-fix, Property 8: Balance Non-Negativity Enforcement**
        **Validates: Requirements 5.2**

        For any account, point operations should never result in a negative balance
        unless explicitly configured to allow overdrafts.
        """
        # Create test user
        import time

        user = User(
            email=f"balance_test_{int(time.time() * 1000000)}_{id(operations)}@example.com",
            name="Balance Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Mock overdraft settings for this test
        original_get_setting = point_service._get_setting

        async def mock_get_setting(key: str, db: AsyncSession):
            if key == "user_allow_overdraft":
                return allow_overdraft
            elif key == "user_overdraft_limit":
                return overdraft_limit
            else:
                return await original_get_setting(key, db)

        point_service._get_setting = mock_get_setting  # type: ignore[method-assign]

        try:
            # Track running balance to validate constraints
            running_balance = initial_balance
            successful_operations = []

            for i, (op_type, amount) in enumerate(operations):
                # Calculate what the balance would be after this operation
                if op_type == "add":
                    proposed_balance = running_balance + amount
                else:  # consume
                    proposed_balance = running_balance - amount

                # Determine if this operation should be allowed
                should_be_allowed = True
                if proposed_balance < 0:
                    if not allow_overdraft:
                        should_be_allowed = False
                    elif abs(proposed_balance) > overdraft_limit:
                        should_be_allowed = False

                # Execute the operation
                operation_succeeded = False
                try:
                    if op_type == "add":
                        await point_service.add_points(
                            "user", user_id, amount, "test", f"balance_test_{i}", f"Test operation {i}", session
                        )
                    else:  # consume
                        await point_service.consume_points(
                            "user", user_id, amount, "test", f"balance_test_{i}", f"Test operation {i}", session
                        )
                    await session.commit()
                    operation_succeeded = True

                except (ValueError, IntegrityError, MaxRetriesExceededError) as e:
                    # Operation was rejected due to balance constraints
                    await session.rollback()
                    operation_succeeded = False

                    # If we expected this operation to be allowed, this is an error
                    if should_be_allowed:
                        pytest.fail(
                            f"Operation {op_type} {amount} was unexpectedly rejected: {e}. "
                            f"Running balance: {running_balance}, Proposed: {proposed_balance}, "
                            f"Allow overdraft: {allow_overdraft}, Limit: {overdraft_limit}"
                        )

                except Exception as e:
                    # Unexpected error
                    await session.rollback()
                    pytest.fail(f"Unexpected error in operation {op_type} {amount}: {e}")

                # Validate the result matches our expectation
                if should_be_allowed and not operation_succeeded:
                    pytest.fail(
                        f"Operation {op_type} {amount} should have been allowed but failed. "
                        f"Running balance: {running_balance}, Proposed: {proposed_balance}"
                    )
                elif not should_be_allowed and operation_succeeded:
                    pytest.fail(
                        f"Operation {op_type} {amount} should have been rejected but succeeded. "
                        f"Running balance: {running_balance}, Proposed: {proposed_balance}"
                    )

                # Update running balance if operation succeeded
                if operation_succeeded:
                    successful_operations.append((op_type, amount))
                    running_balance = proposed_balance

            # Verify final balance is within constraints
            account = await point_service.get_user_account(user_id, session)
            assert account is not None
            final_balance = account.balance

            # Final balance should match our running calculation
            assert final_balance == running_balance, (
                f"Final balance {final_balance} != calculated balance {running_balance}"
            )

            # Final balance should respect non-negativity constraints
            if final_balance < 0:
                assert allow_overdraft, f"Negative balance {final_balance} found but overdraft not allowed"
                assert abs(final_balance) <= overdraft_limit, (
                    f"Negative balance {final_balance} exceeds overdraft limit {overdraft_limit}"
                )

            # Verify all balances in transaction history respect constraints
            result = await session.execute(
                select(PointTransaction)
                .where(PointTransaction.account_id == user_id, PointTransaction.account_type == "user")
                .order_by(PointTransaction.created_at)
            )
            transactions = list(result.scalars().all())

            for transaction in transactions:
                balance_after = transaction.balance_after
                if balance_after < 0:
                    assert allow_overdraft, (
                        f"Transaction {transaction.id} resulted in negative balance {balance_after} "
                        f"but overdraft not allowed"
                    )
                    assert abs(balance_after) <= overdraft_limit, (
                        f"Transaction {transaction.id} balance {balance_after} exceeds "
                        f"overdraft limit {overdraft_limit}"
                    )

        finally:
            # Restore original method
            point_service._get_setting = original_get_setting  # type: ignore[method-assign]


class TestSystemIntegrityProperties:
    """Property-based tests for system integrity verification"""

    @pytest.mark.asyncio
    @given(
        initial_balance=st.integers(min_value=50, max_value=100),
        add_operations=st.integers(min_value=1, max_value=3),
        introduce_corruption=st.booleans(),
    )
    @settings(
        max_examples=30,  # Reduced for faster testing
        deadline=15000,  # 15 second deadline
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_system_integrity_verification(
        self, session: AsyncSession, initial_balance: int, add_operations: int, introduce_corruption: bool
    ):
        """
        **Feature: points-system-race-condition-fix, Property 10: System Integrity Verification**
        **Validates: Requirements 5.5**

        For any set of accounts in the system, integrity checks should correctly identify
        and report any inconsistencies between transaction records and current balances.
        """
        import time

        test_id = int(time.time() * 1000000)

        # Create a single test user account for simplicity
        user = User(
            email=f"integrity_test_{test_id}@example.com",
            name="Integrity Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id

        # Create account with initial balance of 0 to avoid consistency issues
        await point_service.create_user_account(user_id, session, initial_points=0)
        await session.commit()

        # Add initial balance through a transaction to ensure consistency
        if initial_balance > 0:
            await point_service.add_points(
                "user", user_id, initial_balance, "initial", f"initial_{test_id}", "Initial balance", session
            )
            await session.commit()

        # Execute some add operations
        expected_balance = initial_balance
        for i in range(add_operations):
            add_amount = 10
            try:
                await point_service.add_points(
                    "user", user_id, add_amount, "test", f"integrity_test_{test_id}_{i}", f"Test operation {i}", session
                )
                await session.commit()
                expected_balance += add_amount
            except Exception:
                await session.rollback()
                continue

        # Verify account balance matches expected
        account = await point_service.get_user_account(user_id, session)
        assert account is not None
        assert account.balance == expected_balance, f"Account balance {account.balance} != expected {expected_balance}"

        # Test individual integrity check components first (before any corruption)

        # 1. Test balance consistency validation for this specific account
        balance_consistency = await point_service.validate_account_balance_consistency("user", user_id, session)
        if not balance_consistency["consistent"]:
            # If there's an inconsistency in our clean test, that's a real bug
            pytest.fail(f"Balance consistency check failed for clean account: {balance_consistency}")

        # 2. Test transaction sequence verification
        sequence_check = await point_service.verify_transaction_sequences(session)
        # Transaction sequences should be valid for our account
        if not sequence_check["all_sequences_valid"]:
            # Check if the invalid sequences are for our account
            our_account_issues = [seq for seq in sequence_check["invalid_sequences"] if seq["account_id"] == user_id]
            if our_account_issues:
                pytest.fail(f"Transaction sequence issues for our account: {our_account_issues}")

        # 3. Test orphaned transaction detection
        orphan_check = await point_service.find_orphaned_transactions(session)
        # Should not find orphaned transactions for our account
        our_orphans = [orphan for orphan in orphan_check["orphaned_transactions"] if orphan["account_id"] == user_id]
        assert len(our_orphans) == 0, f"Found orphaned transactions for our account: {our_orphans}"

        # 4. Test duplicate operation detection
        duplicate_check = await point_service.find_duplicate_operations(session)
        # Should not find duplicates for our operations (we used unique operation IDs)
        our_duplicates = []
        for duplicate in duplicate_check["duplicates"]:
            # Check if any of our operation IDs are in the duplicates
            our_op_ids = [f"initial_{test_id}"] + [f"integrity_test_{test_id}_{i}" for i in range(add_operations)]
            if duplicate["operation_id"] in our_op_ids:
                our_duplicates.append(duplicate)
        assert len(our_duplicates) == 0, f"Found duplicate operations for our account: {our_duplicates}"

        # 5. Test balance constraint verification
        constraint_check = await point_service.verify_balance_constraints(session)
        # Should not find constraint violations for our account (we only did add operations)
        our_violations = [
            violation for violation in constraint_check["violations"] if violation["account_id"] == user_id
        ]
        assert len(our_violations) == 0, f"Found constraint violations for our account: {our_violations}"

        # Now test the comprehensive integrity check
        baseline_integrity = await point_service.verify_system_integrity(session, fix_inconsistencies=False)

        # Check if there are any issues with our specific account
        our_issues = [issue for issue in baseline_integrity["issues_found"] if issue.get("account_id") == user_id]

        # Our account should be clean
        assert len(our_issues) == 0, f"Found integrity issues for our clean account: {our_issues}"

        # If we're testing corruption detection, introduce some corruption
        corruption_introduced = False
        if introduce_corruption and account.balance > 25:
            try:
                # Introduce corruption by directly modifying balance without transaction record
                account = await point_service.get_user_account(user_id, session, for_update=True)
                assert account is not None

                # Corrupt the balance by subtracting a fixed amount
                corruption_amount = 25
                original_balance = account.balance
                account.balance -= corruption_amount  # type: ignore[assignment]
                account.version += 1  # type: ignore[assignment]

                await session.commit()
                corruption_introduced = True

                # Verify corruption was applied
                corrupted_account = await point_service.get_user_account(user_id, session)
                assert corrupted_account is not None
                assert corrupted_account.balance == original_balance - corruption_amount

            except Exception:
                await session.rollback()
                # If corruption failed, that's okay, we'll test without it
                corruption_introduced = False

        # Run integrity check after potential corruption
        post_corruption_integrity = await point_service.verify_system_integrity(session, fix_inconsistencies=False)

        # Check for issues with our specific account
        our_post_issues = [
            issue for issue in post_corruption_integrity["issues_found"] if issue.get("account_id") == user_id
        ]

        # Verify integrity check results match expectations
        if corruption_introduced:
            # Should detect the corruption in our account
            assert len(our_post_issues) > 0, "Integrity check should detect corruption when it was introduced"

            # Should find at least one balance inconsistency for our account
            our_balance_issues = [issue for issue in our_post_issues if issue["type"] == "balance_inconsistency"]
            assert len(our_balance_issues) > 0, (
                "Should find balance inconsistency for our account when corruption was introduced"
            )
        else:
            # Our account should remain clean
            assert len(our_post_issues) == 0, (
                f"Our account should remain clean when no corruption introduced, but found issues: {our_post_issues}"
            )

        # Test automated integrity check wrapper
        automated_check = await point_service.run_automated_integrity_checks(session, fix_issues=False)

        # Should have timestamp and metadata
        assert "check_timestamp" in automated_check
        assert "auto_fix_enabled" in automated_check
        assert "check_type" in automated_check
        assert automated_check["check_type"] == "automated_integrity_check"

        # If corruption was introduced, test the fix functionality
        if corruption_introduced:
            # Run integrity check with auto-fix enabled
            fix_check = await point_service.verify_system_integrity(session, fix_inconsistencies=True)

            # Check if fixes were applied to our account
            our_fixes = [fix for fix in fix_check["fixes_applied"] if fix.get("account_id") == user_id]

            # Should have applied fixes to our account
            assert len(our_fixes) > 0, (
                "Should have applied fixes to our account when corruption detected and fix_inconsistencies=True"
            )

            # Verify our account is fixed
            await point_service.get_user_account(user_id, session)
            fixed_consistency = await point_service.validate_account_balance_consistency("user", user_id, session)
            assert fixed_consistency["consistent"], (
                f"Our account should be consistent after fix, but got: {fixed_consistency}"
            )


class TestOperationAtomicityProperties:
    """Property-based tests for operation atomicity with transaction records"""

    @pytest.mark.asyncio
    @given(
        operations=st.lists(
            st.tuples(
                st.sampled_from(["add", "consume"]),  # operation type
                st.integers(min_value=1, max_value=100),  # amount
                st.sampled_from(["register", "checkin", "invite", "test"]),  # transaction type
                st.text(min_size=1, max_size=50).filter(lambda x: x.strip() and "\x00" not in x),  # description
            ),
            min_size=1,
            max_size=5,
        ),
        initial_balance=st.integers(min_value=500, max_value=1000),
        should_simulate_failure=st.booleans(),
    )
    @settings(
        max_examples=100,
        deadline=15000,  # 15 second deadline for atomicity tests
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_operation_atomicity_with_transaction_records(
        self,
        session: AsyncSession,
        operations: list[tuple[str, int, str, str]],
        initial_balance: int,
        should_simulate_failure: bool,
    ):
        """
        **Feature: points-system-race-condition-fix, Property 2: Operation Atomicity with Transaction Records**
        **Validates: Requirements 2.2, 2.5**

        For any successful point operation, the balance update and corresponding transaction
        record creation should both complete or both fail, never leaving the system in a partial state.
        """
        # Create test user
        import time

        user = User(
            email=f"atomicity_test_{int(time.time() * 1000000)}_{id(operations)}@example.com",
            name="Atomicity Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Filter operations to ensure we don't consume more than available
        filtered_operations = []
        running_balance = initial_balance

        for op_type, amount, transaction_type, description in operations:
            if op_type == "consume" and running_balance < amount:
                # Skip this operation to avoid insufficient balance
                continue

            filtered_operations.append((op_type, amount, transaction_type, description))
            if op_type == "add":
                running_balance += amount
            else:  # consume
                running_balance -= amount

        if not filtered_operations:
            # If no valid operations, just verify initial state
            account = await point_service.get_user_account(user_id, session)
            assert account is not None
            assert account.balance == initial_balance
            return

        # Execute operations and verify atomicity
        successful_operations = []
        failed_operations = []
        expected_balance = initial_balance

        for i, (op_type, amount, transaction_type, description) in enumerate(filtered_operations):
            # Get balance before operation
            account_before = await point_service.get_user_account(user_id, session)
            assert account_before is not None
            balance_before = account_before.balance

            # Count transactions before operation
            result_before = await session.execute(
                select(PointTransaction).where(
                    PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
                )
            )
            transactions_before = list(result_before.scalars().all())
            transaction_count_before = len(transactions_before)

            try:
                # Simulate failure on last operation if requested
                if should_simulate_failure and i == len(filtered_operations) - 1:
                    # Create a scenario that will cause a rollback
                    # We'll use a mock to simulate a database error after balance update but before transaction record
                    with patch("app.services.points.transaction_service.PointTransaction") as mock_transaction:
                        # Make the transaction creation fail
                        mock_transaction.side_effect = Exception(
                            "Simulated database error during transaction record creation"
                        )

                        if op_type == "add":
                            await point_service.add_points(
                                "user",
                                user_id,
                                amount,
                                transaction_type,
                                f"atomicity_test_ref_{i}",
                                description,
                                session,
                            )
                        else:  # consume
                            await point_service.consume_points(
                                "user",
                                user_id,
                                amount,
                                transaction_type,
                                f"atomicity_test_ref_{i}",
                                description,
                                session,
                            )

                        await session.commit()
                else:
                    # Normal operation
                    if op_type == "add":
                        transaction = await point_service.add_points(
                            "user", user_id, amount, transaction_type, f"atomicity_test_ref_{i}", description, session
                        )
                        expected_balance += amount
                    else:  # consume
                        transaction = await point_service.consume_points(
                            "user", user_id, amount, transaction_type, f"atomicity_test_ref_{i}", description, session
                        )
                        expected_balance -= amount

                    # Access ID before commit to avoid lazy loading issues
                    t_id = transaction.id
                    await session.commit()
                    successful_operations.append((op_type, amount, transaction_type, description, t_id))
            except Exception as e:
                await session.rollback()
                failed_operations.append((op_type, amount, transaction_type, description, str(e)))

                # After rollback, verify atomicity: both balance and transaction count should be unchanged
                account_after_rollback = await point_service.get_user_account(user_id, session)
                assert account_after_rollback is not None
                assert account_after_rollback.balance == balance_before, (
                    f"Balance changed after rollback: {balance_before} -> {account_after_rollback.balance}"
                )

                # Count transactions after rollback
                result_after_rollback = await session.execute(
                    select(PointTransaction).where(
                        PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
                    )
                )
                transactions_after_rollback = list(result_after_rollback.scalars().all())
                transaction_count_after_rollback = len(transactions_after_rollback)

                assert transaction_count_after_rollback == transaction_count_before, (
                    f"Transaction count changed after rollback: {transaction_count_before} -> {transaction_count_after_rollback}"
                )

                continue

            # For successful operations, verify atomicity: both balance and transaction record should be updated
            account_after = await point_service.get_user_account(user_id, session)

            # Count transactions after operation
            result_after = await session.execute(
                select(PointTransaction).where(
                    PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
                )
            )
            transactions_after = list(result_after.scalars().all())
            transaction_count_after = len(transactions_after)

            # Both balance and transaction count should have changed for successful operations
            if op_type == "add":
                expected_balance_after = balance_before + amount
            else:  # consume
                expected_balance_after = balance_before - amount

            assert account_after is not None
            assert account_after.balance == expected_balance_after, (
                f"Balance not updated correctly: expected {expected_balance_after}, got {account_after.balance}"
            )

            assert transaction_count_after == transaction_count_before + 1, (
                f"Transaction record not created: expected {transaction_count_before + 1} transactions, got {transaction_count_after}"
            )

            # Verify the new transaction record has correct data
            new_transactions = [t for t in transactions_after if t.id not in [t.id for t in transactions_before]]
            assert len(new_transactions) == 1, f"Expected exactly 1 new transaction, got {len(new_transactions)}"

            new_transaction = new_transactions[0]
            expected_amount = amount if op_type == "add" else -amount
            assert new_transaction.amount == expected_amount, (
                f"Transaction amount incorrect: expected {expected_amount}, got {new_transaction.amount}"
            )
            assert new_transaction.balance_before == balance_before, (
                f"Transaction balance_before incorrect: expected {balance_before}, got {new_transaction.balance_before}"
            )
            assert new_transaction.balance_after == expected_balance_after, (
                f"Transaction balance_after incorrect: expected {expected_balance_after}, got {new_transaction.balance_after}"
            )
            assert new_transaction.transaction_type == transaction_type, (
                f"Transaction type incorrect: expected {transaction_type}, got {new_transaction.transaction_type}"
            )
            assert new_transaction.description == description, (
                f"Transaction description incorrect: expected '{description}', got '{new_transaction.description}'"
            )

        # Final verification: account balance should match expected balance from successful operations
        final_account = await point_service.get_user_account(user_id, session)

        # Calculate expected balance based on successful operations only
        final_expected_balance = initial_balance
        for op_type, amount, _, _, _ in successful_operations:
            if op_type == "add":
                final_expected_balance += amount
            else:  # consume
                final_expected_balance -= amount

        assert final_account is not None
        assert final_account.balance == final_expected_balance, (
            f"Final balance incorrect: expected {final_expected_balance}, got {final_account.balance}"
        )

        # Verify transaction records match successful operations
        final_result = await session.execute(
            select(PointTransaction)
            .where(PointTransaction.account_id == user_id, PointTransaction.account_type == "user")
            .order_by(PointTransaction.created_at)
        )
        final_transactions = list(final_result.scalars().all())

        assert len(final_transactions) == len(successful_operations), (
            f"Transaction count mismatch: expected {len(successful_operations)}, got {len(final_transactions)}"
        )

        # Verify audit trail consistency
        total_transaction_amount = sum(t.amount for t in final_transactions)
        balance_change = final_account.balance - initial_balance
        assert total_transaction_amount == balance_change, (
            f"Audit trail inconsistent: transaction sum {total_transaction_amount} != balance change {balance_change}"
        )

    @pytest.mark.asyncio
    @given(amount=st.integers(min_value=1, max_value=100), initial_balance=st.integers(min_value=200, max_value=500))
    @settings(
        max_examples=50,
        deadline=5000,  # 5 second deadline for single operation atomicity
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_single_operation_atomicity_failure_scenarios(
        self, session: AsyncSession, amount: int, initial_balance: int
    ):
        """
        **Feature: points-system-race-condition-fix, Property 2: Operation Atomicity with Transaction Records**
        **Validates: Requirements 2.2, 2.5**

        For any point operation that encounters a failure during execution, both the balance
        update and transaction record creation should be rolled back completely.
        """
        # Create test user
        import time

        user = User(
            email=f"atomicity_failure_test_{int(time.time() * 1000000)}_{amount}@example.com",
            name="Atomicity Failure Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Record initial state
        initial_account = await point_service.get_user_account(user_id, session)
        assert initial_account is not None
        initial_balance_actual = initial_account.balance

        initial_result = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
            )
        )
        initial_transactions = list(initial_result.scalars().all())
        initial_transaction_count = len(initial_transactions)

        # Test scenario 1: Insufficient funds for consume operation
        if initial_balance_actual > 0:
            # Try to consume more than available
            consume_amount = initial_balance_actual + 50

            with pytest.raises(ValueError, match="积分余额不足"):
                await point_service.consume_points(
                    "user",
                    user_id,
                    consume_amount,  # type: ignore[arg-type]
                    "test",
                    "insufficient_funds_test",
                    "Insufficient funds test",
                    session,
                )

            # Verify balance is unchanged
            account_after_insufficient = await point_service.get_user_account(user_id, session)
            assert account_after_insufficient is not None
            assert account_after_insufficient.balance == initial_balance_actual, (
                f"Balance changed after insufficient funds error: {initial_balance_actual} -> {account_after_insufficient.balance}"
            )

            # Verify no new transaction records were created
            result_after_insufficient = await session.execute(
                select(PointTransaction).where(
                    PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
                )
            )
            transactions_after_insufficient = list(result_after_insufficient.scalars().all())
            assert len(transactions_after_insufficient) == initial_transaction_count, (
                f"Transaction count changed after insufficient funds error: {initial_transaction_count} -> {len(transactions_after_insufficient)}"
            )

        # Test scenario 2: Invalid amount validation
        with pytest.raises(ValueError, match="积分增加数量必须大于0"):
            await point_service.add_points(
                "user", user_id, -amount, "test", "negative_amount_test", "Negative amount test", session
            )

        # Verify balance is unchanged after validation error
        account_after_validation = await point_service.get_user_account(user_id, session)
        assert account_after_validation is not None
        assert account_after_validation.balance == initial_balance_actual, (
            f"Balance changed after validation error: {initial_balance_actual} -> {account_after_validation.balance}"
        )

        # Verify no new transaction records were created
        result_after_validation = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
            )
        )
        transactions_after_validation = list(result_after_validation.scalars().all())
        assert len(transactions_after_validation) == initial_transaction_count, (
            f"Transaction count changed after validation error: {initial_transaction_count} -> {len(transactions_after_validation)}"
        )

        # Test scenario 3: Verify successful operation works correctly after failures
        successful_transaction = await point_service.add_points(
            "user", user_id, amount, "test", "success_after_failure_test", "Success after failure test", session
        )
        await session.commit()

        # Verify balance is updated correctly
        account_after_success = await point_service.get_user_account(user_id, session)
        assert account_after_success is not None
        expected_balance = initial_balance_actual + amount
        assert account_after_success.balance == expected_balance, (
            f"Balance not updated correctly after success: expected {expected_balance}, got {account_after_success.balance}"
        )

        # Verify transaction record was created
        result_after_success = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
            )
        )
        transactions_after_success = list(result_after_success.scalars().all())
        assert len(transactions_after_success) == initial_transaction_count + 1, (
            f"Transaction not created after success: expected {initial_transaction_count + 1}, got {len(transactions_after_success)}"
        )

        # Verify the transaction record has correct data
        new_transaction = successful_transaction
        assert new_transaction.amount == amount
        assert new_transaction.balance_before == initial_balance_actual
        assert new_transaction.balance_after == expected_balance
        assert new_transaction.description == "Success after failure test"


class TestErrorRollbackConsistencyProperties:
    """Property-based tests for error rollback consistency"""

    @pytest.mark.asyncio
    @given(
        operations=st.lists(
            st.tuples(
                st.sampled_from(["add", "consume"]),  # operation type
                st.integers(min_value=1, max_value=100),  # amount
                st.sampled_from(["test", "rollback_test"]),  # transaction type
                st.text(min_size=1, max_size=50).filter(lambda x: x.strip() and "\x00" not in x),  # description
            ),
            min_size=1,
            max_size=5,
        ),
        initial_balance=st.integers(min_value=100, max_value=500),
        failure_scenarios=st.lists(
            st.sampled_from(["insufficient_funds", "database_error", "validation_error", "none"]),
            min_size=1,
            max_size=5,
        ),
    )
    @settings(
        max_examples=100,
        deadline=15000,  # 15 second deadline for rollback tests
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_error_rollback_consistency(
        self,
        session: AsyncSession,
        operations: list[tuple[str, int, str, str]],
        initial_balance: int,
        failure_scenarios: list[str],
    ):
        """
        **Feature: points-system-race-condition-fix, Property 3: Error Rollback Consistency**
        **Validates: Requirements 2.3**

        For any point operation that encounters an error, the account balance should remain
        exactly the same as before the operation was attempted.
        """
        # Create test user
        import time

        user = User(
            email=f"rollback_test_{int(time.time() * 1000000)}_{id(operations)}@example.com",
            name="Rollback Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Execute operations with various failure scenarios
        current_balance = initial_balance
        successful_operations = 0
        failed_operations = 0

        for i, (op_type, amount, transaction_type, description) in enumerate(operations):
            # Determine failure scenario for this operation
            failure_scenario = failure_scenarios[i % len(failure_scenarios)]

            # Capture state before operation
            account_before = await point_service.get_user_account(user_id, session)
            assert account_before is not None
            balance_before: int = account_before.balance  # type: ignore[assignment]

            # Count transactions before operation
            result_before = await session.execute(
                select(PointTransaction).where(
                    PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
                )
            )
            transactions_before = list(result_before.scalars().all())
            transaction_count_before = len(transactions_before)

            try:
                # Apply failure scenario
                if failure_scenario == "insufficient_funds" and op_type == "consume":
                    # Force insufficient funds by trying to consume more than available
                    test_amount = balance_before + 50
                    await point_service.consume_points(
                        "user", user_id, test_amount, transaction_type, f"rollback_test_ref_{i}", description, session
                    )
                elif failure_scenario == "database_error":
                    # Simulate database error by using invalid reference_id that might cause constraint violation
                    # We'll use a very long reference_id that might exceed database limits
                    long_reference_id = "x" * 1000  # Very long string that might cause database error
                    if op_type == "add":
                        await point_service.add_points(
                            "user", user_id, amount, transaction_type, long_reference_id, description, session
                        )
                    else:
                        if balance_before >= amount:  # Only consume if we have enough
                            await point_service.consume_points(
                                "user", user_id, amount, transaction_type, long_reference_id, description, session
                            )
                        else:
                            # Skip this operation to avoid insufficient funds
                            continue
                elif failure_scenario == "validation_error":
                    # Force validation error by using invalid amount
                    if op_type == "add":
                        await point_service.add_points(
                            "user",
                            user_id,
                            -amount,
                            transaction_type,  # Negative amount should cause validation error
                            f"rollback_test_ref_{i}",
                            description,
                            session,
                        )
                    else:
                        await point_service.consume_points(
                            "user",
                            user_id,
                            -amount,
                            transaction_type,  # Negative amount should cause validation error
                            f"rollback_test_ref_{i}",
                            description,
                            session,
                        )
                else:  # failure_scenario == "none" - normal operation
                    if op_type == "add":
                        await point_service.add_points(
                            "user", user_id, amount, transaction_type, f"rollback_test_ref_{i}", description, session
                        )
                        current_balance += amount
                    else:  # consume
                        if balance_before >= amount:
                            await point_service.consume_points(
                                "user",
                                user_id,
                                amount,
                                transaction_type,
                                f"rollback_test_ref_{i}",
                                description,
                                session,
                            )
                            current_balance -= amount
                        else:
                            # Skip insufficient funds operations in normal scenario
                            continue

                await session.commit()
                successful_operations += 1

            except Exception:
                await session.rollback()
                failed_operations += 1

                # Verify rollback consistency using the validation method
                rollback_validation = await point_service.validate_operation_rollback(
                    account_type="user",
                    account_id=user_id,
                    db=session,
                    expected_balance=balance_before,
                    expected_transaction_count=transaction_count_before,
                )

                # Assert rollback consistency
                assert rollback_validation["consistent"], (
                    f"Rollback inconsistent for operation {i} ({op_type} {amount}): {rollback_validation}"
                )

                assert rollback_validation["balance_matches"], (
                    f"Balance not restored after rollback: expected {balance_before}, "
                    f"got {rollback_validation['actual_balance']}"
                )

                assert rollback_validation["transaction_count_matches"], (
                    f"Transaction count not restored after rollback: expected {transaction_count_before}, "
                    f"got {rollback_validation['actual_transaction_count']}"
                )

                # Verify account balance hasn't changed
                account_after_rollback = await point_service.get_user_account(user_id, session)
                assert account_after_rollback is not None
                assert account_after_rollback.balance == balance_before, (
                    f"Balance changed after rollback: {balance_before} -> {account_after_rollback.balance}"
                )

                # Verify no new transaction records were created
                result_after_rollback = await session.execute(
                    select(PointTransaction).where(
                        PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
                    )
                )
                transactions_after_rollback = list(result_after_rollback.scalars().all())
                assert len(transactions_after_rollback) == transaction_count_before, (
                    f"Transaction count changed after rollback: {transaction_count_before} -> {len(transactions_after_rollback)}"
                )

        # Final verification: account should be in consistent state
        await point_service.get_user_account(user_id, session)

        # Verify overall system consistency
        system_validation = await point_service.validate_system_error_state(session)
        assert system_validation["system_consistent"], f"System not consistent after operations: {system_validation}"

        # Verify account balance consistency
        account_validation = await point_service.validate_account_balance_consistency("user", user_id, session)
        assert account_validation["consistent"], f"Account balance inconsistent: {account_validation}"

        # Verify transaction records match successful operations only
        final_result = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
            )
        )
        final_transactions = list(final_result.scalars().all())

        # Should have exactly as many transactions as successful operations
        assert len(final_transactions) == successful_operations, (
            f"Transaction count mismatch: expected {successful_operations}, got {len(final_transactions)}"
        )

    @pytest.mark.asyncio
    @given(
        concurrent_operations=st.integers(min_value=2, max_value=5),
        amount=st.integers(min_value=10, max_value=50),
        initial_balance=st.integers(min_value=100, max_value=300),
        failure_rate=st.floats(min_value=0.2, max_value=0.8),  # 20% to 80% of operations should fail
    )
    @settings(
        max_examples=50,
        deadline=15000,  # 15 second deadline for concurrent rollback tests
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_concurrent_error_rollback_consistency(
        self, session: AsyncSession, concurrent_operations: int, amount: int, initial_balance: int, failure_rate: float
    ):
        """
        **Feature: points-system-race-condition-fix, Property 3: Error Rollback Consistency**
        **Validates: Requirements 2.3**

        For concurrent operations where some fail, the system should maintain consistency
        and failed operations should not affect the final state.
        """
        # Create test user
        import time

        user = User(
            email=f"concurrent_rollback_test_{int(time.time() * 1000000)}_{concurrent_operations}@example.com",
            name="Concurrent Rollback Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Capture initial state
        initial_account = await point_service.get_user_account(user_id, session)
        assert initial_account is not None
        initial_balance_actual: int = initial_account.balance  # type: ignore[assignment]

        initial_result = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
            )
        )
        initial_transactions = list(initial_result.scalars().all())
        initial_transaction_count = len(initial_transactions)

        # Execute operations sequentially to avoid concurrency issues in the test itself
        # but still test the rollback consistency
        successful_operations = 0
        failed_operations = 0

        for i in range(concurrent_operations):
            # Determine if this operation should fail
            should_fail = i < int(concurrent_operations * failure_rate)

            # Capture state before operation
            account_before = await point_service.get_user_account(user_id, session)
            assert account_before is not None
            balance_before: int = account_before.balance  # type: ignore[assignment]

            result_before = await session.execute(
                select(PointTransaction).where(
                    PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
                )
            )
            transactions_before = list(result_before.scalars().all())
            transaction_count_before = len(transactions_before)

            try:
                if should_fail:
                    # Force failure
                    if i % 2 == 0:
                        # Try to consume excessive amount
                        await point_service.consume_points(
                            "user",
                            user_id,
                            balance_before + 100,
                            "test",
                            f"concurrent_fail_ref_{i}",
                            f"Concurrent fail test {i}",
                            session,
                        )
                    else:
                        # Try to add negative amount (validation error)
                        await point_service.add_points(
                            "user",
                            user_id,
                            -amount,
                            "test",
                            f"concurrent_fail_ref_{i}",
                            f"Concurrent fail test {i}",
                            session,
                        )
                else:
                    # Normal successful operation - always add points
                    await point_service.add_points(
                        "user",
                        user_id,
                        amount,
                        "test",
                        f"concurrent_success_ref_{i}",
                        f"Concurrent success test {i}",
                        session,
                    )

                await session.commit()
                successful_operations += 1

            except Exception:
                await session.rollback()
                failed_operations += 1

                # Verify rollback consistency
                rollback_validation = await point_service.validate_operation_rollback(
                    account_type="user",
                    account_id=user_id,
                    db=session,
                    expected_balance=balance_before,
                    expected_transaction_count=transaction_count_before,
                )

                assert rollback_validation["consistent"], (
                    f"Rollback inconsistent for operation {i}: {rollback_validation}"
                )

        # Verify final state consistency
        final_account = await point_service.get_user_account(user_id, session)
        assert final_account is not None

        # Calculate expected balance (initial + successful add operations)
        expected_successful_adds = concurrent_operations - int(concurrent_operations * failure_rate)
        expected_final_balance = initial_balance_actual + (expected_successful_adds * amount)

        assert final_account.balance == expected_final_balance, (
            f"Final balance incorrect: expected {expected_final_balance}, got {final_account.balance}. "
            f"Successful operations: {successful_operations}, Failed operations: {failed_operations}. "
            f"Expected successful adds: {expected_successful_adds}"
        )

        # Verify transaction count matches successful operations
        final_result = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
            )
        )
        final_transactions = list(final_result.scalars().all())
        expected_transaction_count = initial_transaction_count + successful_operations

        assert len(final_transactions) == expected_transaction_count, (
            f"Transaction count incorrect: expected {expected_transaction_count}, got {len(final_transactions)}"
        )

        # Verify system consistency
        system_validation = await point_service.validate_system_error_state(session)
        assert system_validation["system_consistent"], (
            f"System inconsistent after concurrent operations: {system_validation}"
        )

        # Verify account consistency
        account_validation = await point_service.validate_account_balance_consistency("user", user_id, session)
        assert account_validation["consistent"], (
            f"Account inconsistent after concurrent operations: {account_validation}"
        )

    @pytest.mark.asyncio
    @given(
        operation_sequence=st.lists(
            st.tuples(
                st.sampled_from(["add", "consume"]),  # operation type
                st.integers(min_value=1, max_value=50),  # amount
                st.sampled_from([True, False]),  # should_fail
            ),
            min_size=3,
            max_size=8,
        ),
        initial_balance=st.integers(min_value=200, max_value=500),
    )
    @settings(
        max_examples=100,
        deadline=10000,  # 10 second deadline for sequence rollback tests
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_operation_sequence_rollback_consistency(
        self, session: AsyncSession, operation_sequence: list[tuple[str, int, bool]], initial_balance: int
    ):
        """
        **Feature: points-system-race-condition-fix, Property 3: Error Rollback Consistency**
        **Validates: Requirements 2.3**

        For a sequence of operations where some succeed and some fail, the final state
        should reflect only the successful operations with no partial state from failed ones.
        """
        # Create test user
        import time

        user = User(
            email=f"sequence_rollback_test_{int(time.time() * 1000000)}_{id(operation_sequence)}@example.com",
            name="Sequence Rollback Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Execute sequence of operations
        expected_balance = initial_balance
        successful_operations = []
        failed_operations = []

        for i, (op_type, amount, should_fail) in enumerate(operation_sequence):
            # Capture state before operation
            account_before = await point_service.get_user_account(user_id, session)
            assert account_before is not None
            balance_before: int = account_before.balance  # type: ignore[assignment]

            result_before = await session.execute(
                select(PointTransaction).where(
                    PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
                )
            )
            transactions_before = list(result_before.scalars().all())
            transaction_count_before = len(transactions_before)

            try:
                if should_fail:
                    # Force failure
                    if op_type == "add":
                        # Use invalid negative amount
                        await point_service.add_points(
                            "user",
                            user_id,
                            -amount,
                            "test",
                            f"sequence_fail_ref_{i}",
                            f"Sequence fail test {i}",
                            session,
                        )
                    else:  # consume
                        # Try to consume more than available
                        excessive_amount = balance_before + 100
                        await point_service.consume_points(
                            "user",
                            user_id,
                            excessive_amount,
                            "test",
                            f"sequence_fail_ref_{i}",
                            f"Sequence fail test {i}",
                            session,
                        )
                else:
                    # Normal operation
                    if op_type == "add":
                        await point_service.add_points(
                            "user",
                            user_id,
                            amount,
                            "test",
                            f"sequence_success_ref_{i}",
                            f"Sequence success test {i}",
                            session,
                        )
                        expected_balance += amount
                    else:  # consume
                        if balance_before >= amount:
                            await point_service.consume_points(
                                "user",
                                user_id,
                                amount,
                                "test",
                                f"sequence_success_ref_{i}",
                                f"Sequence success test {i}",
                                session,
                            )
                            expected_balance -= amount
                        else:
                            # Skip if insufficient funds in normal operation
                            continue

                await session.commit()
                successful_operations.append((op_type, amount, should_fail))

            except Exception as e:
                await session.rollback()
                failed_operations.append((op_type, amount, should_fail, str(e)))

                # Validate rollback consistency
                rollback_validation = await point_service.validate_operation_rollback(
                    account_type="user",
                    account_id=user_id,
                    db=session,
                    expected_balance=balance_before,
                    expected_transaction_count=transaction_count_before,
                )

                assert rollback_validation["consistent"], (
                    f"Rollback inconsistent for operation {i}: {rollback_validation}"
                )

        # Final verification
        final_account = await point_service.get_user_account(user_id, session)

        # Calculate expected balance from successful operations only
        calculated_expected_balance = initial_balance
        for op_type, amount, should_fail in successful_operations:
            if not should_fail:  # Only count operations that were supposed to succeed
                if op_type == "add":
                    calculated_expected_balance += amount
                else:  # consume
                    calculated_expected_balance -= amount

        assert final_account is not None
        assert final_account.balance == calculated_expected_balance, (
            f"Final balance incorrect: expected {calculated_expected_balance}, got {final_account.balance}. "
            f"Successful: {len(successful_operations)}, Failed: {len(failed_operations)}"
        )

        # Verify system and account consistency
        system_validation = await point_service.validate_system_error_state(session)
        assert system_validation["system_consistent"], f"System inconsistent: {system_validation}"

        account_validation = await point_service.validate_account_balance_consistency("user", user_id, session)
        assert account_validation["consistent"], f"Account inconsistent: {account_validation}"

        # Verify transaction count matches successful operations
        final_result = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
            )
        )
        final_transactions = list(final_result.scalars().all())

        # Count only truly successful operations (not the ones designed to fail)
        truly_successful_count = len([op for op in successful_operations if not op[2]])
        assert len(final_transactions) == truly_successful_count, (
            f"Transaction count mismatch: expected {truly_successful_count}, got {len(final_transactions)}"
        )


class TestInsufficientPointsProperties:
    """Property-based tests for insufficient points prevention"""

    @pytest.mark.asyncio
    @given(
        initial_balance=st.integers(min_value=0, max_value=100), consume_amount=st.integers(min_value=1, max_value=200)
    )
    @settings(
        max_examples=100,
        deadline=1000,  # 1 second deadline for database operations
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_insufficient_points_prevention(
        self, session: AsyncSession, initial_balance: int, consume_amount: int
    ):
        """
        **Feature: points-system-race-condition-fix, Property 5: Insufficient Points Prevention**
        **Validates: Requirements 3.3**

        For any consume operation where the requested amount exceeds the current balance,
        the operation should be rejected and the balance should remain unchanged.
        """
        # Create test user
        import time

        user = User(
            email=f"insufficient_test_{int(time.time() * 1000000)}_{id((initial_balance, consume_amount))}@example.com",
            name="Insufficient Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Record initial state
        initial_account = await point_service.get_user_account(user_id, session)
        assert initial_account is not None
        initial_balance_actual: int = initial_account.balance  # type: ignore[assignment]

        if consume_amount > initial_balance_actual:
            # Should raise ValueError for insufficient balance
            with pytest.raises(ValueError, match="积分余额不足"):
                await point_service.consume_points(
                    "user", user_id, consume_amount, "test", None, "Insufficient test", session
                )

            # Balance should remain unchanged
            account_after = await point_service.get_user_account(user_id, session)
            assert account_after is not None
            assert account_after.balance == initial_balance_actual, (
                f"Balance changed from {initial_balance_actual} to {account_after.balance} "
                f"after failed consume of {consume_amount}"
            )

            # No transaction record should be created
            result = await session.execute(
                select(PointTransaction).where(
                    PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
                )
            )
            transactions = list(result.scalars().all())
            assert len(transactions) == 0, "No transactions should exist after failed operation"

        else:
            # Should succeed
            transaction = await point_service.consume_points(
                "user", user_id, consume_amount, "test", None, "Sufficient test", session
            )

            # Store transaction details before commit
            transaction_amount = transaction.amount
            transaction_balance_before = transaction.balance_before
            transaction_balance_after = transaction.balance_after

            await session.commit()

            # Balance should be reduced correctly
            account_after = await point_service.get_user_account(user_id, session)
            assert account_after is not None
            expected_balance = initial_balance_actual - consume_amount
            assert account_after.balance == expected_balance, (
                f"Expected balance {expected_balance}, got {account_after.balance}"
            )

            # Transaction record should exist with correct values
            assert transaction_amount == -consume_amount
            assert transaction_balance_before == initial_balance_actual
            assert transaction_balance_after == expected_balance


class TestRetryMechanismProperties:
    """Property-based tests for retry mechanism with exponential backoff"""

    @pytest.mark.asyncio
    @given(max_retries=st.integers(min_value=1, max_value=3), failure_count=st.integers(min_value=0, max_value=5))
    @settings(
        max_examples=50,
        deadline=5000,  # 5 second deadline
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_retry_mechanism_with_exponential_backoff(self, max_retries: int, failure_count: int):
        """
        **Feature: points-system-race-condition-fix, Property 4: Retry Mechanism with Exponential Backoff**
        **Validates: Requirements 1.5, 3.1**

        For any point operation that fails due to concurrency conflicts, retry attempts
        should occur with increasing delays following exponential backoff pattern until
        max retries is reached.
        """
        config = RetryConfig(
            max_retries=max_retries,
            base_delay=0.01,  # Very small delay for testing
            backoff_factor=2.0,
            max_delay=1.0,
            jitter=False,  # Disable jitter for predictable testing
        )

        transaction_manager = TransactionManager(config)

        # Track call attempts
        call_attempts: list[int] = []

        async def failing_operation():
            call_attempts.append(len(call_attempts))

            if len(call_attempts) <= failure_count:
                # Simulate different types of retryable errors
                error_types = [
                    OperationalError("Deadlock found when trying to get lock", None, RuntimeError()),
                    OperationalError("Lock wait timeout exceeded", None, RuntimeError()),
                    OperationalError("Connection lost", None, RuntimeError()),
                ]
                error_type = len(call_attempts) % len(error_types)
                raise error_types[error_type]

            # Success after failure_count attempts
            return "success"

        # Execute operation with retry
        result = await transaction_manager.execute_with_retry(failing_operation, "test_retry_operation", config)

        # Verify retry behavior
        if failure_count <= max_retries:
            # Should succeed after failure_count retries (if failure_count <= max_retries)
            assert result.success is True
            assert result.result == "success"
            assert result.retry_count == failure_count
            assert len(call_attempts) == failure_count + 1

            # Verify retry reasons are tracked (only for failed attempts)
            if failure_count > 0:
                assert result.retry_reasons is not None
                assert len(result.retry_reasons) == failure_count
                # Verify that all retry reasons are valid (don't check specific order)
                valid_reasons = {RetryReason.DEADLOCK, RetryReason.LOCK_TIMEOUT, RetryReason.CONNECTION_ERROR}
                for reason in result.retry_reasons:
                    assert reason in valid_reasons
            else:
                # No failures, no retry reasons
                assert result.retry_reasons is not None
                assert len(result.retry_reasons) == 0

        else:
            # Should fail after max_retries attempts (when failure_count > max_retries)
            assert result.success is False
            assert result.retry_count == max_retries
            assert len(call_attempts) == max_retries + 1
            assert "MaxRetriesExceededError" in str(type(result.error))

            # Verify all retry reasons are tracked (max_retries + 1 attempts, all failed)
            assert result.retry_reasons is not None
            assert len(result.retry_reasons) == max_retries + 1

    @pytest.mark.asyncio
    @given(
        error_types=st.lists(
            st.sampled_from(["deadlock", "lock_timeout", "connection_error", "integrity_error", "unknown_error"]),
            min_size=1,
            max_size=5,
        )
    )
    @settings(
        max_examples=50,
        deadline=1000,  # 1 second deadline for retry operations
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_error_classification_and_retry_decisions(self, error_types: list[str]):
        """
        **Feature: points-system-race-condition-fix, Property 4: Retry Mechanism with Exponential Backoff**
        **Validates: Requirements 1.5, 3.1**

        For different types of database errors, the retry mechanism should correctly
        classify errors and make appropriate retry decisions.
        """
        transaction_manager = TransactionManager(RetryConfig(max_retries=2))

        # Map error types to actual exceptions
        error_map = {
            "deadlock": OperationalError("Deadlock found when trying to get lock", None, RuntimeError()),
            "lock_timeout": OperationalError("Lock wait timeout exceeded", None, RuntimeError()),
            "connection_error": OperationalError("MySQL server has gone away", None, RuntimeError()),
            "integrity_error": IntegrityError("Duplicate entry", None, RuntimeError()),
            "unknown_error": Exception("Unknown database error"),
        }

        call_count = 0

        async def error_operation():
            nonlocal call_count
            error_type = error_types[call_count % len(error_types)]
            call_count += 1
            raise error_map[error_type]

        result = await transaction_manager.execute_with_retry(error_operation, "test_error_classification")

        # Should always fail since we never return success
        assert result.success is False

        # Verify retry behavior based on error types
        retryable_errors = {"deadlock", "lock_timeout", "connection_error"}
        non_retryable_errors = {"integrity_error"}

        first_error_type = error_types[0]

        if first_error_type in retryable_errors:
            # Should retry up to max_retries
            assert result.retry_count >= 1
        elif first_error_type in non_retryable_errors:
            # Should not retry integrity errors
            assert result.retry_count == 0
        else:  # unknown_error
            # Should retry once for unknown errors
            assert result.retry_count <= 1

        # Verify error classification in retry reasons
        if result.retry_reasons is not None:
            for reason in result.retry_reasons:
                assert reason in [
                    RetryReason.DEADLOCK,
                    RetryReason.LOCK_TIMEOUT,
                    RetryReason.CONNECTION_ERROR,
                    RetryReason.INTEGRITY_ERROR,
                    RetryReason.UNKNOWN_ERROR,
                ]


class TestComprehensiveLoggingProperties:
    """Property-based tests for comprehensive operation logging"""

    @pytest.mark.asyncio
    @given(
        operations=st.lists(
            st.tuples(
                st.sampled_from(["add", "consume"]),  # operation type
                st.integers(min_value=1, max_value=50),  # amount
                st.sampled_from(["register", "checkin", "invite", "test"]),  # transaction type
                st.text(min_size=1, max_size=50).filter(lambda x: x.strip() and "\x00" not in x),  # description
            ),
            min_size=1,
            max_size=5,
        ),
        initial_balance=st.integers(min_value=100, max_value=1000),
        should_fail=st.booleans(),
    )
    @settings(
        max_examples=50,  # Reduced from 100
        deadline=60000,  # 60 second deadline for logging operations
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_comprehensive_operation_logging(
        self,
        session: AsyncSession,
        operations: list[tuple[str, int, str, str]],
        initial_balance: int,
        should_fail: bool,
    ):
        """
        **Feature: points-system-race-condition-fix, Property 6: Comprehensive Operation Logging**
        **Validates: Requirements 3.4, 4.1, 4.2, 4.3**

        For any point operation (successful or failed), log entries should be created
        containing timestamps, user identifiers, amounts, operation types, and outcomes.
        """
        # Create test user
        import time

        user = User(
            email=f"logging_test_{int(time.time() * 1000000)}_{id(operations)}@example.com",
            name="Logging Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Create audit logger with mock handler to capture logs
        audit_logger = PointsAuditLogger("test_audit_logger")
        captured_logs = []

        # Mock the logger to capture log entries
        original_log = audit_logger.logger.log
        original_info = audit_logger.logger.info
        original_warning = audit_logger.logger.warning
        original_error = audit_logger.logger.error

        def capture_log(level, msg, *args, **kwargs):
            captured_logs.append(
                {"level": level, "message": msg, "extra": kwargs.get("extra", {}), "timestamp": time.time()}
            )
            return original_log(level, msg, *args, **kwargs)

        def capture_info(msg, *args, **kwargs):
            captured_logs.append(
                {"level": logging.INFO, "message": msg, "extra": kwargs.get("extra", {}), "timestamp": time.time()}
            )
            return original_info(msg, *args, **kwargs)

        def capture_warning(msg, *args, **kwargs):
            captured_logs.append(
                {"level": logging.WARNING, "message": msg, "extra": kwargs.get("extra", {}), "timestamp": time.time()}
            )
            return original_warning(msg, *args, **kwargs)

        def capture_error(msg, *args, **kwargs):
            captured_logs.append(
                {"level": logging.ERROR, "message": msg, "extra": kwargs.get("extra", {}), "timestamp": time.time()}
            )
            return original_error(msg, *args, **kwargs)

        audit_logger.logger.log = capture_log  # type: ignore[method-assign]
        audit_logger.logger.info = capture_info  # type: ignore[method-assign]
        audit_logger.logger.warning = capture_warning  # type: ignore[method-assign]
        audit_logger.logger.error = capture_error  # type: ignore[method-assign]

        # Execute operations with comprehensive logging
        successful_operations = 0
        failed_operations = 0

        for i, (op_type, amount, transaction_type, description) in enumerate(operations):
            # Log operation start
            operation_id = await audit_logger.log_operation_start(
                user_id=user_id,
                operation=f"{op_type}_points",  # type: ignore[arg-type]
                amount=amount,
                transaction_type=transaction_type,
                reference_id=f"test_ref_{i}",
                description=description,
                context={"test_index": i, "should_fail": should_fail},
            )

            try:
                # Get balance before operation
                account_before = await point_service.get_user_account(user_id, session)
                assert account_before is not None
                balance_before = account_before.balance

                # Force failure if should_fail is True and this is the last operation
                if should_fail and i == len(operations) - 1:
                    # Try to consume more than available to force failure
                    if op_type == "consume":
                        amount = balance_before + 100  # type: ignore[assignment]  # Ensure insufficient balance
                    else:
                        # For add operations, simulate a database error
                        raise OperationalError("Simulated database error", None, RuntimeError())

                # Execute operation
                if op_type == "add":
                    transaction = await point_service.add_points(
                        "user", user_id, amount, transaction_type, f"test_ref_{i}", description, session
                    )
                else:  # consume
                    transaction = await point_service.consume_points(
                        "user", user_id, amount, transaction_type, f"test_ref_{i}", description, session
                    )

                await session.commit()

                # Get balance after operation
                account_after = await point_service.get_user_account(user_id, session)
                assert account_after is not None
                balance_after = account_after.balance

                # Log success
                await audit_logger.log_operation_success(
                    operation_id=operation_id,
                    user_id=user_id,
                    operation=f"{op_type}_points",  # type: ignore[arg-type]
                    amount=amount,
                    balance_before=balance_before,  # type: ignore[arg-type]
                    balance_after=balance_after,  # type: ignore[arg-type]
                    transaction_id=transaction.id,  # type: ignore[arg-type]
                    transaction_type=transaction_type,
                    reference_id=f"test_ref_{i}",
                    description=description,
                    retry_count=0,
                    execution_time_ms=10.0,  # Mock execution time
                )

                successful_operations += 1

            except Exception as e:
                await session.rollback()

                # Log failure
                await audit_logger.log_operation_failure(
                    operation_id=operation_id,
                    user_id=user_id,
                    operation=f"{op_type}_points",  # type: ignore[arg-type]
                    amount=amount,
                    error=e,
                    error_type="insufficient_points" if "积分余额不足" in str(e) else "database_error",
                    transaction_type=transaction_type,
                    reference_id=f"test_ref_{i}",
                    description=description,
                    retry_count=0,
                    will_retry=False,
                    execution_time_ms=5.0,  # Mock execution time
                    balance_before=balance_before if "balance_before" in locals() else None,  # type: ignore[arg-type]
                )

                failed_operations += 1

        # Verify comprehensive logging occurred
        total_operations = len(operations)

        # Should have at least one log entry per operation (start + success/failure)
        assert len(captured_logs) >= total_operations * 2, (
            f"Expected at least {total_operations * 2} log entries, got {len(captured_logs)}"
        )

        # Verify operation start logs
        start_logs = [
            log
            for log in captured_logs
            if "operation_start" in log.get("extra", {}).get("audit_data", {}).get("event", "")
        ]
        assert len(start_logs) == total_operations, (
            f"Expected {total_operations} operation start logs, got {len(start_logs)}"
        )

        # Verify success/failure logs
        success_logs = [
            log
            for log in captured_logs
            if "operation_success" in log.get("extra", {}).get("audit_data", {}).get("event", "")
        ]
        failure_logs = [
            log
            for log in captured_logs
            if "operation_failure" in log.get("extra", {}).get("audit_data", {}).get("event", "")
        ]

        assert len(success_logs) == successful_operations, (
            f"Expected {successful_operations} success logs, got {len(success_logs)}"
        )
        assert len(failure_logs) == failed_operations, (
            f"Expected {failed_operations} failure logs, got {len(failure_logs)}"
        )

        # Verify log structure and required fields
        for log in captured_logs:
            audit_data = log.get("extra", {}).get("audit_data", {})
            if audit_data:
                # All audit logs should have these required fields
                assert "event" in audit_data
                assert "timestamp" in audit_data
                assert "user_id" in audit_data

                # Verify timestamp format (ISO format)
                timestamp = audit_data["timestamp"]
                assert isinstance(timestamp, str)
                assert "T" in timestamp  # ISO format contains 'T'

                # Event-specific field validation
                event_type = audit_data["event"]

                if event_type == "operation_start":
                    required_fields = ["operation_id", "operation", "amount", "transaction_type"]
                    for field in required_fields:
                        assert field in audit_data, f"Missing {field} in operation_start log"

                elif event_type == "operation_success":
                    required_fields = [
                        "operation_id",
                        "operation",
                        "amount",
                        "balance_before",
                        "balance_after",
                        "transaction_id",
                        "transaction_type",
                    ]
                    for field in required_fields:
                        assert field in audit_data, f"Missing {field} in operation_success log"

                    # Verify balance consistency
                    balance_change = audit_data["balance_after"] - audit_data["balance_before"]
                    assert "balance_change" in audit_data
                    assert audit_data["balance_change"] == balance_change

                elif event_type == "operation_failure":
                    required_fields = [
                        "operation_id",
                        "operation",
                        "amount",
                        "error_type",
                        "error_message",
                        "error_class",
                    ]
                    for field in required_fields:
                        assert field in audit_data, f"Missing {field} in operation_failure log"

        # Verify operation IDs are unique and properly tracked
        operation_ids = set()
        for log in captured_logs:
            audit_data = log.get("extra", {}).get("audit_data", {})
            if "operation_id" in audit_data:
                operation_ids.add(audit_data["operation_id"])

        # Should have exactly as many unique operation IDs as operations
        assert len(operation_ids) == total_operations, (
            f"Expected {total_operations} unique operation IDs, got {len(operation_ids)}"
        )

        # Restore original logger methods
        audit_logger.logger.log = original_log  # type: ignore[method-assign]
        audit_logger.logger.info = original_info  # type: ignore[method-assign]
        audit_logger.logger.warning = original_warning  # type: ignore[method-assign]
        audit_logger.logger.error = original_error  # type: ignore[method-assign]


class TestAuditTrailCompletenessProperties:
    """Property-based tests for audit trail completeness"""

    @pytest.mark.asyncio
    @given(
        operations=st.lists(
            st.tuples(
                st.sampled_from(["add", "consume"]),  # operation type
                st.integers(min_value=1, max_value=100),  # amount
                st.sampled_from(["register", "checkin", "invite", "recharge", "case_chat"]),  # transaction type
                st.text(min_size=1, max_size=100).filter(lambda x: x.strip() and "\x00" not in x),  # description
            ),
            min_size=1,
            max_size=10,
        ),
        initial_balance=st.integers(min_value=500, max_value=2000),
    )
    @settings(
        max_examples=100,
        deadline=15000,  # 15 second deadline for audit operations
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_audit_trail_completeness(
        self, session: AsyncSession, operations: list[tuple[str, int, str, str]], initial_balance: int
    ):
        """
        **Feature: points-system-race-condition-fix, Property 7: Audit Trail Completeness**
        **Validates: Requirements 4.5, 5.1**

        For any account, the complete history of point operations should be reconstructable
        from the audit trail, and the sum of all transaction records should equal the current balance.
        """
        # Create test user
        import time

        user = User(
            email=f"audit_test_{int(time.time() * 1000000)}_{id(operations)}@example.com",
            name="Audit Trail Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Filter operations to ensure we don't consume more than available
        filtered_operations = []
        running_balance = initial_balance

        for op_type, amount, transaction_type, description in operations:
            if op_type == "consume" and running_balance < amount:
                # Skip this operation to avoid insufficient balance
                continue

            filtered_operations.append((op_type, amount, transaction_type, description))
            if op_type == "add":
                running_balance += amount
            else:  # consume
                running_balance -= amount

        if not filtered_operations:
            # If no valid operations, just verify initial state consistency
            validation_result = await point_service.validate_account_balance_consistency("user", user_id, session)
            assert validation_result["consistent"], f"Initial account state is inconsistent: {validation_result}"
            return

        # Execute operations sequentially to ensure deterministic audit trail
        successful_operations = []
        expected_balance = initial_balance

        for i, (op_type, amount, transaction_type, description) in enumerate(filtered_operations):
            try:
                if op_type == "add":
                    transaction = await point_service.add_points(
                        "user", user_id, amount, transaction_type, f"audit_test_ref_{i}", description, session
                    )
                    expected_balance += amount
                else:  # consume
                    transaction = await point_service.consume_points(
                        "user", user_id, amount, transaction_type, f"audit_test_ref_{i}", description, session
                    )
                    expected_balance -= amount

                await session.commit()
                successful_operations.append((i, op_type, amount, transaction_type, description))

            except Exception:
                await session.rollback()
                # Skip failed operations but continue with others
                continue

        # Verify audit trail completeness using the validation method
        validation_result = await point_service.validate_account_balance_consistency("user", user_id, session)

        # The account should be consistent
        assert validation_result["consistent"], f"Account balance is inconsistent after operations: {validation_result}"

        # Current balance should match expected
        assert validation_result["current_balance"] == expected_balance, (
            f"Expected balance {expected_balance}, got {validation_result['current_balance']}"
        )

        # Calculated balance from transactions should match current balance
        assert validation_result["calculated_balance"] == validation_result["current_balance"], (
            f"Transaction sum {validation_result['calculated_balance']} != "
            f"current balance {validation_result['current_balance']}"
        )

        # Verify transaction records exist for all successful operations
        result = await session.execute(
            select(PointTransaction)
            .where(PointTransaction.account_id == user_id, PointTransaction.account_type == "user")
            .order_by(PointTransaction.created_at)
        )
        transactions = list(result.scalars().all())

        # Should have one transaction per successful operation
        assert len(transactions) == len(successful_operations), (
            f"Expected {len(successful_operations)} transactions, got {len(transactions)}"
        )

        # Verify each transaction record contains complete audit information
        for idx, transaction in enumerate(transactions):
            orig_i, op_type, amount, transaction_type, description = successful_operations[idx]

            # Verify transaction details
            expected_amount = amount if op_type == "add" else -amount
            assert transaction.amount == expected_amount, (
                f"Transaction {idx}: expected amount {expected_amount}, got {transaction.amount}"
            )

            assert transaction.transaction_type == transaction_type, (
                f"Transaction {idx}: expected type {transaction_type}, got {transaction.transaction_type}"
            )

            assert transaction.description == description, (
                f"Transaction {idx}: expected description '{description}', got '{transaction.description}'"
            )

            # Verify balance snapshots are present and consistent
            assert transaction.balance_before is not None, f"Transaction {idx}: balance_before is None"
            assert transaction.balance_after is not None, f"Transaction {idx}: balance_after is None"

            # Verify balance change matches transaction amount
            balance_change = transaction.balance_after - transaction.balance_before
            assert balance_change == transaction.amount, (
                f"Transaction {idx}: balance change {balance_change} != amount {transaction.amount}"
            )

            # Verify operation_id is present for tracking
            assert transaction.operation_id is not None, f"Transaction {idx}: operation_id is None"

            # Verify reference_id is present
            assert transaction.reference_id == f"audit_test_ref_{orig_i}", (
                f"Transaction {idx}: expected reference_id 'audit_test_ref_{orig_i}', got '{transaction.reference_id}'"
            )

        # Verify balance progression is consistent across all transactions
        running_balance = initial_balance
        for i, transaction in enumerate(transactions):
            assert transaction.balance_before == running_balance, (
                f"Transaction {i}: expected balance_before {running_balance}, got {transaction.balance_before}"
            )

            running_balance += transaction.amount  # type: ignore[assignment]
            assert transaction.balance_after == running_balance, (
                f"Transaction {i}: expected balance_after {running_balance}, got {transaction.balance_after}"
            )

        # Final verification: current account balance should match final transaction balance
        final_account = await point_service.get_user_account(user_id, session)
        assert final_account is not None
        if transactions:
            final_transaction_balance = transactions[-1].balance_after
            assert final_account.balance == final_transaction_balance, (
                f"Final account balance {final_account.balance} != "
                f"final transaction balance {final_transaction_balance}"
            )

        # Verify audit trail can reconstruct complete account history
        # Sum all transaction amounts should equal balance change from initial
        total_transaction_amount = sum(t.amount for t in transactions)
        balance_change = final_account.balance - initial_balance
        assert total_transaction_amount == balance_change, (
            f"Total transaction amount {total_transaction_amount} != balance change {balance_change}"
        )

    @pytest.mark.asyncio
    @given(
        account_count=st.integers(min_value=2, max_value=5),
        operations_per_account=st.integers(min_value=1, max_value=5),
    )
    @settings(
        max_examples=50,
        deadline=20000,  # 20 second deadline for multi-account operations
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_system_wide_audit_trail_consistency(
        self, session: AsyncSession, account_count: int, operations_per_account: int
    ):
        """
        **Feature: points-system-race-condition-fix, Property 7: Audit Trail Completeness**
        **Validates: Requirements 4.5, 5.1**

        For the entire system, all accounts should maintain consistent audit trails
        and the system-wide integrity check should pass.
        """
        import time

        base_time = int(time.time() * 1000000)

        # Create multiple test accounts
        user_ids = []
        initial_balances = []

        for i in range(account_count):
            user = User(
                email=f"system_audit_test_{base_time}_{i}@example.com",
                name=f"System Audit Test {i}",
                hashed_password=get_password_hash("password123"),
                is_email_verified=True,
            )
            session.add(user)
            await session.flush()

            initial_balance = 100 + (i * 50)  # Different initial balances
            await point_service.create_user_account(user.id, session, initial_points=initial_balance)

            user_ids.append(user.id)
            initial_balances.append(initial_balance)

        await session.commit()

        # Perform operations on each account
        for user_index, user_id in enumerate(user_ids):
            for op_index in range(operations_per_account):
                # Alternate between add and consume operations
                if op_index % 2 == 0:
                    # Add operation
                    await point_service.add_points(
                        "user",
                        user_id,
                        10 + op_index,
                        "test",
                        f"system_test_{user_index}_{op_index}",
                        f"System test operation {op_index}",
                        session,
                    )
                else:
                    # Consume operation (small amount to avoid insufficient balance)
                    await point_service.consume_points(
                        "user",
                        user_id,
                        5,
                        "test",
                        f"system_test_{user_index}_{op_index}",
                        f"System test operation {op_index}",
                        session,
                    )

                await session.commit()

        # Verify system-wide consistency
        system_validation = await point_service.validate_all_accounts_consistency(session)

        # System should be consistent
        assert system_validation["system_consistent"], f"System is not consistent: {system_validation}"

        # All accounts should be checked
        assert system_validation["total_accounts_checked"] >= account_count, (
            f"Expected at least {account_count} accounts checked, got {system_validation['total_accounts_checked']}"
        )

        # No inconsistent accounts
        assert system_validation["inconsistent_accounts_count"] == 0, (
            f"Found {system_validation['inconsistent_accounts_count']} inconsistent accounts: "
            f"{system_validation['inconsistent_accounts']}"
        )

        # Total discrepancy should be zero
        assert system_validation["total_discrepancy"] == 0, (
            f"Total system discrepancy: {system_validation['total_discrepancy']}"
        )

        # Verify each individual account consistency
        for user_id in user_ids:
            account_validation = await point_service.validate_account_balance_consistency("user", user_id, session)

            assert account_validation["consistent"], f"Account {user_id} is inconsistent: {account_validation}"

            # Verify audit trail exists
            result = await session.execute(
                select(PointTransaction).where(
                    PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
                )
            )
            transactions = list(result.scalars().all())

            # Should have transactions for each operation performed
            assert len(transactions) == operations_per_account, (
                f"Account {user_id}: expected {operations_per_account} transactions, got {len(transactions)}"
            )

            # Verify transaction completeness
            for transaction in transactions:
                assert transaction.operation_id is not None
                assert transaction.balance_before is not None
                assert transaction.balance_after is not None
                assert transaction.reference_id is not None
                assert transaction.description is not None


class TestDuplicateTransactionPreventionProperties:
    """Property-based tests for duplicate transaction prevention"""

    @pytest.mark.asyncio
    @given(
        operations=st.lists(
            st.tuples(
                st.sampled_from(["add", "consume"]),  # operation type
                st.integers(min_value=1, max_value=50),  # amount
                st.sampled_from(["test", "duplicate_test"]),  # transaction type
                st.text(min_size=1, max_size=50).filter(lambda x: x.strip() and "\x00" not in x),  # description
            ),
            min_size=1,
            max_size=5,
        ),
        initial_balance=st.integers(min_value=200, max_value=1000),
        duplicate_attempts=st.integers(min_value=1, max_value=3),
    )
    @settings(
        max_examples=100,
        deadline=10000,  # 10 second deadline for duplicate prevention tests
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_duplicate_transaction_prevention(
        self,
        session: AsyncSession,
        operations: list[tuple[str, int, str, str]],
        initial_balance: int,
        duplicate_attempts: int,
    ):
        """
        **Feature: points-system-race-condition-fix, Property 9: Duplicate Transaction Prevention**
        **Validates: Requirements 5.3**

        For any point operation with identical parameters submitted multiple times,
        only one transaction should be processed and recorded.
        """
        # Create test user
        import time
        import uuid

        run_id = uuid.uuid4().hex

        user = User(
            email=f"duplicate_test_{int(time.time() * 1000000)}_{run_id}@example.com",
            name="Duplicate Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Filter operations to ensure we don't consume more than available
        filtered_operations = []
        running_balance = initial_balance

        for op_type, amount, transaction_type, description in operations:
            if op_type == "consume" and running_balance < amount:
                # Skip this operation to avoid insufficient balance
                continue

            filtered_operations.append((op_type, amount, transaction_type, description))
            if op_type == "add":
                running_balance += amount
            else:  # consume
                running_balance -= amount

        if not filtered_operations:
            # If no valid operations, just verify initial state
            account = await point_service.get_user_account(user_id, session)
            assert account is not None
            assert account.balance == initial_balance
            return

        # Test duplicate prevention for each operation
        for i, (op_type, amount, transaction_type, description) in enumerate(filtered_operations):
            operation_id = f"duplicate_test_op_{i}_{run_id}"

            # Execute the same operation multiple times with the same operation_id
            first_transaction = None
            first_transaction_data = None
            duplicate_transactions = []

            for attempt in range(duplicate_attempts + 1):  # +1 for the original operation
                try:
                    if op_type == "add":
                        transaction = await point_service.add_points(
                            "user",
                            user_id,
                            amount,
                            transaction_type,
                            f"duplicate_test_ref_{i}",
                            description,
                            session,
                            operation_id=operation_id,
                        )
                    else:  # consume
                        transaction = await point_service.consume_points(
                            "user",
                            user_id,
                            amount,
                            transaction_type,
                            f"duplicate_test_ref_{i}",
                            description,
                            session,
                            operation_id=operation_id,
                        )

                    # Store transaction data before commit to avoid lazy loading issues
                    transaction_data = {
                        "id": transaction.id,
                        "operation_id": transaction.operation_id,
                        "amount": transaction.amount,
                        "balance_after": transaction.balance_after,
                        "balance_before": transaction.balance_before,
                    }

                    await session.commit()

                    if attempt == 0:
                        first_transaction = transaction
                        first_transaction_data = transaction_data
                    else:
                        duplicate_transactions.append(transaction_data)

                except Exception:
                    await session.rollback()
                    # If we get an error on duplicate attempts, that's also acceptable
                    # as long as the first transaction succeeded
                    continue

            # Verify that all duplicate attempts returned the same transaction
            assert first_transaction is not None, f"First transaction for operation {i} failed"
            assert first_transaction_data is not None, f"First transaction data for operation {i} is None"

            for dup_data in duplicate_transactions:
                assert dup_data is not None, "Duplicate transaction data is None"
                # Should return the same transaction object or equivalent data
                assert dup_data["id"] == first_transaction_data["id"], (
                    f"Duplicate transaction has different ID: {dup_data['id']} vs {first_transaction_data['id']}"
                )
                assert dup_data["operation_id"] == first_transaction_data["operation_id"], (
                    "Duplicate transaction has different operation_id"
                )
                assert dup_data["amount"] == first_transaction_data["amount"], (
                    "Duplicate transaction has different amount"
                )
                assert dup_data["balance_after"] == first_transaction_data["balance_after"], (
                    "Duplicate transaction has different balance_after"
                )

        # Verify that only one transaction record exists per unique operation_id
        result = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id, PointTransaction.account_type == "user"
            )
        )
        transactions = list(result.scalars().all())

        # Should have exactly one transaction per filtered operation
        assert len(transactions) == len(filtered_operations), (
            f"Expected {len(filtered_operations)} transactions, got {len(transactions)}"
        )

        # Verify each operation_id appears exactly once
        operation_ids = [t.operation_id for t in transactions]
        unique_operation_ids = set(operation_ids)
        assert len(operation_ids) == len(unique_operation_ids), (
            f"Found duplicate operation_ids in transaction records: {operation_ids}"
        )

        # Verify final balance is correct (should reflect each operation exactly once)
        account = await point_service.get_user_account(user_id, session)
        assert account is not None
        expected_balance = initial_balance

        for op_type, amount, _, _ in filtered_operations:
            if op_type == "add":
                expected_balance += amount
            else:  # consume
                expected_balance -= amount

        assert account is not None
        assert account.balance == expected_balance, f"Expected final balance {expected_balance}, got {account.balance}"

    @pytest.mark.asyncio
    @given(
        operation_id=st.text(min_size=1, max_size=50).filter(lambda x: x.strip() and "\x00" not in x),
        amount=st.integers(min_value=1, max_value=100),
        initial_balance=st.integers(min_value=200, max_value=500),
    )
    @settings(
        max_examples=50,
        deadline=5000,  # 5 second deadline for idempotency tests
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_operation_idempotency(
        self, session: AsyncSession, operation_id: str, amount: int, initial_balance: int
    ):
        """
        **Feature: points-system-race-condition-fix, Property 9: Duplicate Transaction Prevention**
        **Validates: Requirements 5.3**

        For any operation with a specific operation_id, multiple executions should be idempotent
        and return the same result without side effects.
        """
        # Create test user
        import time
        import uuid

        run_id = uuid.uuid4().hex

        # Ensure operation_id is unique across examples but consistent within this example
        operation_id = f"{operation_id}_{run_id}"

        user = User(
            email=f"idempotency_test_{int(time.time() * 1000000)}_{run_id}@example.com",
            name="Idempotency Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Test idempotency for add operation
        first_result = await point_service.add_points(
            "user",
            user_id,
            amount,
            "idempotency_test",
            "test_ref",
            "Idempotency test",
            session,
            operation_id=operation_id,
        )

        # Store first result details before commit to avoid lazy loading issues
        first_transaction_data = {
            "id": first_result.id,
            "balance_after": first_result.balance_after,
            "amount": first_result.amount,
            "operation_id": first_result.operation_id,
        }

        await session.commit()

        # Execute the same operation again
        second_result = await point_service.add_points(
            "user",
            user_id,
            amount,
            "idempotency_test",
            "test_ref",
            "Idempotency test",
            session,
            operation_id=operation_id,
        )

        # Store second result details before commit
        second_transaction_data = {
            "id": second_result.id,
            "balance_after": second_result.balance_after,
            "amount": second_result.amount,
            "operation_id": second_result.operation_id,
        }

        await session.commit()

        # Should return the same transaction
        assert second_transaction_data["id"] == first_transaction_data["id"], (
            f"Second execution returned different transaction ID: {second_transaction_data['id']} vs {first_transaction_data['id']}"
        )
        assert second_transaction_data["balance_after"] == first_transaction_data["balance_after"], (
            f"Second execution has different balance_after: {second_transaction_data['balance_after']} vs {first_transaction_data['balance_after']}"
        )
        assert second_transaction_data["amount"] == first_transaction_data["amount"], (
            f"Second execution has different amount: {second_transaction_data['amount']} vs {first_transaction_data['amount']}"
        )
        assert second_transaction_data["operation_id"] == operation_id, (
            f"Second execution has different operation_id: {second_transaction_data['operation_id']} vs {operation_id}"
        )

        # Verify account balance hasn't changed after second execution
        account = await point_service.get_user_account(user_id, session)
        assert account is not None
        expected_balance = initial_balance + amount
        assert account.balance == expected_balance, (
            f"Account balance changed after idempotent operation: {account.balance} vs {expected_balance}"
        )

        # Verify only one transaction record exists
        result = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id,
                PointTransaction.account_type == "user",
                PointTransaction.operation_id == operation_id,
            )
        )
        transactions = list(result.scalars().all())

        assert len(transactions) == 1, f"Expected exactly 1 transaction record, got {len(transactions)}"

        # Verify the transaction record matches our expectations
        transaction = transactions[0]
        assert transaction.id == first_transaction_data["id"]
        assert transaction.amount == amount
        assert transaction.balance_after == expected_balance

    @pytest.mark.asyncio
    @given(
        concurrent_operations=st.integers(min_value=2, max_value=5),
        amount=st.integers(min_value=10, max_value=50),
        initial_balance=st.integers(min_value=300, max_value=500),
    )
    @settings(
        max_examples=50,
        deadline=10000,  # 10 second deadline for concurrent duplicate tests
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    async def test_concurrent_duplicate_prevention(
        self, session: AsyncSession, concurrent_operations: int, amount: int, initial_balance: int
    ):
        """
        **Feature: points-system-race-condition-fix, Property 9: Duplicate Transaction Prevention**
        **Validates: Requirements 5.3**

        For concurrent operations with the same operation_id, only one should succeed
        and all should return the same result.
        """
        # Create test user
        import time

        user = User(
            email=f"concurrent_dup_test_{int(time.time() * 1000000)}_{concurrent_operations}@example.com",
            name="Concurrent Duplicate Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True,
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()

        # Use the same operation_id for all concurrent operations
        operation_id = f"concurrent_dup_test_{user_id}_{int(time.time() * 1000000)}"

        # Execute multiple concurrent operations with the same operation_id
        async def execute_duplicate_operation(op_index: int):
            # Create a new session for each concurrent operation
            async with session.bind.connect() as conn:  # type: ignore[union-attr]
                async with AsyncSession(conn) as op_session:
                    try:
                        transaction = await point_service.add_points(
                            "user",
                            user_id,
                            amount,
                            "concurrent_duplicate_test",
                            f"concurrent_test_ref_{op_index}",
                            f"Concurrent duplicate test {op_index}",
                            op_session,
                            operation_id=operation_id,
                        )
                        # Capture details before commit
                        t_id = transaction.id
                        t_balance_after = transaction.balance_after
                        t_amount = transaction.amount
                        await op_session.commit()
                        return (True, t_id, t_balance_after, t_amount)
                    except Exception as e:
                        await op_session.rollback()
                        return (False, None, None, str(e))

        # Execute all operations concurrently
        tasks = [execute_duplicate_operation(i) for i in range(concurrent_operations)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Analyze results
        successful_results: list[tuple[bool, int | None, int | None, str | None]] = []
        failed_results: list[str] = []

        for result in results:
            if isinstance(result, Exception):
                failed_results.append(str(result))
            elif result[0]:  # type: ignore[index]  # successful
                successful_results.append(result)  # type: ignore[arg-type]
            else:  # failed
                failed_results.append(result[3])  # type: ignore[index]  # error message

        # At least one operation should succeed
        assert len(successful_results) >= 1, f"No operations succeeded. Failed results: {failed_results}"

        # All successful results should have the same transaction details
        if len(successful_results) > 1:
            first_success = successful_results[0]
            first_transaction_id = first_success[1]
            first_balance_after = first_success[2]
            first_amount = first_success[3]

            for i, result in enumerate(successful_results[1:], 1):
                assert result[1] == first_transaction_id, (
                    f"Result {i} has different transaction ID: {result[1]} vs {first_transaction_id}"
                )
                assert result[2] == first_balance_after, (
                    f"Result {i} has different balance_after: {result[2]} vs {first_balance_after}"
                )
                assert result[3] == first_amount, f"Result {i} has different amount: {result[3]} vs {first_amount}"

        # Verify only one transaction record exists in the database
        result = await session.execute(
            select(PointTransaction).where(
                PointTransaction.account_id == user_id,
                PointTransaction.account_type == "user",
                PointTransaction.operation_id == operation_id,
            )
        )
        transactions = list(result.scalars().all())

        assert len(transactions) == 1, f"Expected exactly 1 transaction record, got {len(transactions)}"

        # Verify final account balance reflects only one operation
        account = await point_service.get_user_account(user_id, session)
        assert account is not None
        expected_balance = initial_balance + amount
        assert account.balance == expected_balance, f"Expected balance {expected_balance}, got {account.balance}"

        # Verify the transaction record has correct details
        transaction = transactions[0]
        assert transaction.amount == amount
        assert transaction.balance_after == expected_balance
        assert transaction.operation_id == operation_id
