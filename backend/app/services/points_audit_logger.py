"""
Points Audit Logger

Provides comprehensive logging for all points operations including
operation start, success, and failure logging with structured data.
"""

import logging
import json
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional, Literal
from sqlalchemy.ext.asyncio import AsyncSession


class PointsAuditLogger:
    """
    Comprehensive audit logger for points operations.
    
    Logs all operation attempts, successes, and failures with structured
    data for debugging, monitoring, and compliance purposes.
    """
    
    def __init__(self, logger_name: str = "points_audit"):
        """Initialize the audit logger with structured logging."""
        self.logger = logging.getLogger(logger_name)
        
        # Ensure logger is configured for structured logging
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
            self.logger.propagate = False
    
    async def log_operation_start(
        self,
        user_id: str,
        operation: Literal["add_points", "consume_points"],
        amount: int,
        transaction_type: str,
        reference_id: Optional[str] = None,
        description: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Log the start of a points operation.
        
        Args:
            user_id: The user or lawyer ID
            operation: Type of operation (add_points or consume_points)
            amount: Amount of points involved
            transaction_type: Type of transaction (e.g., 'register', 'checkin')
            reference_id: Optional reference ID (e.g., case_id, invitation_code)
            description: Human-readable description
            context: Additional context data
            
        Returns:
            operation_id: Unique identifier for tracking this operation
        """
        operation_id = str(uuid.uuid4())
        
        log_data = {
            "event": "operation_start",
            "operation_id": operation_id,
            "user_id": user_id,
            "operation": operation,
            "amount": amount,
            "transaction_type": transaction_type,
            "reference_id": reference_id,
            "description": description,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "context": context or {}
        }
        
        self.logger.info(
            f"Points operation started: {operation} for user {user_id}",
            extra={"audit_data": log_data}
        )
        
        return operation_id
    
    async def log_operation_success(
        self,
        operation_id: str,
        user_id: str,
        operation: Literal["add_points", "consume_points"],
        amount: int,
        balance_before: int,
        balance_after: int,
        transaction_id: str,
        transaction_type: str,
        reference_id: Optional[str] = None,
        description: Optional[str] = None,
        retry_count: int = 0,
        execution_time_ms: Optional[float] = None
    ) -> None:
        """
        Log successful completion of a points operation.
        
        Args:
            operation_id: The operation ID from log_operation_start
            user_id: The user or lawyer ID
            operation: Type of operation
            amount: Amount of points processed
            balance_before: Balance before the operation
            balance_after: Balance after the operation
            transaction_id: Database transaction record ID
            transaction_type: Type of transaction
            reference_id: Optional reference ID
            description: Human-readable description
            retry_count: Number of retries that occurred
            execution_time_ms: Total execution time in milliseconds
        """
        log_data = {
            "event": "operation_success",
            "operation_id": operation_id,
            "user_id": user_id,
            "operation": operation,
            "amount": amount,
            "balance_before": balance_before,
            "balance_after": balance_after,
            "balance_change": balance_after - balance_before,
            "transaction_id": transaction_id,
            "transaction_type": transaction_type,
            "reference_id": reference_id,
            "description": description,
            "retry_count": retry_count,
            "execution_time_ms": execution_time_ms,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        self.logger.info(
            f"Points operation completed successfully: {operation} for user {user_id}, "
            f"balance: {balance_before} -> {balance_after}",
            extra={"audit_data": log_data}
        )
    
    async def log_operation_failure(
        self,
        operation_id: str,
        user_id: str,
        operation: Literal["add_points", "consume_points"],
        amount: int,
        error: Exception,
        error_type: str,
        transaction_type: str,
        reference_id: Optional[str] = None,
        description: Optional[str] = None,
        retry_count: int = 0,
        will_retry: bool = False,
        execution_time_ms: Optional[float] = None,
        balance_before: Optional[int] = None
    ) -> None:
        """
        Log failure of a points operation.
        
        Args:
            operation_id: The operation ID from log_operation_start
            user_id: The user or lawyer ID
            operation: Type of operation
            amount: Amount of points that was attempted
            error: The exception that occurred
            error_type: Classification of error (e.g., 'insufficient_points', 'deadlock')
            transaction_type: Type of transaction
            reference_id: Optional reference ID
            description: Human-readable description
            retry_count: Number of retries attempted so far
            will_retry: Whether the operation will be retried
            execution_time_ms: Execution time before failure
            balance_before: Balance before the failed operation (if available)
        """
        log_data = {
            "event": "operation_failure",
            "operation_id": operation_id,
            "user_id": user_id,
            "operation": operation,
            "amount": amount,
            "error_type": error_type,
            "error_message": str(error),
            "error_class": error.__class__.__name__,
            "transaction_type": transaction_type,
            "reference_id": reference_id,
            "description": description,
            "retry_count": retry_count,
            "will_retry": will_retry,
            "execution_time_ms": execution_time_ms,
            "balance_before": balance_before,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        log_level = logging.WARNING if will_retry else logging.ERROR
        self.logger.log(
            log_level,
            f"Points operation failed: {operation} for user {user_id}, "
            f"error: {error_type} - {str(error)}, retry_count: {retry_count}",
            extra={"audit_data": log_data}
        )
    
    async def log_retry_attempt(
        self,
        operation_id: str,
        user_id: str,
        operation: Literal["add_points", "consume_points"],
        retry_count: int,
        delay_ms: float,
        reason: str
    ) -> None:
        """
        Log a retry attempt for a points operation.
        
        Args:
            operation_id: The operation ID being retried
            user_id: The user or lawyer ID
            operation: Type of operation
            retry_count: Current retry attempt number
            delay_ms: Delay before this retry in milliseconds
            reason: Reason for the retry (e.g., 'deadlock_detected')
        """
        log_data = {
            "event": "retry_attempt",
            "operation_id": operation_id,
            "user_id": user_id,
            "operation": operation,
            "retry_count": retry_count,
            "delay_ms": delay_ms,
            "reason": reason,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        self.logger.info(
            f"Retrying points operation: {operation} for user {user_id}, "
            f"attempt {retry_count}, delay {delay_ms}ms, reason: {reason}",
            extra={"audit_data": log_data}
        )
    
    async def log_balance_discrepancy(
        self,
        user_id: str,
        account_type: Literal["user", "lawyer"],
        expected_balance: int,
        actual_balance: int,
        transaction_sum: int,
        discrepancy_amount: int,
        context: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Log detection of balance discrepancies for monitoring and alerting.
        
        Args:
            user_id: The user or lawyer ID
            account_type: Type of account (user or lawyer)
            expected_balance: Expected balance based on transactions
            actual_balance: Actual balance in database
            transaction_sum: Sum of all transaction amounts
            discrepancy_amount: Difference between expected and actual
            context: Additional context about the discrepancy
        """
        log_data = {
            "event": "balance_discrepancy",
            "user_id": user_id,
            "account_type": account_type,
            "expected_balance": expected_balance,
            "actual_balance": actual_balance,
            "transaction_sum": transaction_sum,
            "discrepancy_amount": discrepancy_amount,
            "context": context or {},
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "severity": "critical" if abs(discrepancy_amount) > 100 else "warning"
        }
        
        self.logger.error(
            f"Balance discrepancy detected for {account_type} {user_id}: "
            f"expected {expected_balance}, actual {actual_balance}, "
            f"discrepancy {discrepancy_amount}",
            extra={"audit_data": log_data}
        )
    
    async def log_system_event(
        self,
        event_type: str,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        severity: Literal["info", "warning", "error", "critical"] = "info"
    ) -> None:
        """
        Log system-level events related to points operations.
        
        Args:
            event_type: Type of system event (e.g., 'startup', 'shutdown', 'maintenance')
            message: Human-readable message
            context: Additional context data
            severity: Severity level of the event
        """
        log_data = {
            "event": "system_event",
            "event_type": event_type,
            "message": message,
            "context": context or {},
            "severity": severity,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        log_level = getattr(logging, severity.upper())
        self.logger.log(
            log_level,
            f"Points system event: {event_type} - {message}",
            extra={"audit_data": log_data}
        )


# Global audit logger instance
points_audit_logger = PointsAuditLogger()