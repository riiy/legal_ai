from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import InvitationCode
from app.services.point_service import point_service


@pytest.mark.asyncio
async def test_generate_invitation_code_existing():
    db = AsyncMock(spec=AsyncSession)
    mock_existing = InvitationCode(inviter_type="user", inviter_id="u1", code="EXISTING123")

    mock_scalars = MagicMock()
    mock_scalars.first = MagicMock(return_value=mock_existing)
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    inv = await point_service.generate_invitation_code("user", "u1", "user", db)
    assert inv == mock_existing


@pytest.mark.asyncio
async def test_generate_invitation_code_new():
    db = AsyncMock(spec=AsyncSession)

    mock_scalars = MagicMock()
    mock_scalars.first = MagicMock(return_value=None)
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    inv = await point_service.generate_invitation_code("user", "u1", "user", db)
    assert inv is not None
    assert inv.inviter_id == "u1"
    assert inv.inviter_type == "user"
    assert inv.invitee_type == "any"
    db.add.assert_called_once()
    db.flush.assert_called_once()


@pytest.mark.asyncio
async def test_get_invitation_code():
    db = AsyncMock(spec=AsyncSession)
    mock_existing = InvitationCode(inviter_type="user", inviter_id="u1", code="CODE123")

    mock_scalars = MagicMock()
    mock_scalars.first = MagicMock(return_value=mock_existing)
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    inv = await point_service.get_invitation_code("CODE123", db)
    assert inv == mock_existing


@pytest.mark.asyncio
async def test_use_invitation_code_invalid():
    db = AsyncMock(spec=AsyncSession)

    with patch.object(point_service, "get_invitation_code", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = None

        result = await point_service.use_invitation_code("BADCODE", "u2", "user", db)
        assert result is False


@pytest.mark.asyncio
async def test_use_invitation_code_for_user():
    db = AsyncMock(spec=AsyncSession)
    mock_inv = InvitationCode(inviter_type="user", inviter_id="u1", code="CODE123")

    with (
        patch.object(point_service, "get_invitation_code", new_callable=AsyncMock) as mock_get,
        patch.object(point_service, "_get_setting", new_callable=AsyncMock) as mock_sett,
        patch.object(point_service, "add_points", new_callable=AsyncMock) as mock_add_pts,
    ):
        mock_get.return_value = mock_inv
        mock_sett.return_value = 50  # user_invite_points

        result = await point_service.use_invitation_code("CODE123", "u2", "user", db)
        assert result is True
        db.add.assert_called_once()  # Usage added
        mock_add_pts.assert_called_once()
        args, kwargs = mock_add_pts.call_args
        assert args[0] == "user"  # inviter_type
        assert args[1] == "u1"  # inviter_id
        assert args[2] == 50  # points


@pytest.mark.asyncio
async def test_use_invitation_code_for_lawyer():
    db = AsyncMock(spec=AsyncSession)
    mock_inv = InvitationCode(inviter_type="lawyer", inviter_id="l1", code="CODE123")

    with (
        patch.object(point_service, "get_invitation_code", new_callable=AsyncMock) as mock_get,
        patch.object(point_service, "_get_setting", new_callable=AsyncMock) as mock_sett,
        patch.object(point_service, "add_points", new_callable=AsyncMock) as mock_add_pts,
    ):
        mock_get.return_value = mock_inv
        mock_sett.return_value = 100  # lawyer_invite_points

        result = await point_service.use_invitation_code("CODE123", "l2", "lawyer", db)
        assert result is True
        db.add.assert_called_once()
        mock_add_pts.assert_called_once()
        args, kwargs = mock_add_pts.call_args
        assert args[0] == "lawyer"  # inviter_type
        assert args[1] == "l1"  # inviter_id
        assert args[2] == 100  # points


@pytest.mark.asyncio
async def test_get_user_invitation_codes():
    db = AsyncMock(spec=AsyncSession)
    mock_invs = [InvitationCode(code="C1"), InvitationCode(code="C2")]

    mock_scalars = MagicMock()
    mock_scalars.all = MagicMock(return_value=mock_invs)
    mock_execute_result = MagicMock()
    mock_execute_result.scalars = MagicMock(return_value=mock_scalars)
    db.execute = AsyncMock(return_value=mock_execute_result)

    invs = await point_service.get_user_invitation_codes("user", "u1", db)
    assert len(invs) == 2
    assert invs == mock_invs
