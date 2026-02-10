"""
Points Metrics Collector

Provides comprehensive metrics collection for points operations including
success rates, retry rates, response times, and balance discrepancy alerting.
"""

import time
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Literal
from dataclasses import dataclass, field
from collections import defaultdict, deque
import logging


@dataclass
class OperationMetrics:
    """Metrics for a single operation type"""
    total_operations: int = 0
    successful_operations: int = 0
    failed_operations: int = 0
    total_retry_attempts: int = 0
    total_response_time_ms: float = 0.0
    response_times: deque = field(default_factory=lambda: deque(maxlen=1000))  # Keep last 1000 response times
    error_counts: Dict[str, int] = field(default_factory=dict)
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage"""
        if self.total_operations == 0:
            return 0.0
        return (self.successful_operations / self.total_operations) * 100.0
    
    @property
    def failure_rate(self) -> float:
        """Calculate failure rate as percentage"""
        if self.total_operations == 0:
            return 0.0
        return (self.failed_operations / self.total_operations) * 100.0
    
    @property
    def retry_rate(self) -> float:
        """Calculate retry rate as percentage of operations that required retries"""
        if self.total_operations == 0:
            return 0.0
        return (self.total_retry_attempts / self.total_operations) * 100.0
    
    @property
    def average_response_time_ms(self) -> float:
        """Calculate average response time in milliseconds"""
        if self.total_operations == 0:
            return 0.0
        return self.total_response_time_ms / self.total_operations
    
    @property
    def p95_response_time_ms(self) -> float:
        """Calculate 95th percentile response time"""
        if not self.response_times:
            return 0.0
        sorted_times = sorted(self.response_times)
        index = int(len(sorted_times) * 0.95)
        return sorted_times[min(index, len(sorted_times) - 1)]
    
    @property
    def p99_response_time_ms(self) -> float:
        """Calculate 99th percentile response time"""
        if not self.response_times:
            return 0.0
        sorted_times = sorted(self.response_times)
        index = int(len(sorted_times) * 0.99)
        return sorted_times[min(index, len(sorted_times) - 1)]


@dataclass
class BalanceDiscrepancy:
    """Record of a balance discrepancy for alerting"""
    user_id: str
    account_type: Literal["user", "lawyer"]
    expected_balance: int
    actual_balance: int
    discrepancy_amount: int
    detected_at: datetime
    severity: Literal["warning", "critical"]
    context: Dict[str, Any] = field(default_factory=dict)


class PointsMetricsCollector:
    """
    Comprehensive metrics collector for points operations.
    
    Tracks success rates, retry rates, response times, and provides
    alerting for balance discrepancies and system issues.
    """
    
    def __init__(self, logger_name: str = "points_metrics"):
        """Initialize the metrics collector."""
        self.logger = logging.getLogger(logger_name)
        
        # Metrics storage
        self.operation_metrics: Dict[str, OperationMetrics] = defaultdict(OperationMetrics)
        self.balance_discrepancies: List[BalanceDiscrepancy] = []
        self.system_alerts: List[Dict[str, Any]] = []
        
        # Time-based metrics (sliding window)
        self.metrics_window_hours = 24
        self.hourly_metrics: Dict[str, Dict[str, OperationMetrics]] = defaultdict(
            lambda: defaultdict(OperationMetrics)
        )
        
        # Alert thresholds
        self.alert_thresholds = {
            "failure_rate_threshold": 10.0,  # Alert if failure rate > 10%
            "retry_rate_threshold": 20.0,    # Alert if retry rate > 20%
            "response_time_threshold_ms": 5000.0,  # Alert if avg response time > 5s
            "balance_discrepancy_threshold": 10,   # Alert if discrepancy > 10 points
            "critical_discrepancy_threshold": 100  # Critical alert if discrepancy > 100 points
        }
        
        # Configure logger
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
            self.logger.propagate = False
    
    def record_operation_start(
        self,
        operation_id: str,
        user_id: str,
        operation: Literal["add_points", "consume_points"],
        amount: int,
        transaction_type: str
    ) -> float:
        """
        Record the start of an operation and return start time.
        
        Returns:
            start_time: Timestamp for calculating response time
        """
        return time.time()
    
    def record_operation_success(
        self,
        operation_id: str,
        user_id: str,
        operation: Literal["add_points", "consume_points"],
        amount: int,
        transaction_type: str,
        start_time: float,
        retry_count: int = 0
    ) -> None:
        """Record successful completion of an operation."""
        response_time_ms = (time.time() - start_time) * 1000
        
        # Update overall metrics
        metrics = self.operation_metrics[operation]
        metrics.total_operations += 1
        metrics.successful_operations += 1
        metrics.total_retry_attempts += retry_count
        metrics.total_response_time_ms += response_time_ms
        metrics.response_times.append(response_time_ms)
        
        # Update hourly metrics
        hour_key = datetime.now().strftime("%Y-%m-%d-%H")
        hourly_metrics = self.hourly_metrics[hour_key][operation]
        hourly_metrics.total_operations += 1
        hourly_metrics.successful_operations += 1
        hourly_metrics.total_retry_attempts += retry_count
        hourly_metrics.total_response_time_ms += response_time_ms
        hourly_metrics.response_times.append(response_time_ms)
        
        # Check for alerts
        self._check_performance_alerts(operation, metrics)
        
        self.logger.info(
            f"Operation success recorded: {operation} for user {user_id}, "
            f"response_time: {response_time_ms:.2f}ms, retries: {retry_count}"
        )
    
    def record_operation_failure(
        self,
        operation_id: str,
        user_id: str,
        operation: Literal["add_points", "consume_points"],
        amount: int,
        transaction_type: str,
        error_type: str,
        error_message: str,
        start_time: float,
        retry_count: int = 0
    ) -> None:
        """Record failure of an operation."""
        response_time_ms = (time.time() - start_time) * 1000
        
        # Update overall metrics
        metrics = self.operation_metrics[operation]
        metrics.total_operations += 1
        metrics.failed_operations += 1
        metrics.total_retry_attempts += retry_count
        metrics.total_response_time_ms += response_time_ms
        metrics.response_times.append(response_time_ms)
        metrics.error_counts[error_type] = metrics.error_counts.get(error_type, 0) + 1
        
        # Update hourly metrics
        hour_key = datetime.now().strftime("%Y-%m-%d-%H")
        hourly_metrics = self.hourly_metrics[hour_key][operation]
        hourly_metrics.total_operations += 1
        hourly_metrics.failed_operations += 1
        hourly_metrics.total_retry_attempts += retry_count
        hourly_metrics.total_response_time_ms += response_time_ms
        hourly_metrics.response_times.append(response_time_ms)
        hourly_metrics.error_counts[error_type] = hourly_metrics.error_counts.get(error_type, 0) + 1
        
        # Check for alerts
        self._check_performance_alerts(operation, metrics)
        
        self.logger.warning(
            f"Operation failure recorded: {operation} for user {user_id}, "
            f"error: {error_type}, response_time: {response_time_ms:.2f}ms, retries: {retry_count}"
        )
    
    def record_balance_discrepancy(
        self,
        user_id: str,
        account_type: Literal["user", "lawyer"],
        expected_balance: int,
        actual_balance: int,
        transaction_sum: int,
        context: Optional[Dict[str, Any]] = None
    ) -> None:
        """Record and alert on balance discrepancies."""
        discrepancy_amount = abs(expected_balance - actual_balance)
        
        # Determine severity
        if discrepancy_amount >= self.alert_thresholds["critical_discrepancy_threshold"]:
            severity = "critical"
        elif discrepancy_amount >= self.alert_thresholds["balance_discrepancy_threshold"]:
            severity = "warning"
        else:
            # Below threshold, just log for tracking
            severity = "warning"
        
        discrepancy = BalanceDiscrepancy(
            user_id=user_id,
            account_type=account_type,
            expected_balance=expected_balance,
            actual_balance=actual_balance,
            discrepancy_amount=discrepancy_amount,
            detected_at=datetime.now(),
            severity=severity,
            context=context or {}
        )
        
        self.balance_discrepancies.append(discrepancy)
        
        # Alert based on severity
        if severity == "critical":
            self._trigger_critical_alert(
                "CRITICAL_BALANCE_DISCREPANCY",
                f"Critical balance discrepancy detected for {account_type} {user_id}: "
                f"expected {expected_balance}, actual {actual_balance}, "
                f"discrepancy {discrepancy_amount}",
                {
                    "user_id": user_id,
                    "account_type": account_type,
                    "discrepancy_amount": discrepancy_amount,
                    "expected_balance": expected_balance,
                    "actual_balance": actual_balance
                }
            )
        else:
            self.logger.warning(
                f"Balance discrepancy detected for {account_type} {user_id}: "
                f"expected {expected_balance}, actual {actual_balance}, "
                f"discrepancy {discrepancy_amount}"
            )
    
    def get_operation_metrics(self, operation: Optional[str] = None) -> Dict[str, Any]:
        """Get current operation metrics."""
        if operation:
            metrics = self.operation_metrics[operation]
            return {
                "operation": operation,
                "total_operations": metrics.total_operations,
                "success_rate": metrics.success_rate,
                "failure_rate": metrics.failure_rate,
                "retry_rate": metrics.retry_rate,
                "average_response_time_ms": metrics.average_response_time_ms,
                "p95_response_time_ms": metrics.p95_response_time_ms,
                "p99_response_time_ms": metrics.p99_response_time_ms,
                "error_counts": dict(metrics.error_counts)
            }
        else:
            return {
                op: {
                    "total_operations": metrics.total_operations,
                    "success_rate": metrics.success_rate,
                    "failure_rate": metrics.failure_rate,
                    "retry_rate": metrics.retry_rate,
                    "average_response_time_ms": metrics.average_response_time_ms,
                    "p95_response_time_ms": metrics.p95_response_time_ms,
                    "p99_response_time_ms": metrics.p99_response_time_ms,
                    "error_counts": dict(metrics.error_counts)
                }
                for op, metrics in self.operation_metrics.items()
            }
    
    def get_hourly_metrics(self, hours_back: int = 24) -> Dict[str, Any]:
        """Get metrics for the last N hours."""
        now = datetime.now()
        hourly_data = {}
        
        for i in range(hours_back):
            hour = now - timedelta(hours=i)
            hour_key = hour.strftime("%Y-%m-%d-%H")
            
            if hour_key in self.hourly_metrics:
                hourly_data[hour_key] = {
                    op: {
                        "total_operations": metrics.total_operations,
                        "success_rate": metrics.success_rate,
                        "failure_rate": metrics.failure_rate,
                        "retry_rate": metrics.retry_rate,
                        "average_response_time_ms": metrics.average_response_time_ms
                    }
                    for op, metrics in self.hourly_metrics[hour_key].items()
                }
            else:
                hourly_data[hour_key] = {}
        
        return hourly_data
    
    def get_balance_discrepancies(
        self, 
        hours_back: int = 24,
        severity: Optional[Literal["warning", "critical"]] = None
    ) -> List[Dict[str, Any]]:
        """Get balance discrepancies from the last N hours."""
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        
        filtered_discrepancies = [
            d for d in self.balance_discrepancies
            if d.detected_at >= cutoff_time and (severity is None or d.severity == severity)
        ]
        
        return [
            {
                "user_id": d.user_id,
                "account_type": d.account_type,
                "expected_balance": d.expected_balance,
                "actual_balance": d.actual_balance,
                "discrepancy_amount": d.discrepancy_amount,
                "detected_at": d.detected_at.isoformat(),
                "severity": d.severity,
                "context": d.context
            }
            for d in filtered_discrepancies
        ]
    
    def get_system_health_summary(self) -> Dict[str, Any]:
        """Get overall system health summary."""
        total_operations = sum(m.total_operations for m in self.operation_metrics.values())
        total_successful = sum(m.successful_operations for m in self.operation_metrics.values())
        total_failed = sum(m.failed_operations for m in self.operation_metrics.values())
        total_retries = sum(m.total_retry_attempts for m in self.operation_metrics.values())
        
        overall_success_rate = (total_successful / total_operations * 100.0) if total_operations > 0 else 0.0
        overall_retry_rate = (total_retries / total_operations * 100.0) if total_operations > 0 else 0.0
        
        recent_discrepancies = len(self.get_balance_discrepancies(hours_back=1))
        critical_discrepancies = len(self.get_balance_discrepancies(hours_back=24, severity="critical"))
        
        return {
            "total_operations": total_operations,
            "overall_success_rate": overall_success_rate,
            "overall_retry_rate": overall_retry_rate,
            "recent_discrepancies_1h": recent_discrepancies,
            "critical_discrepancies_24h": critical_discrepancies,
            "active_alerts": len(self.system_alerts),
            "operation_breakdown": self.get_operation_metrics()
        }
    
    def _check_performance_alerts(self, operation: str, metrics: OperationMetrics) -> None:
        """Check if performance metrics exceed alert thresholds."""
        alerts = []
        
        # Check failure rate
        if metrics.failure_rate > self.alert_thresholds["failure_rate_threshold"]:
            alerts.append({
                "type": "HIGH_FAILURE_RATE",
                "operation": operation,
                "current_value": metrics.failure_rate,
                "threshold": self.alert_thresholds["failure_rate_threshold"],
                "message": f"High failure rate for {operation}: {metrics.failure_rate:.2f}%"
            })
        
        # Check retry rate
        if metrics.retry_rate > self.alert_thresholds["retry_rate_threshold"]:
            alerts.append({
                "type": "HIGH_RETRY_RATE",
                "operation": operation,
                "current_value": metrics.retry_rate,
                "threshold": self.alert_thresholds["retry_rate_threshold"],
                "message": f"High retry rate for {operation}: {metrics.retry_rate:.2f}%"
            })
        
        # Check response time
        if metrics.average_response_time_ms > self.alert_thresholds["response_time_threshold_ms"]:
            alerts.append({
                "type": "HIGH_RESPONSE_TIME",
                "operation": operation,
                "current_value": metrics.average_response_time_ms,
                "threshold": self.alert_thresholds["response_time_threshold_ms"],
                "message": f"High response time for {operation}: {metrics.average_response_time_ms:.2f}ms"
            })
        
        # Log alerts
        for alert in alerts:
            self.logger.warning(f"Performance alert: {alert['message']}")
            self.system_alerts.append({
                **alert,
                "timestamp": datetime.now().isoformat()
            })
    
    def _trigger_critical_alert(
        self, 
        alert_type: str, 
        message: str, 
        context: Dict[str, Any]
    ) -> None:
        """Trigger a critical system alert."""
        alert = {
            "type": alert_type,
            "message": message,
            "context": context,
            "timestamp": datetime.now().isoformat(),
            "severity": "critical"
        }
        
        self.system_alerts.append(alert)
        self.logger.error(f"CRITICAL ALERT: {message}")
        
        # In a production system, this would also:
        # - Send notifications to administrators
        # - Trigger monitoring system alerts
        # - Potentially trigger automated responses
    
    def cleanup_old_data(self, hours_to_keep: int = 168) -> None:  # Default: keep 1 week
        """Clean up old metrics data to prevent memory growth."""
        cutoff_time = datetime.now() - timedelta(hours=hours_to_keep)
        
        # Clean up balance discrepancies
        self.balance_discrepancies = [
            d for d in self.balance_discrepancies
            if d.detected_at >= cutoff_time
        ]
        
        # Clean up system alerts
        self.system_alerts = [
            a for a in self.system_alerts
            if datetime.fromisoformat(a["timestamp"]) >= cutoff_time
        ]
        
        # Clean up hourly metrics
        cutoff_hour_key = cutoff_time.strftime("%Y-%m-%d-%H")
        hours_to_remove = [
            hour_key for hour_key in self.hourly_metrics.keys()
            if hour_key < cutoff_hour_key
        ]
        
        for hour_key in hours_to_remove:
            del self.hourly_metrics[hour_key]
        
        self.logger.info(f"Cleaned up metrics data older than {hours_to_keep} hours")


# Global metrics collector instance
points_metrics_collector = PointsMetricsCollector()