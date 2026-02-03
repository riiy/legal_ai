"""
Transaction Manager for Points System

Handles retry logic, deadlock detection, and transaction management
for points operations to prevent race conditions.
"""

import asyncio
import logging
import random
from typing import Callable, Any, Optional, Dict, TypeVar, Awaitable
from dataclasses import dataclass
from enum import Enum
from sqlalchemy.exc import (
    IntegrityError, 
    OperationalError, 
    DisconnectionError,
    DatabaseError
)
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

T = TypeVar('T')


class RetryReason(Enum):
    """Reasons for retrying operations"""
    DEADLOCK = "deadlock"
    LOCK_TIMEOUT = "lock_timeout"
    CONNECTION_ERROR = "connection_error"
    INTEGRITY_ERROR = "integrity_error"
    UNKNOWN_ERROR = "unknown_error"


@dataclass
class RetryConfig:
    """Configuration for retry mechanism"""
    max_retries: int = 3
    base_delay: float = 0.1  # 100ms
    backoff_factor: float = 2.0
    max_delay: float = 5.0
    jitter: bool = True  # Add randomization to prevent thundering herd
    retry_on_integrity_error: bool = False  # Whether to retry on integrity errors
    
    def calculate_delay(self, attempt: int) -> float:
        """Calculate delay for given attempt with exponential backoff"""
        delay = min(
            self.base_delay * (self.backoff_factor ** attempt),
            self.max_delay
        )
        
        if self.jitter:
            # Add jitter: 50% to 150% of calculated delay
            delay *= (0.5 + random.random())
        
        return delay


@dataclass
class OperationResult:
    """Result of a transaction operation"""
    success: bool
    result: Any = None
    error: Optional[Exception] = None
    retry_count: int = 0
    total_duration: float = 0.0
    retry_reasons: list[RetryReason] = None
    
    def __post_init__(self):
        if self.retry_reasons is None:
            self.retry_reasons = []


class ConcurrencyError(Exception):
    """Base exception for concurrency-related errors"""
    def __init__(self, message: str, retry_reason: RetryReason, original_error: Exception = None):
        super().__init__(message)
        self.retry_reason = retry_reason
        self.original_error = original_error


class DeadlockError(ConcurrencyError):
    """Raised when a database deadlock is detected"""
    def __init__(self, original_error: Exception):
        super().__init__(
            "Database deadlock detected",
            RetryReason.DEADLOCK,
            original_error
        )


class LockTimeoutError(ConcurrencyError):
    """Raised when lock acquisition times out"""
    def __init__(self, original_error: Exception):
        super().__init__(
            "Lock acquisition timeout",
            RetryReason.LOCK_TIMEOUT,
            original_error
        )


class ConnectionError(ConcurrencyError):
    """Raised when database connection issues occur"""
    def __init__(self, original_error: Exception):
        super().__init__(
            "Database connection error",
            RetryReason.CONNECTION_ERROR,
            original_error
        )


class MaxRetriesExceededError(Exception):
    """Raised when maximum retry attempts are exceeded"""
    def __init__(self, operation_name: str, retry_count: int, last_error: Exception):
        self.operation_name = operation_name
        self.retry_count = retry_count
        self.last_error = last_error
        super().__init__(
            f"Operation '{operation_name}' failed after {retry_count} retries. "
            f"Last error: {last_error}"
        )


class TransactionManager:
    """
    Manages database transactions with retry logic and deadlock detection.
    
    Provides exponential backoff retry mechanism for handling concurrency
    conflicts, deadlocks, and other transient database errors.
    """
    
    def __init__(self, default_config: Optional[RetryConfig] = None):
        self.default_config = default_config or RetryConfig()
        self._operation_counter = 0
    
    def _classify_error(self, error: Exception) -> RetryReason:
        """Classify database errors to determine retry strategy"""
        error_msg = str(error).lower()
        
        # Check for deadlock indicators
        if any(keyword in error_msg for keyword in [
            'deadlock', 'lock wait timeout', 'lock timeout',
            'serialization failure', 'could not serialize'
        ]):
            if 'deadlock' in error_msg:
                return RetryReason.DEADLOCK
            else:
                return RetryReason.LOCK_TIMEOUT
        
        # Check for connection issues
        if isinstance(error, (DisconnectionError, ConnectionError)) or any(
            keyword in error_msg for keyword in [
                'connection', 'network', 'timeout', 'broken pipe',
                'connection reset', 'server has gone away'
            ]
        ):
            return RetryReason.CONNECTION_ERROR
        
        # Check for integrity constraint violations
        if isinstance(error, IntegrityError):
            return RetryReason.INTEGRITY_ERROR
        
        return RetryReason.UNKNOWN_ERROR
    
    def _should_retry(self, error: Exception, attempt: int, config: RetryConfig) -> bool:
        """Determine if an operation should be retried based on error type"""
        if attempt >= config.max_retries:
            return False
        
        retry_reason = self._classify_error(error)
        
        # Always retry deadlocks and lock timeouts
        if retry_reason in [RetryReason.DEADLOCK, RetryReason.LOCK_TIMEOUT]:
            return True
        
        # Retry connection errors
        if retry_reason == RetryReason.CONNECTION_ERROR:
            return True
        
        # Check integrity errors based on config
        if retry_reason == RetryReason.INTEGRITY_ERROR:
            return config.retry_on_integrity_error
        
        # For unknown errors, don't retry (changed from retry once)
        return False
    
    def _create_concurrency_error(self, error: Exception) -> ConcurrencyError:
        """Create appropriate concurrency error based on original error"""
        retry_reason = self._classify_error(error)
        
        if retry_reason == RetryReason.DEADLOCK:
            return DeadlockError(error)
        elif retry_reason == RetryReason.LOCK_TIMEOUT:
            return LockTimeoutError(error)
        elif retry_reason == RetryReason.CONNECTION_ERROR:
            return ConnectionError(error)
        else:
            return ConcurrencyError(
                f"Database operation failed: {error}",
                retry_reason,
                error
            )
    
    async def execute_with_retry(
        self,
        operation: Callable[[], Awaitable[T]],
        operation_name: str = None,
        config: Optional[RetryConfig] = None
    ) -> OperationResult:
        """
        Execute an operation with retry logic and exponential backoff.
        
        Args:
            operation: Async function to execute
            operation_name: Name for logging and error reporting
            config: Retry configuration (uses default if not provided)
        
        Returns:
            OperationResult with success status, result, and retry information
        """
        config = config or self.default_config
        operation_name = operation_name or f"operation_{self._operation_counter}"
        self._operation_counter += 1
        
        start_time = asyncio.get_event_loop().time()
        retry_reasons = []
        last_error = None
        
        for attempt in range(config.max_retries + 1):
            try:
                logger.debug(
                    f"Executing {operation_name}, attempt {attempt + 1}/{config.max_retries + 1}"
                )
                
                result = await operation()
                
                total_duration = asyncio.get_event_loop().time() - start_time
                
                if attempt > 0:
                    logger.info(
                        f"Operation {operation_name} succeeded after {attempt} retries "
                        f"in {total_duration:.3f}s"
                    )
                
                return OperationResult(
                    success=True,
                    result=result,
                    retry_count=attempt,
                    total_duration=total_duration,
                    retry_reasons=retry_reasons
                )
                
            except Exception as error:
                last_error = error
                retry_reason = self._classify_error(error)
                retry_reasons.append(retry_reason)
                
                logger.warning(
                    f"Operation {operation_name} failed on attempt {attempt + 1}: "
                    f"{error} (reason: {retry_reason.value})"
                )
                
                if not self._should_retry(error, attempt, config):
                    # Don't retry, exit immediately
                    total_duration = asyncio.get_event_loop().time() - start_time
                    logger.error(
                        f"Operation {operation_name} failed after {attempt} retries "
                        f"in {total_duration:.3f}s. Last error: {last_error}"
                    )
                    
                    return OperationResult(
                        success=False,
                        error=MaxRetriesExceededError(operation_name, attempt, last_error),
                        retry_count=attempt,
                        total_duration=total_duration,
                        retry_reasons=retry_reasons
                    )
                
                # Calculate and apply delay before retry
                if attempt < config.max_retries:
                    delay = config.calculate_delay(attempt)
                    logger.debug(
                        f"Retrying {operation_name} in {delay:.3f}s "
                        f"(attempt {attempt + 1}/{config.max_retries})"
                    )
                    await asyncio.sleep(delay)
        
        # All retries exhausted
        total_duration = asyncio.get_event_loop().time() - start_time
        
        logger.error(
            f"Operation {operation_name} failed after {config.max_retries} retries "
            f"in {total_duration:.3f}s. Last error: {last_error}"
        )
        
        return OperationResult(
            success=False,
            error=MaxRetriesExceededError(operation_name, config.max_retries, last_error),
            retry_count=config.max_retries,
            total_duration=total_duration,
            retry_reasons=retry_reasons
        )
    
    async def handle_deadlock(self, exception: Exception, retry_count: int) -> bool:
        """
        Handle deadlock detection and determine if retry should occur.
        
        Args:
            exception: The exception that occurred
            retry_count: Current retry attempt number
        
        Returns:
            True if operation should be retried, False otherwise
        """
        retry_reason = self._classify_error(exception)
        
        if retry_reason == RetryReason.DEADLOCK:
            logger.warning(
                f"Deadlock detected on attempt {retry_count + 1}: {exception}"
            )
            return True
        
        if retry_reason == RetryReason.LOCK_TIMEOUT:
            logger.warning(
                f"Lock timeout detected on attempt {retry_count + 1}: {exception}"
            )
            return True
        
        return False
    
    async def execute_in_transaction(
        self,
        session: AsyncSession,
        operation: Callable[[AsyncSession], Awaitable[T]],
        operation_name: str = None,
        config: Optional[RetryConfig] = None
    ) -> OperationResult:
        """
        Execute an operation within a database transaction with retry logic.
        
        Args:
            session: Database session
            operation: Function that takes a session and returns a result
            operation_name: Name for logging
            config: Retry configuration
        
        Returns:
            OperationResult with transaction handling
        """
        async def transaction_operation() -> T:
            try:
                result = await operation(session)
                await session.commit()
                return result
            except Exception as e:
                await session.rollback()
                raise
        
        return await self.execute_with_retry(
            transaction_operation,
            operation_name,
            config
        )


# Global transaction manager instance
transaction_manager = TransactionManager()