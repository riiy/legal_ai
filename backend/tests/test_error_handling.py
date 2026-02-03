"""
Unit tests for error handling scenarios in the points system.

Tests maximum retry attempts reached, database connection failure handling,
and other error scenarios as specified in requirements 3.2 and 3.5.
"""

import pytest
import pytest_asyncio
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from sqlalchemy.exc import (
    IntegrityError, 
    OperationalError, 
    DisconnectionError,
    DatabaseError
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.error_handler import PointsErrorHandler
from app.services.transaction_manager import TransactionManager, RetryConfig
from app.services.concurrency_exceptions import (
    PointsSystemError,
    ConcurrencyConflictError,
    DeadlockDetectedError,
    LockAcquisitionTimeoutError,
    DatabaseConnectionError,
    MaxRetriesExceededError,
    SystemOverloadError,
    DataIntegrityError,
    InsufficientPointsError,
    classify_database_error,
    handle_points_operation_error
)


class TestErrorClassification:
    """Test error classification functionality"""
    
    def test_classify_deadlock_error(self):
        """Test classification of deadlock errors"""
        error = OperationalError("Deadlock found when trying to get lock", None, None)
        classified = classify_database_error(error)
        
        assert isinstance(classified, DeadlockDetectedError)
        assert classified.error_code == "DEADLOCK_DETECTED"
        assert classified.original_error == error
    
    def test_classify_lock_timeout_error(self):
        """Test classification of lock timeout errors"""
        error = OperationalError("Lock wait timeout exceeded", None, None)
        classified = classify_database_error(error)
        
        assert isinstance(classified, LockAcquisitionTimeoutError)
        assert classified.error_code == "LOCK_TIMEOUT"
        assert classified.original_error == error
    
    def test_classify_connection_error(self):
        """Test classification of connection errors"""
        error = DisconnectionError("MySQL server has gone away")
        classified = classify_database_error(error)
        
        assert isinstance(classified, DatabaseConnectionError)
        assert classified.error_code == "DATABASE_CONNECTION_ERROR"
        assert classified.original_error == error
    
    def test_classify_unknown_error(self):
        """Test classification of unknown database errors"""
        error = OperationalError("Unknown database error", None, None)
        classified = classify_database_error(error)
        
        assert isinstance(classified, ConcurrencyConflictError)
        assert classified.error_code == "CONCURRENCY_CONFLICT"
        assert classified.original_error == error
    
    def test_handle_insufficient_points_error(self):
        """Test handling of insufficient points errors"""
        error = ValueError("积分余额不足")
        classified = handle_points_operation_error(
            error, 
            user_id="user123", 
            operation_type="consume_points"
        )
        
        assert isinstance(classified, InsufficientPointsError)
        assert classified.error_code == "INSUFFICIENT_POINTS"
        assert classified.context["user_id"] == "user123"
        assert classified.context["operation_type"] == "consume_points"
    
    def test_handle_account_not_found_error(self):
        """Test handling of account not found errors"""
        error = ValueError("用户积分账户不存在")
        classified = handle_points_operation_error(
            error,
            user_id="user123",
            context={"account_type": "user"}
        )
        
        assert "ACCOUNT_NOT_FOUND" in classified.error_code or "OPERATION_FAILED" in classified.error_code
        assert classified.context["user_id"] == "user123"


class TestTransactionManagerErrorHandling:
    """Test transaction manager error handling"""
    
    @pytest.mark.asyncio
    async def test_max_retries_exceeded(self):
        """Test maximum retry attempts reached scenario"""
        transaction_manager = TransactionManager(
            RetryConfig(max_retries=2, base_delay=0.01)
        )
        
        call_count = 0
        
        async def failing_operation():
            nonlocal call_count
            call_count += 1
            raise OperationalError("Deadlock found", None, None)
        
        result = await transaction_manager.execute_with_retry(
            failing_operation,
            "test_max_retries"
        )
        
        assert result.success is False
        assert result.retry_count == 2
        assert call_count == 3  # Initial attempt + 2 retries
        assert "MaxRetriesExceededError" in str(type(result.error))
    
    @pytest.mark.asyncio
    async def test_successful_retry_after_failures(self):
        """Test successful operation after some failures"""
        transaction_manager = TransactionManager(
            RetryConfig(max_retries=3, base_delay=0.01)
        )
        
        call_count = 0
        
        async def partially_failing_operation():
            nonlocal call_count
            call_count += 1
            if call_count <= 2:
                raise OperationalError("Lock wait timeout", None, None)
            return "success"
        
        result = await transaction_manager.execute_with_retry(
            partially_failing_operation,
            "test_retry_success"
        )
        
        assert result.success is True
        assert result.result == "success"
        assert result.retry_count == 2
        assert call_count == 3
    
    @pytest.mark.asyncio
    async def test_non_retryable_error(self):
        """Test that integrity errors are not retried"""
        transaction_manager = TransactionManager(
            RetryConfig(max_retries=3, base_delay=0.01)
        )
        
        call_count = 0
        
        async def integrity_error_operation():
            nonlocal call_count
            call_count += 1
            raise IntegrityError("Duplicate entry", None, None)
        
        result = await transaction_manager.execute_with_retry(
            integrity_error_operation,
            "test_integrity_error"
        )
        
        assert result.success is False
        assert result.retry_count == 0  # Should not retry
        assert call_count == 1  # Only called once
    
    @pytest.mark.asyncio
    async def test_exponential_backoff_timing(self):
        """Test that exponential backoff delays are applied"""
        config = RetryConfig(
            max_retries=2,
            base_delay=0.1,
            backoff_factor=2.0,
            jitter=False
        )
        transaction_manager = TransactionManager(config)
        
        call_times = []
        
        async def timing_test_operation():
            call_times.append(asyncio.get_event_loop().time())
            raise OperationalError("Deadlock", None, None)
        
        start_time = asyncio.get_event_loop().time()
        result = await transaction_manager.execute_with_retry(
            timing_test_operation,
            "test_timing"
        )
        
        assert result.success is False
        assert len(call_times) == 3  # Initial + 2 retries
        
        # Check delays (with some tolerance for timing variations)
        delay1 = call_times[1] - call_times[0]
        delay2 = call_times[2] - call_times[1]
        
        assert 0.08 <= delay1 <= 0.12  # ~0.1s ± tolerance
        assert 0.18 <= delay2 <= 0.22  # ~0.2s ± tolerance


class TestPointsErrorHandler:
    """Test the enhanced error handler"""
    
    @pytest.fixture
    def error_handler(self):
        """Create error handler for testing"""
        return PointsErrorHandler()
    
    @pytest.mark.asyncio
    async def test_handle_operation_with_recovery_success(self, error_handler):
        """Test successful operation handling"""
        async def successful_operation():
            return "success"
        
        result = await error_handler.handle_operation_with_recovery(
            successful_operation,
            "test_success",
            user_id="user123",
            operation_type="add_points"
        )
        
        assert result == "success"
    
    @pytest.mark.asyncio
    async def test_handle_operation_with_recovery_failure(self, error_handler):
        """Test operation failure handling"""
        async def failing_operation():
            raise ValueError("积分余额不足")
        
        with pytest.raises(MaxRetriesExceededError) as exc_info:
            await error_handler.handle_operation_with_recovery(
                failing_operation,
                "test_failure",
                user_id="user123",
                operation_type="consume_points"
            )
        
        assert exc_info.value.error_code == "MAX_RETRIES_EXCEEDED"
        # The context should contain operation details
        assert "operation_name" in exc_info.value.context
    
    @pytest.mark.asyncio
    async def test_database_connection_failure_handling(self, error_handler):
        """Test database connection failure handling"""
        mock_session = Mock(spec=AsyncSession)
        mock_session.rollback = AsyncMock()
        
        async def connection_failing_operation(session):
            raise DisconnectionError("Connection lost")
        
        with pytest.raises(DatabaseConnectionError) as exc_info:
            await error_handler.handle_database_session_errors(
                mock_session,
                connection_failing_operation,
                "test_connection_failure"
            )
        
        assert exc_info.value.error_code == "DATABASE_CONNECTION_ERROR"
        mock_session.rollback.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_deadlock_handling(self, error_handler):
        """Test deadlock detection and handling"""
        mock_session = Mock(spec=AsyncSession)
        mock_session.rollback = AsyncMock()
        
        async def deadlock_operation(session):
            raise OperationalError("Deadlock found when trying to get lock", None, None)
        
        with pytest.raises(DeadlockDetectedError) as exc_info:
            await error_handler.handle_database_session_errors(
                mock_session,
                deadlock_operation,
                "test_deadlock"
            )
        
        assert exc_info.value.error_code == "DEADLOCK_DETECTED"
        mock_session.rollback.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_integrity_constraint_violation(self, error_handler):
        """Test integrity constraint violation handling"""
        mock_session = Mock(spec=AsyncSession)
        mock_session.rollback = AsyncMock()
        
        async def integrity_violation_operation(session):
            raise IntegrityError("Check constraint 'positive_balance' failed", None, None)
        
        with pytest.raises(DataIntegrityError) as exc_info:
            await error_handler.handle_database_session_errors(
                mock_session,
                integrity_violation_operation,
                "test_integrity"
            )
        
        assert exc_info.value.error_code == "DATA_INTEGRITY_ERROR"
        assert "positive_balance" in exc_info.value.context["integrity_check"]
        mock_session.rollback.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_managed_session_operation_success(self, error_handler):
        """Test managed session operation with success"""
        mock_session = Mock(spec=AsyncSession)
        mock_session.commit = AsyncMock()
        
        async with error_handler.managed_session_operation(
            mock_session, 
            "test_managed_success"
        ) as session:
            # Simulate successful operation
            pass
        
        mock_session.commit.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_managed_session_operation_failure(self, error_handler):
        """Test managed session operation with failure"""
        mock_session = Mock(spec=AsyncSession)
        mock_session.rollback = AsyncMock()
        
        with pytest.raises(PointsSystemError):
            async with error_handler.managed_session_operation(
                mock_session,
                "test_managed_failure"
            ) as session:
                raise ValueError("Test error")
        
        mock_session.rollback.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_circuit_breaker_functionality(self, error_handler):
        """Test circuit breaker opens after multiple critical errors"""
        # Simulate multiple critical errors
        for i in range(6):
            error_handler._track_error(
                "test_operation",
                DataIntegrityError(message=f"Critical error {i}")
            )
        
        # Circuit breaker should be open
        assert error_handler._is_circuit_breaker_open()
        
        # Operation should fail with SystemOverloadError
        async def test_operation():
            return "success"
        
        with pytest.raises(SystemOverloadError) as exc_info:
            await error_handler.handle_operation_with_recovery(
                test_operation,
                "test_circuit_breaker"
            )
        
        assert exc_info.value.error_code == "SYSTEM_OVERLOAD"
    
    @pytest.mark.asyncio
    async def test_health_check(self, error_handler):
        """Test system health check functionality"""
        health_status = await error_handler.health_check()
        
        assert "status" in health_status
        assert "circuit_breaker_open" in health_status
        assert "error_counts" in health_status
        assert "timestamp" in health_status


class TestErrorResponseFormatting:
    """Test error response formatting for API"""
    
    def test_points_system_error_to_dict(self):
        """Test error serialization to dictionary"""
        error = InsufficientPointsError(
            user_id="user123",
            required_points=100,
            current_balance=50,
            operation_type="consume_points"
        )
        
        error_dict = error.to_dict()
        
        assert error_dict["error_code"] == "INSUFFICIENT_POINTS"
        assert error_dict["category"] == "business_logic"
        assert error_dict["severity"] == "low"
        assert "context" in error_dict
        assert error_dict["context"]["user_id"] == "user123"
        assert error_dict["context"]["required_points"] == 100
    
    def test_concurrency_error_user_message(self):
        """Test user-friendly error messages"""
        error = ConcurrencyConflictError(
            user_id="user123",
            operation_type="add_points"
        )
        
        assert "another operation" in error.user_message.lower()
        assert "try again" in error.user_message.lower()
    
    def test_database_connection_error_retry_after(self):
        """Test retry_after field in connection errors"""
        error = DatabaseConnectionError(retry_after=10.0)
        
        assert error.retry_after == 10.0
        assert error.severity.value == "high"
        
        error_dict = error.to_dict()
        assert error_dict["retry_after"] == 10.0


class TestErrorRecoveryStrategies:
    """Test error recovery strategies"""
    
    @pytest.mark.asyncio
    async def test_retry_with_different_error_types(self):
        """Test retry behavior with different error types"""
        transaction_manager = TransactionManager(
            RetryConfig(max_retries=3, base_delay=0.01)
        )
        
        # Test retryable errors
        retryable_errors = [
            OperationalError("Deadlock found", None, None),
            OperationalError("Lock wait timeout", None, None),
            DisconnectionError("Connection lost")
        ]
        
        for error in retryable_errors:
            call_count = 0
            
            async def failing_operation():
                nonlocal call_count
                call_count += 1
                if call_count <= 2:
                    raise error
                return "success"
            
            result = await transaction_manager.execute_with_retry(
                failing_operation,
                f"test_{type(error).__name__}"
            )
            
            assert result.success is True
            assert result.retry_count == 2
    
    @pytest.mark.asyncio
    async def test_non_retryable_errors(self):
        """Test that certain errors are not retried"""
        transaction_manager = TransactionManager(
            RetryConfig(max_retries=3, base_delay=0.01)
        )
        
        # Test non-retryable errors
        non_retryable_errors = [
            IntegrityError("Constraint violation", None, None),
        ]
        
        for error in non_retryable_errors:
            call_count = 0
            
            async def failing_operation():
                nonlocal call_count
                call_count += 1
                raise error
            
            result = await transaction_manager.execute_with_retry(
                failing_operation,
                f"test_{type(error).__name__}"
            )
            
            assert result.success is False
            assert result.retry_count == 0  # Should not retry
            assert call_count == 1  # Only called once