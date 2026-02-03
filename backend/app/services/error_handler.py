"""
Enhanced error handling for points system operations.

Provides graceful handling of database connection issues,
concurrency conflicts, and other system errors.
"""

import logging
import asyncio
from typing import Optional, Dict, Any, Callable, TypeVar, Awaitable
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import (
    IntegrityError, 
    OperationalError, 
    DisconnectionError,
    DatabaseError,
    StatementError
)

from .concurrency_exceptions import (
    PointsSystemError,
    ConcurrencyConflictError,
    DeadlockDetectedError,
    LockAcquisitionTimeoutError,
    DatabaseConnectionError,
    MaxRetriesExceededError,
    SystemOverloadError,
    DataIntegrityError,
    classify_database_error,
    handle_points_operation_error
)
from .transaction_manager import TransactionManager, RetryConfig

logger = logging.getLogger(__name__)

T = TypeVar('T')


class PointsErrorHandler:
    """
    Enhanced error handler for points system operations.
    
    Provides comprehensive error handling, classification, and recovery
    strategies for various types of failures in the points system.
    """
    
    def __init__(self, transaction_manager: Optional[TransactionManager] = None):
        self.transaction_manager = transaction_manager or TransactionManager()
        self._connection_pool_health = True
        self._last_health_check = 0
        self._error_counts = {}
        self._circuit_breaker_open = False
        self._circuit_breaker_reset_time = 0
    
    async def handle_operation_with_recovery(
        self,
        operation: Callable[[], Awaitable[T]],
        operation_name: str,
        user_id: Optional[str] = None,
        operation_type: Optional[str] = None,
        retry_config: Optional[RetryConfig] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> T:
        """
        Execute an operation with comprehensive error handling and recovery.
        
        Args:
            operation: The async operation to execute
            operation_name: Name for logging and error reporting
            user_id: User ID for context
            operation_type: Type of operation for error classification
            retry_config: Custom retry configuration
            context: Additional context for error handling
            
        Returns:
            Result of the operation
            
        Raises:
            PointsSystemError: Classified error with appropriate handling
        """
        # Check circuit breaker
        if self._is_circuit_breaker_open():
            raise SystemOverloadError(
                message="System is temporarily unavailable due to high error rate",
                retry_after=30.0
            )
        
        context = context or {}
        context.update({
            "user_id": user_id,
            "operation_type": operation_type,
            "operation_name": operation_name
        })
        
        try:
            # Execute operation with retry logic
            result = await self.transaction_manager.execute_with_retry(
                operation,
                operation_name,
                retry_config
            )
            
            if result.success:
                # Reset error counts on success
                self._reset_error_count(operation_name)
                return result.result
            else:
                # Handle retry exhaustion
                raise self._handle_retry_exhaustion(
                    result.error,
                    operation_name,
                    result.retry_count,
                    context
                )
                
        except PointsSystemError:
            # Already classified, re-raise
            raise
        except Exception as e:
            # Classify and handle unknown errors
            classified_error = handle_points_operation_error(
                e, user_id, operation_type, context
            )
            
            # Update error tracking
            self._track_error(operation_name, classified_error)
            
            # Log error details
            logger.error(
                f"Operation {operation_name} failed for user {user_id}: {classified_error}",
                extra={
                    "error_code": classified_error.error_code,
                    "category": classified_error.category.value,
                    "severity": classified_error.severity.value,
                    "context": context
                }
            )
            
            raise classified_error
    
    async def handle_database_session_errors(
        self,
        session: AsyncSession,
        operation: Callable[[AsyncSession], Awaitable[T]],
        operation_name: str,
        context: Optional[Dict[str, Any]] = None
    ) -> T:
        """
        Handle database session-specific errors with automatic recovery.
        
        Args:
            session: Database session
            operation: Operation that uses the session
            operation_name: Name for logging
            context: Additional context
            
        Returns:
            Result of the operation
        """
        context = context or {}
        
        try:
            return await operation(session)
            
        except DisconnectionError as e:
            logger.warning(f"Database disconnection in {operation_name}: {e}")
            
            # Attempt session recovery
            try:
                await session.rollback()
                # Session will be recreated by connection pool
                raise DatabaseConnectionError(
                    message="Database connection lost, operation will be retried",
                    original_error=e
                )
            except Exception as recovery_error:
                logger.error(f"Session recovery failed: {recovery_error}")
                raise DatabaseConnectionError(
                    message="Database connection could not be recovered",
                    original_error=e
                )
                
        except OperationalError as e:
            error_msg = str(e).lower()
            
            if "deadlock" in error_msg:
                logger.warning(f"Deadlock detected in {operation_name}: {e}")
                await session.rollback()
                raise DeadlockDetectedError(
                    operation_type=operation_name,
                    original_error=e
                )
            
            elif "lock wait timeout" in error_msg or "lock timeout" in error_msg:
                logger.warning(f"Lock timeout in {operation_name}: {e}")
                await session.rollback()
                raise LockAcquisitionTimeoutError(
                    operation_type=operation_name,
                    original_error=e
                )
            
            else:
                logger.error(f"Operational error in {operation_name}: {e}")
                await session.rollback()
                raise classify_database_error(e)
                
        except IntegrityError as e:
            logger.error(f"Integrity constraint violation in {operation_name}: {e}")
            await session.rollback()
            
            # Check for specific constraint violations
            error_msg = str(e).lower()
            if "positive_balance" in error_msg or "balance >= 0" in error_msg:
                raise DataIntegrityError(
                    message="Operation would result in negative balance",
                    integrity_check="positive_balance",
                    original_error=e
                )
            
            raise DataIntegrityError(
                message="Data integrity constraint violated",
                original_error=e
            )
            
        except Exception as e:
            logger.error(f"Unexpected error in {operation_name}: {e}")
            await session.rollback()
            raise handle_points_operation_error(e, context=context)
    
    @asynccontextmanager
    async def managed_session_operation(
        self,
        session: AsyncSession,
        operation_name: str,
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Context manager for database operations with automatic error handling.
        
        Args:
            session: Database session
            operation_name: Name for logging
            context: Additional context
        """
        try:
            yield session
            await session.commit()
            
        except Exception as e:
            await session.rollback()
            
            # Classify and re-raise
            classified_error = handle_points_operation_error(e, context=context)
            logger.error(
                f"Session operation {operation_name} failed: {classified_error}",
                extra={
                    "error_code": classified_error.error_code,
                    "context": context
                }
            )
            raise classified_error
    
    def _handle_retry_exhaustion(
        self,
        last_error: Exception,
        operation_name: str,
        retry_count: int,
        context: Dict[str, Any]
    ) -> PointsSystemError:
        """Handle the case where all retries have been exhausted"""
        
        # If the last error was already classified, wrap it
        if isinstance(last_error, PointsSystemError):
            return MaxRetriesExceededError(
                operation_name=operation_name,
                retry_count=retry_count,
                last_error=last_error
            )
        
        # Classify the last error and wrap it
        classified_error = handle_points_operation_error(
            last_error,
            user_id=context.get("user_id"),
            operation_type=context.get("operation_type"),
            context=context
        )
        
        return MaxRetriesExceededError(
            operation_name=operation_name,
            retry_count=retry_count,
            last_error=classified_error
        )
    
    def _track_error(self, operation_name: str, error: PointsSystemError):
        """Track error occurrences for circuit breaker logic"""
        current_time = asyncio.get_event_loop().time()
        
        if operation_name not in self._error_counts:
            self._error_counts[operation_name] = []
        
        # Add current error
        self._error_counts[operation_name].append({
            "timestamp": current_time,
            "error_code": error.error_code,
            "severity": error.severity.value
        })
        
        # Clean old errors (older than 5 minutes)
        cutoff_time = current_time - 300  # 5 minutes
        self._error_counts[operation_name] = [
            err for err in self._error_counts[operation_name]
            if err["timestamp"] > cutoff_time
        ]
        
        # Check if circuit breaker should open
        self._check_circuit_breaker(operation_name)
    
    def _reset_error_count(self, operation_name: str):
        """Reset error count for successful operations"""
        if operation_name in self._error_counts:
            self._error_counts[operation_name] = []
    
    def _check_circuit_breaker(self, operation_name: str):
        """Check if circuit breaker should open based on error rate"""
        if operation_name not in self._error_counts:
            return
        
        errors = self._error_counts[operation_name]
        current_time = asyncio.get_event_loop().time()
        
        # Count high-severity errors in the last minute
        recent_critical_errors = sum(
            1 for err in errors
            if (current_time - err["timestamp"]) < 60 and 
               err["severity"] in ["high", "critical"]
        )
        
        # Open circuit breaker if too many critical errors
        if recent_critical_errors >= 5:
            self._circuit_breaker_open = True
            self._circuit_breaker_reset_time = current_time + 60  # Reset after 1 minute
            logger.error(
                f"Circuit breaker opened for {operation_name} due to {recent_critical_errors} critical errors"
            )
    
    def _is_circuit_breaker_open(self) -> bool:
        """Check if circuit breaker is currently open"""
        if not self._circuit_breaker_open:
            return False
        
        current_time = asyncio.get_event_loop().time()
        if current_time >= self._circuit_breaker_reset_time:
            self._circuit_breaker_open = False
            logger.info("Circuit breaker reset")
            return False
        
        return True
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform system health check"""
        current_time = asyncio.get_event_loop().time()
        
        # Only check every 30 seconds
        if current_time - self._last_health_check < 30:
            return {"status": "cached", "healthy": self._connection_pool_health}
        
        self._last_health_check = current_time
        
        try:
            # Simple health check - could be expanded
            health_status = {
                "status": "healthy",
                "circuit_breaker_open": self._circuit_breaker_open,
                "error_counts": {
                    op: len(errors) for op, errors in self._error_counts.items()
                },
                "timestamp": current_time
            }
            
            self._connection_pool_health = True
            return health_status
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            self._connection_pool_health = False
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": current_time
            }


# Global error handler instance
error_handler = PointsErrorHandler()