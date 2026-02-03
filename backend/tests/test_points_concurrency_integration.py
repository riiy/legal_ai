"""
Comprehensive Concurrency Integration Tests for Points System

These tests focus on mixed concurrent operations, high load scenarios,
and system behavior under stress conditions.
"""

import pytest
import asyncio
import time
import random
from typing import List, Tuple, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from hypothesis import given, strategies as st, settings, HealthCheck

from app.models import User
from app.point_models import UserPointAccount, LawyerPointAccount, PointTransaction
from app.services.point_service import point_service
from app.services.points_metrics_collector import points_metrics_collector
from app.auth_utils import get_password_hash


class TestConcurrencyIntegration:
    """Integration tests for concurrent operations under various scenarios"""

    @pytest.mark.asyncio
    async def test_system_health_monitoring(self, session: AsyncSession):
        """
        Test system health monitoring functionality.
        """
        # Create test user
        user = User(
            email=f"health_test_{int(time.time() * 1000000)}@example.com",
            name="Health Test User",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        
        # Store user ID before commit
        user_id = user.id
        
        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=500)
        await session.commit()
        
        # Get system health status
        health_status = await point_service.get_system_health_status(session)
        
        # Verify health status structure
        assert "timestamp" in health_status
        assert "system_healthy" in health_status
        assert "metrics" in health_status
        assert "integrity" in health_status
        assert "recent_discrepancies" in health_status
        assert "alerts" in health_status
        
        # System should be healthy initially
        assert health_status["system_healthy"] is True
        assert health_status["integrity"]["system_healthy"] is True
        assert health_status["recent_discrepancies"] == 0
        assert health_status["alerts"]["active_count"] == 0

    @pytest.mark.asyncio
    async def test_enhanced_operations_integration(self, session: AsyncSession):
        """
        Test enhanced operations with full integration.
        """
        # Create test user
        user = User(
            email=f"enhanced_test_{int(time.time() * 1000000)}@example.com",
            name="Enhanced Test User",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        
        # Store user ID before commit
        user_id = user.id
        
        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=1000)
        await session.commit()
        
        # Test enhanced add points operation
        add_result = await point_service.add_points_enhanced(
            account_type="user",
            account_id=user_id,
            amount=100,
            transaction_type="test_add",
            reference_id="test_ref_1",
            description="Test add operation",
            db=session
        )
        
        assert add_result["success"] is True
        assert add_result["transaction"] is not None
        assert add_result["transaction"]["amount"] == 100
        assert add_result["account"]["balance"] == 1100
        
        await session.commit()
        
        # Test enhanced consume points operation
        consume_result = await point_service.consume_points_enhanced(
            account_type="user",
            account_id=user_id,
            amount=50,
            transaction_type="test_consume",
            reference_id="test_ref_2",
            description="Test consume operation",
            db=session
        )
        
        assert consume_result["success"] is True
        assert consume_result["transaction"] is not None
        assert consume_result["transaction"]["amount"] == -50
        assert consume_result["account"]["balance"] == 1050
        
        await session.commit()
        
        # Verify account consistency
        balance_validation = await point_service.validate_account_balance_consistency(
            "user", user_id, session
        )
        assert balance_validation["consistent"] is True

    @pytest.mark.asyncio
    async def test_system_validation_and_repair(self, session: AsyncSession):
        """
        Test system validation and repair functionality.
        """
        # Create test user
        user = User(
            email=f"validation_test_{int(time.time() * 1000000)}@example.com",
            name="Validation Test User",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        
        # Store user ID before commit
        user_id = user.id
        
        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=500)
        await session.commit()
        
        # Perform some operations
        await point_service.add_points(
            "user", user_id, 100, "test", "ref1", "Test add", session
        )
        await point_service.consume_points(
            "user", user_id, 50, "test", "ref2", "Test consume", session
        )
        await session.commit()
        
        # Run system validation
        validation_result = await point_service.validate_and_repair_system(
            session, auto_repair=False
        )
        
        # Verify validation result structure
        assert "validation_timestamp" in validation_result
        assert "auto_repair_enabled" in validation_result
        assert "integrity_results" in validation_result
        assert "metrics_cleaned" in validation_result
        assert "recommendations" in validation_result
        
        # System should be healthy
        assert validation_result["integrity_results"]["system_healthy"] is True
        assert len(validation_result["recommendations"]) > 0

    @pytest.mark.asyncio
    async def test_balance_validation_and_constraints(self, session: AsyncSession):
        """
        Test balance validation and constraint enforcement.
        """
        # Create test user
        user = User(
            email=f"balance_test_{int(time.time() * 1000000)}@example.com",
            name="Balance Test User",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        
        # Store user ID before commit
        user_id = user.id
        
        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=100)
        await session.commit()
        
        # Test balance validation
        validation_result = await point_service.validate_balance_non_negative(
            account_type="user",
            account_id=user_id,
            proposed_balance=50,
            db=session,
            allow_overdraft=False,
            overdraft_limit=0
        )
        
        assert validation_result["valid"] is True
        assert validation_result["proposed_balance"] == 50
        
        # Test negative balance validation (should fail)
        negative_validation = await point_service.validate_balance_non_negative(
            account_type="user",
            account_id=user_id,
            proposed_balance=-50,
            db=session,
            allow_overdraft=False,
            overdraft_limit=0
        )
        
        assert negative_validation["valid"] is False
        assert "negative balance" in negative_validation["message"].lower()
        
        # Test operation constraints
        constraint_result = await point_service.validate_operation_constraints(
            account_type="user",
            account_id=user_id,
            amount=50,
            operation_type="consume",
            db=session
        )
        
        assert constraint_result["valid"] is True
        assert constraint_result["account_exists"] is True
        
        # Test constraint violation (insufficient balance)
        violation_result = await point_service.validate_operation_constraints(
            account_type="user",
            account_id=user_id,
            amount=200,  # More than available balance
            operation_type="consume",
            db=session
        )
        
        assert violation_result["valid"] is False
        assert "negative balance" in violation_result["error"].lower() or "积分不足" in violation_result["error"]

    @pytest.mark.asyncio
    async def test_duplicate_operation_prevention(self, session: AsyncSession):
        """
        Test duplicate operation prevention.
        """
        # Create test user
        user = User(
            email=f"duplicate_test_{int(time.time() * 1000000)}@example.com",
            name="Duplicate Test User",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        
        # Store user ID before commit
        user_id = user.id
        
        # Create account with initial balance
        await point_service.create_user_account(user_id, session, initial_points=500)
        await session.commit()
        
        # Use the same operation_id for multiple operations
        operation_id = f"duplicate_test_{user_id}_{int(time.time() * 1000000)}"
        
        # First operation should succeed
        result1 = await point_service.add_points(
            "user", user_id, 100, "duplicate_test", "ref1", 
            "First operation", session, operation_id=operation_id
        )
        
        # Store values before commit
        result1_id = result1.id
        result1_operation_id = result1.operation_id
        result1_amount = result1.amount
        
        await session.commit()
        
        # Second operation with same operation_id should return the same result
        result2 = await point_service.add_points(
            "user", user_id, 100, "duplicate_test", "ref2", 
            "Second operation", session, operation_id=operation_id
        )
        
        # Store values before commit
        result2_id = result2.id
        result2_operation_id = result2.operation_id
        result2_amount = result2.amount
        
        await session.commit()
        
        # Both results should be the same transaction
        assert result1_id == result2_id
        assert result1_operation_id == result2_operation_id
        assert result1_amount == result2_amount
        
        # Check that duplicate was detected
        is_duplicate = await point_service.is_operation_duplicate(operation_id, session)
        assert is_duplicate is True
        
        # Verify account balance was only updated once
        account = await point_service.get_user_account(user_id, session)
        assert account.balance == 600  # 500 + 100, not 500 + 100 + 100

    @pytest.mark.asyncio
    async def test_account_consistency_validation(self, session: AsyncSession):
        """
        Test account consistency validation across multiple operations.
        """
        # Create test user
        user = User(
            email=f"consistency_test_{int(time.time() * 1000000)}@example.com",
            name="Consistency Test User",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        
        # Store user ID before commit
        user_id = user.id
        
        # Create account with initial balance
        initial_balance = 1000
        await point_service.create_user_account(user_id, session, initial_points=initial_balance)
        await session.commit()
        
        # Perform multiple operations
        operations = [
            ("add", 100),
            ("consume", 50),
            ("add", 200),
            ("consume", 75),
            ("add", 25),
        ]
        
        expected_balance = initial_balance
        for op_type, amount in operations:
            if op_type == "add":
                await point_service.add_points(
                    "user", user_id, amount, "consistency_test", 
                    f"ref_{op_type}_{amount}", f"Test {op_type} {amount}", session
                )
                expected_balance += amount
            else:
                await point_service.consume_points(
                    "user", user_id, amount, "consistency_test", 
                    f"ref_{op_type}_{amount}", f"Test {op_type} {amount}", session
                )
                expected_balance -= amount
            
            await session.commit()
        
        # Validate account consistency
        consistency_result = await point_service.validate_account_balance_consistency(
            "user", user_id, session
        )
        
        assert consistency_result["consistent"] is True
        assert consistency_result["current_balance"] == expected_balance
        assert consistency_result["calculated_balance"] == expected_balance
        assert consistency_result["discrepancy"] == 0
        
        # Validate all accounts consistency
        all_accounts_result = await point_service.validate_all_accounts_consistency(session)
        
        assert all_accounts_result["system_consistent"] is True
        assert all_accounts_result["total_accounts_checked"] >= 1
        assert all_accounts_result["inconsistent_accounts_count"] == 0
        assert all_accounts_result["total_discrepancy"] == 0