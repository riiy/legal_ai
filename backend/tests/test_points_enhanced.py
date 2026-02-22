from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import PointTransaction
from app.services.point_service import point_service
from app.services.transaction_manager import transaction_manager


@pytest.mark.asyncio
async def test_validate_operation_rollback_user_not_found():
    db = AsyncMock(spec=AsyncSession)

    with patch.object(point_service, "get_user_account", return_value=None):
        result = await point_service.validate_operation_rollback(
            account_type="user", account_id="fake_id", db=db, expected_balance=100, expected_transaction_count=1
        )
        assert not result["consistent"]
        assert result["error"] == "Account not found"


@pytest.mark.asyncio
async def test_validate_operation_rollback_lawyer_mismatch():
    db = AsyncMock(spec=AsyncSession)
    account_mock = MagicMock()
    account_mock.balance = 50

    # Mocking transactions - use async mock for execute
    mock_scalars = MagicMock()
    mock_scalars.all = MagicMock(return_value=[PointTransaction(), PointTransaction()])
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    with patch.object(point_service, "get_lawyer_account", return_value=account_mock):
        result = await point_service.validate_operation_rollback(
            account_type="lawyer",
            account_id="lawyer_id",
            db=db,
            expected_balance=100,  # mismatch with 50
            expected_transaction_count=1,  # mismatch with 2
        )
        assert not result["consistent"]
        assert not result["balance_matches"]
        assert not result["transaction_count_matches"]
        assert result["actual_balance"] == 50
        assert result["actual_transaction_count"] == 2


@pytest.mark.asyncio
async def test_execute_with_rollback_validation_not_found():
    db = AsyncMock(spec=AsyncSession)

    # User not found
    with patch.object(point_service, "get_user_account", return_value=None):
        result = await point_service.execute_with_rollback_validation(
            account_type="user", account_id="fake_id", operation=AsyncMock(), db=db
        )
        assert not result["success"]
        assert result["error"] == "Account not found"


@pytest.mark.asyncio
async def test_execute_with_rollback_validation_success():
    db = AsyncMock(spec=AsyncSession)
    account_mock = MagicMock()
    account_mock.balance = 100

    # Setup async mock chain for db.execute
    mock_scalars = MagicMock()
    mock_scalars.all = MagicMock(return_value=[])
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    operation = AsyncMock(return_value=PointTransaction(id="tx_1"))

    with patch.object(point_service, "get_user_account", return_value=account_mock):
        result = await point_service.execute_with_rollback_validation(
            account_type="user", account_id="user_id", operation=operation, db=db
        )
        assert result["success"]
        assert result["transaction"].id == "tx_1"
        assert result["rollback_validated"]
        db.commit.assert_called_once()


@pytest.mark.asyncio
async def test_execute_with_rollback_validation_error():
    db = AsyncMock(spec=AsyncSession)
    account_mock = MagicMock()
    account_mock.balance = 100

    # Setup async mock chain for db.execute
    mock_scalars = MagicMock()
    mock_scalars.all = MagicMock(return_value=[])
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    operation = AsyncMock(side_effect=Exception("Operation failed"))

    rollback_validation_result = {"consistent": True}

    with (
        patch.object(point_service, "get_lawyer_account", return_value=account_mock),
        patch.object(point_service, "validate_operation_rollback", return_value=rollback_validation_result),
    ):
        result = await point_service.execute_with_rollback_validation(
            account_type="lawyer", account_id="lawyer_id", operation=operation, db=db
        )
        assert not result["success"]
        assert result["error"] == "Operation failed"
        assert result["rollback_validated"]
        assert result["rollback_details"] == rollback_validation_result
        db.rollback.assert_called_once()


@pytest.mark.asyncio
async def test_add_points_with_rollback_validation():
    db = AsyncMock(spec=AsyncSession)

    with patch.object(point_service, "execute_with_rollback_validation") as mock_execute:
        mock_execute.return_value = {"success": True}

        result = await point_service.add_points_with_rollback_validation(
            account_type="user",
            account_id="user_id",
            amount=100,
            transaction_type="test",
            reference_id="ref",
            description="desc",
            db=db,
        )

        assert result == {"success": True}
        mock_execute.assert_called_once()
        operation_func = mock_execute.call_args.kwargs["operation"]

        # Test the callback
        with patch.object(point_service, "add_points", new_callable=AsyncMock) as mock_add_points:
            await operation_func(db)
            mock_add_points.assert_called_once_with(
                account_type="user",
                account_id="user_id",
                amount=100,
                transaction_type="test",
                reference_id="ref",
                description="desc",
                db=db,
                operation_id=None,
            )


@pytest.mark.asyncio
async def test_consume_points_with_rollback_validation():
    db = AsyncMock(spec=AsyncSession)

    with patch.object(point_service, "execute_with_rollback_validation") as mock_execute:
        mock_execute.return_value = {"success": True}

        result = await point_service.consume_points_with_rollback_validation(
            account_type="lawyer",
            account_id="lawyer_id",
            amount=50,
            transaction_type="test",
            reference_id="ref",
            description="desc",
            db=db,
        )

        assert result == {"success": True}
        mock_execute.assert_called_once()
        operation_func = mock_execute.call_args.kwargs["operation"]

        # Test the callback
        with patch.object(point_service, "consume_points", new_callable=AsyncMock) as mock_consume_points:
            await operation_func(db)
            mock_consume_points.assert_called_once_with(
                account_type="lawyer",
                account_id="lawyer_id",
                amount=50,
                transaction_type="test",
                reference_id="ref",
                description="desc",
                db=db,
                operation_id=None,
            )


@pytest.mark.asyncio
async def test_add_points_atomic():
    db = AsyncMock(spec=AsyncSession)
    tx = PointTransaction(id="tx_1")

    class MockResult:
        success = True
        result = tx

    with patch.object(transaction_manager, "execute_with_retry", new_callable=AsyncMock) as mock_retry:
        mock_retry.return_value = MockResult()

        result = await point_service.add_points_atomic(
            account_type="user",
            account_id="user_id",
            amount=100,
            transaction_type="test",
            reference_id="ref",
            description="desc",
            db=db,
        )

        assert result == tx
        mock_retry.assert_called_once()


@pytest.mark.asyncio
async def test_add_points_atomic_failure():
    db = AsyncMock(spec=AsyncSession)

    class MockResult:
        success = False
        error = Exception("Retry failed")

    with patch.object(transaction_manager, "execute_with_retry", new_callable=AsyncMock) as mock_retry:
        mock_retry.return_value = MockResult()

        with pytest.raises(Exception, match="Retry failed"):
            await point_service.add_points_atomic(
                account_type="user",
                account_id="user_id",
                amount=100,
                transaction_type="test",
                reference_id="ref",
                description="desc",
                db=db,
            )


@pytest.mark.asyncio
async def test_consume_points_atomic():
    db = AsyncMock(spec=AsyncSession)
    tx = PointTransaction(id="tx_2")

    class MockResult:
        success = True
        result = tx

    with patch.object(transaction_manager, "execute_with_retry", new_callable=AsyncMock) as mock_retry:
        mock_retry.return_value = MockResult()

        result = await point_service.consume_points_atomic(
            account_type="lawyer",
            account_id="user_id",
            amount=50,
            transaction_type="test",
            reference_id="ref",
            description="desc",
            db=db,
        )

        assert result == tx
        mock_retry.assert_called_once()


@pytest.mark.asyncio
async def test_execute_points_operation_atomic():
    db = AsyncMock(spec=AsyncSession)
    tx = PointTransaction(id="tx_3")

    class MockResult:
        success = True
        result = tx

    operation = AsyncMock()

    with patch.object(transaction_manager, "execute_in_transaction", new_callable=AsyncMock) as mock_exec:
        mock_exec.return_value = MockResult()

        result = await point_service.execute_points_operation_atomic(
            db=db, operation=operation, operation_name="test_op"
        )

        assert result == tx
        mock_exec.assert_called_once()


@pytest.mark.asyncio
async def test_validate_system_error_state():
    db = AsyncMock(spec=AsyncSession)

    # Mock transactions
    tx1 = MagicMock()
    tx1.id = "tx1"
    tx1.account_type = "user"
    tx1.account_id = "u1"
    tx1.created_at = 1
    tx1.balance_before = None  # Missing balance snapshot error
    tx1.balance_after = 100

    tx2 = MagicMock()
    tx2.id = "tx2"
    tx2.account_type = "user"
    tx2.account_id = "u2"
    tx2.created_at = 2
    tx2.balance_before = 100
    tx2.balance_after = 150
    tx2.amount = 30  # Mismatch: 150 - 100 = 50 != 30

    tx3 = MagicMock()
    tx3.id = "tx3"
    tx3.account_type = "user"
    tx3.account_id = "u2"
    tx3.created_at = 3
    tx3.balance_before = 200  # Sequence gap: previous after was 150
    tx3.balance_after = 250
    tx3.amount = 50

    # Setup async mock chain for db.execute
    mock_scalars = MagicMock()
    mock_scalars.all = MagicMock(return_value=[tx1, tx2, tx3])
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    # Mock return values for validate_all_accounts_consistency
    with patch.object(point_service, "validate_all_accounts_consistency", return_value={"system_consistent": True}):
        result = await point_service.validate_system_error_state(db)

        assert not result["system_consistent"]
        assert result["error_count"] == 3

        errors = result["error_indicators"]
        error_types = [e["type"] for e in errors]
        assert "missing_balance_snapshot" in error_types
        assert "balance_change_mismatch" in error_types
        assert "sequence_inconsistency" in error_types
