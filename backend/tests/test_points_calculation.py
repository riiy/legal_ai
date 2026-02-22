from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Case, LawyerCaseAccess
from app.services.point_service import point_service


@pytest.mark.asyncio
async def test_calculate_points_from_tokens():
    assert point_service.calculate_points_from_tokens(2000, 1000) == 2
    assert point_service.calculate_points_from_tokens(2001, 1000) == 3


@pytest.mark.asyncio
async def test_can_user_create_case():
    db = AsyncMock(spec=AsyncSession)

    with patch.object(point_service, "get_user_balance", new_callable=AsyncMock) as mock_bal:
        mock_bal.return_value = 100
        assert await point_service.can_user_create_case("u1", db) is True

        mock_bal.return_value = 0
        assert await point_service.can_user_create_case("u1", db) is False


@pytest.mark.asyncio
async def test_consume_case_tokens_0_cost():
    db = AsyncMock(spec=AsyncSession)
    with patch.object(point_service, "_get_setting", new_callable=AsyncMock) as mock_sett:
        mock_sett.return_value = 1000
        result = await point_service.consume_case_tokens("u1", "c1", 0, db)
        assert result is None


@pytest.mark.asyncio
async def test_consume_case_tokens():
    db = AsyncMock(spec=AsyncSession)

    mock_scalars = MagicMock()
    mock_case = Case(id="c1", total_tokens_used=0, total_points_cost=0)
    mock_scalars.first = MagicMock(return_value=mock_case)
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    with (
        patch.object(point_service, "_get_setting", new_callable=AsyncMock) as mock_sett,
        patch.object(point_service, "consume_points", new_callable=AsyncMock) as mock_consume,
    ):
        mock_sett.return_value = 1000

        usage = await point_service.consume_case_tokens("u1", "c1", 2500, db)

        assert usage is not None
        assert usage.points_consumed == 3
        mock_consume.assert_called_once()
        db.add.assert_called_once()
        db.flush.assert_called_once()


@pytest.mark.asyncio
async def test_get_case_access():
    db = AsyncMock(spec=AsyncSession)
    mock_access = LawyerCaseAccess(lawyer_id="l1", case_id="c1")

    mock_scalars = MagicMock()
    mock_scalars.first = MagicMock(return_value=mock_access)
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    result = await point_service.get_case_access("l1", "c1", db)
    assert result == mock_access


@pytest.mark.asyncio
async def test_get_case_points_cost_none():
    db = AsyncMock(spec=AsyncSession)
    mock_scalars = MagicMock()
    mock_scalars.first = MagicMock(return_value=None)
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    cost = await point_service.get_case_points_cost("invalid", db)
    assert cost == 0


@pytest.mark.asyncio
async def test_unlock_case_contact_insufficient_points():
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(point_service, "get_case_access", new_callable=AsyncMock) as mock_acc,
        patch.object(point_service, "get_case_points_cost", new_callable=AsyncMock) as mock_cost,
        patch.object(point_service, "_get_setting", new_callable=AsyncMock) as mock_sett,
        patch.object(point_service, "get_lawyer_balance", new_callable=AsyncMock) as mock_bal,
    ):
        mock_acc.return_value = LawyerCaseAccess(
            lawyer_id="l1", case_id="c1", detail_unlocked=True, contact_unlocked=False
        )
        mock_cost.return_value = 100
        mock_sett.return_value = 0.5
        mock_bal.return_value = 10

        result = await point_service.unlock_case_contact("l1", "c1", db)
        assert result["success"] is False


@pytest.mark.asyncio
async def test_recharge_lawyer_no_account():
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(point_service, "_get_setting", new_callable=AsyncMock) as mock_sett,
        patch.object(point_service, "get_lawyer_account", new_callable=AsyncMock) as mock_acc,
    ):
        mock_sett.return_value = 10
        mock_acc.return_value = None

        with pytest.raises(ValueError, match="律师积分账户不存在"):
            await point_service.recharge_lawyer("l1", 100, "ORD", db)


@pytest.mark.asyncio
async def test_unlock_case_detail_already_unlocked():
    db = AsyncMock(spec=AsyncSession)
    mock_access = LawyerCaseAccess(lawyer_id="l1", case_id="c1", detail_unlocked=True)

    with (
        patch.object(point_service, "get_case_access", new_callable=AsyncMock) as mock_acc,
        patch.object(point_service, "get_lawyer_balance", new_callable=AsyncMock) as mock_bal,
    ):
        mock_acc.return_value = mock_access
        mock_bal.return_value = 500

        result = await point_service.unlock_case_detail("l1", "c1", db)
        assert result["success"] is True
        assert result["points_spent"] == 0


@pytest.mark.asyncio
async def test_unlock_case_detail_insufficient_points():
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(point_service, "get_case_access", new_callable=AsyncMock) as mock_acc,
        patch.object(point_service, "get_case_points_cost", new_callable=AsyncMock) as mock_cost,
        patch.object(point_service, "_get_setting", new_callable=AsyncMock) as mock_sett,
        patch.object(point_service, "get_lawyer_balance", new_callable=AsyncMock) as mock_bal,
    ):
        mock_acc.return_value = None
        mock_cost.return_value = 100
        mock_sett.return_value = 0.5
        mock_bal.return_value = 10  # Less than 50

        result = await point_service.unlock_case_detail("l1", "c1", db)
        assert result["success"] is False
        assert "积分不足" in result["message"]


@pytest.mark.asyncio
async def test_unlock_case_detail_success():
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(point_service, "get_case_access", new_callable=AsyncMock) as mock_acc,
        patch.object(point_service, "get_case_points_cost", new_callable=AsyncMock) as mock_cost,
        patch.object(point_service, "_get_setting", new_callable=AsyncMock) as mock_sett,
        patch.object(point_service, "get_lawyer_balance", new_callable=AsyncMock) as mock_bal,
        patch.object(point_service, "consume_points", new_callable=AsyncMock) as mock_consume,
    ):
        mock_acc.return_value = LawyerCaseAccess(lawyer_id="l1", case_id="c1", detail_unlocked=False)
        mock_cost.return_value = 100
        mock_sett.return_value = 0.5
        mock_bal.return_value = 500

        result = await point_service.unlock_case_detail("l1", "c1", db)
        assert result["success"] is True
        assert result["points_spent"] == 50
        mock_consume.assert_called_once()
        db.flush.assert_called_once()


@pytest.mark.asyncio
async def test_unlock_case_contact_already_unlocked():
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(point_service, "get_case_access", new_callable=AsyncMock) as mock_acc,
        patch.object(point_service, "get_lawyer_balance", new_callable=AsyncMock) as mock_bal,
    ):
        mock_acc.return_value = LawyerCaseAccess(
            lawyer_id="l1", case_id="c1", detail_unlocked=True, contact_unlocked=True
        )
        mock_bal.return_value = 500

        result = await point_service.unlock_case_contact("l1", "c1", db)
        assert result["success"] is True
        assert result["message"] == "已解锁联系方式"


@pytest.mark.asyncio
async def test_unlock_case_contact_need_detail_first():
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(point_service, "get_case_access", new_callable=AsyncMock) as mock_acc,
        patch.object(point_service, "get_lawyer_balance", new_callable=AsyncMock) as mock_bal,
    ):
        mock_acc.return_value = None
        mock_bal.return_value = 500

        result = await point_service.unlock_case_contact("l1", "c1", db)
        assert result["success"] is False
        assert "请先解锁案件详情" in result["message"]


@pytest.mark.asyncio
async def test_unlock_case_contact_success():
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(point_service, "get_case_access", new_callable=AsyncMock) as mock_acc,
        patch.object(point_service, "get_case_points_cost", new_callable=AsyncMock) as mock_cost,
        patch.object(point_service, "_get_setting", new_callable=AsyncMock) as mock_sett,
        patch.object(point_service, "get_lawyer_balance", new_callable=AsyncMock) as mock_bal,
        patch.object(point_service, "consume_points", new_callable=AsyncMock) as mock_consume,
    ):
        mock_acc.return_value = LawyerCaseAccess(
            lawyer_id="l1", case_id="c1", detail_unlocked=True, contact_unlocked=False
        )
        mock_cost.return_value = 100
        mock_sett.return_value = 0.5
        mock_bal.return_value = 500

        result = await point_service.unlock_case_contact("l1", "c1", db)
        assert result["success"] is True
        assert result["points_spent"] == 50
        mock_consume.assert_called_once()
        db.flush.assert_called_once()


@pytest.mark.asyncio
async def test_recharge_lawyer_success():
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(point_service, "_get_setting", new_callable=AsyncMock) as mock_sett,
        patch.object(point_service, "get_lawyer_account", new_callable=AsyncMock) as mock_acc,
        patch.object(point_service, "add_points", new_callable=AsyncMock) as mock_add,
    ):
        mock_sett.return_value = 10
        mock_acc_obj = MagicMock()
        mock_acc_obj.total_recharged = 0
        mock_acc_obj.balance = 2000
        mock_acc.return_value = mock_acc_obj

        result = await point_service.recharge_lawyer("l1", 100, "ORD", db)

        assert result["success"] is True
        assert result["points_added"] == 1000
        mock_add.assert_called_once()
