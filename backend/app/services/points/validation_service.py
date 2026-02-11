"""
Balance validation and constraint enforcement for the points system.

Handles overdraft settings, balance constraint checks, and
operation pre-validation.
"""

from typing import Literal

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.points.common import PointsBase


class ValidationMixin(PointsBase):
    """Mixin providing balance validation and constraint enforcement."""

    async def validate_balance_non_negative(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        proposed_balance: int,
        db: AsyncSession,
        allow_overdraft: bool = False,
        overdraft_limit: int = 0
    ) -> dict:
        """
        Validate that a proposed balance change would not result in negative balance.

        Args:
            account_type: Type of account ("user" or "lawyer")
            account_id: Account identifier
            proposed_balance: The balance that would result from the operation
            db: Database session
            allow_overdraft: Whether to allow negative balances up to a limit
            overdraft_limit: Maximum negative balance allowed (positive number)

        Returns:
            Dict with validation result and details
        """
        if proposed_balance >= 0:
            return {
                "valid": True,
                "proposed_balance": proposed_balance,
                "allow_overdraft": allow_overdraft,
                "overdraft_limit": overdraft_limit,
                "message": "Balance is non-negative"
            }

        if not allow_overdraft:
            return {
                "valid": False,
                "proposed_balance": proposed_balance,
                "allow_overdraft": allow_overdraft,
                "overdraft_limit": overdraft_limit,
                "message": f"Operation would result in negative balance: {proposed_balance}. Overdraft not allowed."
            }

        if abs(proposed_balance) <= overdraft_limit:
            return {
                "valid": True,
                "proposed_balance": proposed_balance,
                "allow_overdraft": allow_overdraft,
                "overdraft_limit": overdraft_limit,
                "message": f"Negative balance {proposed_balance} within overdraft limit of {overdraft_limit}"
            }
        else:
            return {
                "valid": False,
                "proposed_balance": proposed_balance,
                "allow_overdraft": allow_overdraft,
                "overdraft_limit": overdraft_limit,
                "message": f"Proposed balance {proposed_balance} exceeds overdraft limit of {overdraft_limit}"
            }

    async def get_overdraft_settings(
        self,
        account_type: Literal["user", "lawyer"],
        db: AsyncSession
    ) -> dict:
        """
        Get overdraft settings for the specified account type.

        Returns:
            Dict with overdraft configuration
        """
        if account_type == "user":
            allow_overdraft = await self._get_setting("user_allow_overdraft", db) or False
            overdraft_limit = await self._get_setting("user_overdraft_limit", db) or 0
        else:
            allow_overdraft = await self._get_setting("lawyer_allow_overdraft", db) or False
            overdraft_limit = await self._get_setting("lawyer_overdraft_limit", db) or 0

        return {
            "allow_overdraft": allow_overdraft,
            "overdraft_limit": overdraft_limit
        }

    async def enforce_balance_constraints(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        current_balance: int,
        amount_change: int,
        db: AsyncSession
    ) -> dict:
        """
        Enforce balance constraints before executing a points operation.

        Args:
            account_type: Type of account
            account_id: Account identifier
            current_balance: Current account balance
            amount_change: Proposed change (positive for add, negative for consume)
            db: Database session

        Returns:
            Dict with enforcement result
        """
        proposed_balance = current_balance + amount_change

        overdraft_settings = await self.get_overdraft_settings(account_type, db)

        validation_result = await self.validate_balance_non_negative(
            account_type=account_type,
            account_id=account_id,
            proposed_balance=proposed_balance,
            db=db,
            allow_overdraft=overdraft_settings["allow_overdraft"],
            overdraft_limit=overdraft_settings["overdraft_limit"]
        )

        return {
            "allowed": validation_result["valid"],
            "current_balance": current_balance,
            "amount_change": amount_change,
            "proposed_balance": proposed_balance,
            "validation_details": validation_result,
            "overdraft_settings": overdraft_settings
        }

    async def validate_operation_constraints(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        operation_type: Literal["add", "consume"],
        db: AsyncSession
    ) -> dict:
        """
        Validate that a points operation meets all constraints before execution.

        Args:
            account_type: Type of account
            account_id: Account identifier
            amount: Amount to add or consume (always positive)
            operation_type: Type of operation ("add" or "consume")
            db: Database session

        Returns:
            Dict with validation result and details
        """
        if account_type == "user":
            account = await self.get_user_account(account_id, db)
        else:
            account = await self.get_lawyer_account(account_id, db)

        if not account:
            return {
                "valid": False,
                "error": f"{account_type.title()} account not found",
                "account_exists": False
            }

        current_balance = account.balance
        amount_change = amount if operation_type == "add" else -amount

        constraint_result = await self.enforce_balance_constraints(
            account_type=account_type,
            account_id=account_id,
            current_balance=current_balance,
            amount_change=amount_change,
            db=db
        )

        return {
            "valid": constraint_result["allowed"],
            "account_exists": True,
            "operation_type": operation_type,
            "amount": amount,
            "constraint_result": constraint_result,
            "error": None if constraint_result["allowed"] else constraint_result["validation_details"]["message"]
        }
