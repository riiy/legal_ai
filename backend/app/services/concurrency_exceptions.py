"""
Concurrency-specific exception types for the points system.

Provides specific exception types for different error scenarios
to enable proper error handling and user feedback.
"""

from typing import Optional, Dict, Any
from enum import Enum


class ErrorSeverity(Enum):
    """Severity levels for different types of errors"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ErrorCategory(Enum):
    """Categories of errors for classification and handling"""
    CONCURRENCY = "concurrency"
    VALIDATION = "validation"
    RESOURCE = "resource"
    SYSTEM = "system"
    BUSINESS_LOGIC = "business_logic"


class PointsSystemError(Exception):
    """Base exception for all points system errors"""
    
    def __init__(
        self,
        message: str,
        error_code: str,
        category: ErrorCategory,
        severity: ErrorSeverity = ErrorSeverity.MEDIUM,
        user_message: Optional[str] = None,
        retry_after: Optional[float] = None,
        context: Optional[Dict[str, Any]] = None,
        original_error: Optional[Exception] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.category = category
        self.severity = severity
        self.user_message = user_message or self._generate_user_message()
        self.retry_after = retry_after
        self.context = context or {}
        self.original_error = original_error
    
    def _generate_user_message(self) -> str:
        """Generate a user-friendly message based on error type"""
        return "An error occurred while processing your request. Please try again."
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for API responses"""
        return {
            "error_code": self.error_code,
            "message": self.user_message,
            "category": self.category.value,
            "severity": self.severity.value,
            "retry_after": self.retry_after,
            "context": self.context
        }


class ConcurrencyConflictError(PointsSystemError):
    """Raised when concurrent operations conflict"""
    
    def __init__(
        self,
        message: str = "Concurrent operation conflict detected",
        user_id: Optional[str] = None,
        operation_type: Optional[str] = None,
        retry_after: float = 1.0,
        original_error: Optional[Exception] = None
    ):
        context = {}
        if user_id:
            context["user_id"] = user_id
        if operation_type:
            context["operation_type"] = operation_type
            
        super().__init__(
            message=message,
            error_code="CONCURRENCY_CONFLICT",
            category=ErrorCategory.CONCURRENCY,
            severity=ErrorSeverity.MEDIUM,
            retry_after=retry_after,
            context=context,
            original_error=original_error
        )
    
    def _generate_user_message(self) -> str:
        return "Your request is being processed by another operation. Please try again in a moment."


class DeadlockDetectedError(PointsSystemError):
    """Raised when a database deadlock is detected"""
    
    def __init__(
        self,
        message: str = "Database deadlock detected",
        user_id: Optional[str] = None,
        operation_type: Optional[str] = None,
        retry_after: float = 0.5,
        original_error: Optional[Exception] = None
    ):
        context = {}
        if user_id:
            context["user_id"] = user_id
        if operation_type:
            context["operation_type"] = operation_type
            
        super().__init__(
            message=message,
            error_code="DEADLOCK_DETECTED",
            category=ErrorCategory.CONCURRENCY,
            severity=ErrorSeverity.HIGH,
            retry_after=retry_after,
            context=context,
            original_error=original_error
        )
    
    def _generate_user_message(self) -> str:
        return "A temporary conflict occurred. The operation will be retried automatically."


class LockAcquisitionTimeoutError(PointsSystemError):
    """Raised when lock acquisition times out"""
    
    def __init__(
        self,
        message: str = "Lock acquisition timeout",
        user_id: Optional[str] = None,
        operation_type: Optional[str] = None,
        timeout_duration: Optional[float] = None,
        retry_after: float = 2.0,
        original_error: Optional[Exception] = None
    ):
        context = {}
        if user_id:
            context["user_id"] = user_id
        if operation_type:
            context["operation_type"] = operation_type
        if timeout_duration:
            context["timeout_duration"] = timeout_duration
            
        super().__init__(
            message=message,
            error_code="LOCK_TIMEOUT",
            category=ErrorCategory.CONCURRENCY,
            severity=ErrorSeverity.MEDIUM,
            retry_after=retry_after,
            context=context,
            original_error=original_error
        )
    
    def _generate_user_message(self) -> str:
        return "The system is currently busy. Please try again in a few seconds."


class DatabaseConnectionError(PointsSystemError):
    """Raised when database connection issues occur"""
    
    def __init__(
        self,
        message: str = "Database connection error",
        connection_info: Optional[str] = None,
        retry_after: float = 5.0,
        original_error: Optional[Exception] = None
    ):
        context = {}
        if connection_info:
            context["connection_info"] = connection_info
            
        super().__init__(
            message=message,
            error_code="DATABASE_CONNECTION_ERROR",
            category=ErrorCategory.SYSTEM,
            severity=ErrorSeverity.HIGH,
            retry_after=retry_after,
            context=context,
            original_error=original_error
        )
    
    def _generate_user_message(self) -> str:
        return "A temporary system issue occurred. Please try again in a few moments."


class InsufficientPointsError(PointsSystemError):
    """Raised when user has insufficient points for an operation"""
    
    def __init__(
        self,
        message: str = "Insufficient points",
        user_id: Optional[str] = None,
        required_points: Optional[int] = None,
        current_balance: Optional[int] = None,
        operation_type: Optional[str] = None
    ):
        context = {}
        if user_id:
            context["user_id"] = user_id
        if required_points is not None:
            context["required_points"] = required_points
        if current_balance is not None:
            context["current_balance"] = current_balance
        if operation_type:
            context["operation_type"] = operation_type
            
        super().__init__(
            message=message,
            error_code="INSUFFICIENT_POINTS",
            category=ErrorCategory.BUSINESS_LOGIC,
            severity=ErrorSeverity.LOW,
            context=context
        )
    
    def _generate_user_message(self) -> str:
        if hasattr(self, 'context'):
            required = self.context.get("required_points")
            current = self.context.get("current_balance")
            
            if required is not None and current is not None:
                return f"Insufficient points. You need {required} points but only have {current}."
        return "You don't have enough points for this operation."


class AccountNotFoundError(PointsSystemError):
    """Raised when a points account is not found"""
    
    def __init__(
        self,
        message: str = "Points account not found",
        user_id: Optional[str] = None,
        account_type: Optional[str] = None
    ):
        context = {}
        if user_id:
            context["user_id"] = user_id
        if account_type:
            context["account_type"] = account_type
            
        super().__init__(
            message=message,
            error_code="ACCOUNT_NOT_FOUND",
            category=ErrorCategory.VALIDATION,
            severity=ErrorSeverity.MEDIUM,
            context=context
        )
    
    def _generate_user_message(self) -> str:
        return "Your points account could not be found. Please contact support."


class InvalidOperationError(PointsSystemError):
    """Raised when an invalid operation is attempted"""
    
    def __init__(
        self,
        message: str = "Invalid operation",
        operation_type: Optional[str] = None,
        reason: Optional[str] = None
    ):
        context = {}
        if operation_type:
            context["operation_type"] = operation_type
        if reason:
            context["reason"] = reason
            
        super().__init__(
            message=message,
            error_code="INVALID_OPERATION",
            category=ErrorCategory.VALIDATION,
            severity=ErrorSeverity.LOW,
            context=context
        )
    
    def _generate_user_message(self) -> str:
        reason = self.context.get("reason")
        if reason:
            return f"Invalid operation: {reason}"
        return "The requested operation is not valid."


class MaxRetriesExceededError(PointsSystemError):
    """Raised when maximum retry attempts are exceeded"""
    
    def __init__(
        self,
        message: str = "Maximum retry attempts exceeded",
        operation_name: Optional[str] = None,
        retry_count: Optional[int] = None,
        last_error: Optional[Exception] = None
    ):
        context = {}
        if operation_name:
            context["operation_name"] = operation_name
        if retry_count is not None:
            context["retry_count"] = retry_count
        if last_error:
            context["last_error_type"] = type(last_error).__name__
            context["last_error_message"] = str(last_error)
            
        super().__init__(
            message=message,
            error_code="MAX_RETRIES_EXCEEDED",
            category=ErrorCategory.SYSTEM,
            severity=ErrorSeverity.HIGH,
            context=context,
            original_error=last_error
        )
    
    def _generate_user_message(self) -> str:
        return "The operation could not be completed after multiple attempts. Please try again later or contact support."


class SystemOverloadError(PointsSystemError):
    """Raised when the system is overloaded"""
    
    def __init__(
        self,
        message: str = "System overload detected",
        load_metric: Optional[str] = None,
        retry_after: float = 10.0
    ):
        context = {}
        if load_metric:
            context["load_metric"] = load_metric
            
        super().__init__(
            message=message,
            error_code="SYSTEM_OVERLOAD",
            category=ErrorCategory.RESOURCE,
            severity=ErrorSeverity.HIGH,
            retry_after=retry_after,
            context=context
        )
    
    def _generate_user_message(self) -> str:
        return "The system is currently experiencing high load. Please try again in a few minutes."


class DataIntegrityError(PointsSystemError):
    """Raised when data integrity issues are detected"""
    
    def __init__(
        self,
        message: str = "Data integrity error",
        user_id: Optional[str] = None,
        integrity_check: Optional[str] = None,
        expected_value: Optional[Any] = None,
        actual_value: Optional[Any] = None,
        original_error: Optional[Exception] = None
    ):
        context = {}
        if user_id:
            context["user_id"] = user_id
        if integrity_check:
            context["integrity_check"] = integrity_check
        if expected_value is not None:
            context["expected_value"] = expected_value
        if actual_value is not None:
            context["actual_value"] = actual_value
            
        super().__init__(
            message=message,
            error_code="DATA_INTEGRITY_ERROR",
            category=ErrorCategory.SYSTEM,
            severity=ErrorSeverity.CRITICAL,
            context=context,
            original_error=original_error
        )
    
    def _generate_user_message(self) -> str:
        return "A data consistency issue was detected. The operation has been cancelled for your protection. Please contact support."


# Utility functions for error handling

def classify_database_error(error: Exception) -> PointsSystemError:
    """
    Classify a database error and return appropriate PointsSystemError
    
    Args:
        error: The original database exception
        
    Returns:
        Appropriate PointsSystemError subclass
    """
    error_msg = str(error).lower()
    
    # Check for deadlock indicators
    if any(keyword in error_msg for keyword in [
        'deadlock', 'serialization failure', 'could not serialize'
    ]):
        return DeadlockDetectedError(original_error=error)
    
    # Check for lock timeout
    if any(keyword in error_msg for keyword in [
        'lock wait timeout', 'lock timeout', 'timeout waiting for lock'
    ]):
        return LockAcquisitionTimeoutError(original_error=error)
    
    # Check for connection issues
    if any(keyword in error_msg for keyword in [
        'connection', 'network', 'server has gone away', 'broken pipe',
        'connection reset', 'connection lost'
    ]):
        return DatabaseConnectionError(original_error=error)
    
    # Default to generic concurrency conflict
    return ConcurrencyConflictError(
        message=f"Database operation failed: {error}",
        original_error=error
    )


def handle_points_operation_error(
    error: Exception,
    user_id: Optional[str] = None,
    operation_type: Optional[str] = None,
    context: Optional[Dict[str, Any]] = None
) -> PointsSystemError:
    """
    Handle and classify points operation errors
    
    Args:
        error: The original exception
        user_id: ID of the user involved in the operation
        operation_type: Type of operation being performed
        context: Additional context information
        
    Returns:
        Appropriate PointsSystemError subclass
    """
    # If it's already a PointsSystemError, return as-is
    if isinstance(error, PointsSystemError):
        return error
    
    # Handle specific error types
    if "积分余额不足" in str(error) or "insufficient" in str(error).lower():
        return InsufficientPointsError(
            user_id=user_id,
            operation_type=operation_type
        )
    
    if "账户不存在" in str(error) or "not found" in str(error).lower():
        return AccountNotFoundError(
            user_id=user_id,
            account_type=context.get("account_type") if context else None
        )
    
    # Try to classify as database error
    try:
        return classify_database_error(error)
    except:
        # Fallback to generic error
        return PointsSystemError(
            message=f"Points operation failed: {error}",
            error_code="OPERATION_FAILED",
            category=ErrorCategory.SYSTEM,
            severity=ErrorSeverity.MEDIUM,
            context=context or {},
            original_error=error
        )