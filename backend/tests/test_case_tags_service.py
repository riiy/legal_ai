from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CaseTag
from app.services.case_tags_service import CaseTagsService


@pytest.fixture
def mock_db_session():
    session = AsyncMock(spec=AsyncSession)
    return session


@pytest.fixture
def sample_tags():
    # Create a hierarchy:
    # Root
    #   - Child 1
    #       - Grandchild 1
    #   - Child 2

    t1 = CaseTag(id=1, name="Root", origin_name="Root", parent_id=None, level=0, is_active=True)
    t2 = CaseTag(id=2, name="Child 1", origin_name="Child 1", parent_id=1, level=1, is_active=True)
    t3 = CaseTag(id=3, name="Grandchild 1", origin_name="Grandchild 1", parent_id=2, level=2, is_active=True)
    t4 = CaseTag(id=4, name="Child 2", origin_name="Child 2", parent_id=1, level=1, is_active=True)

    return [t1, t2, t3, t4]


@pytest.mark.asyncio
async def test_get_tags_structure(mock_db_session, sample_tags):
    # Setup mock return
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = sample_tags
    mock_db_session.execute.return_value = mock_result

    service = CaseTagsService()
    # Force clear cache for test
    service._cache = None

    tags = await service.get_tags(db=mock_db_session)

    assert len(tags) == 1
    root = tags[0]
    assert root["name"] == "Root"
    assert len(root["children"]) == 2

    child1 = root["children"][0]
    assert child1["name"] == "Child 1"
    assert len(child1["children"]) == 1

    grandchild = child1["children"][0]
    assert grandchild["name"] == "Grandchild 1"


@pytest.mark.asyncio
async def test_get_tags_max_depth(mock_db_session, sample_tags):
    # Setup mock return
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = sample_tags
    mock_db_session.execute.return_value = mock_result

    service = CaseTagsService()
    service._cache = None

    # Case 1: max_depth=1 (Only Roots)
    tags = await service.get_tags(db=mock_db_session, max_depth=1)
    assert len(tags) == 1
    root = tags[0]
    # Children should be empty because we stopped at depth 1
    assert len(root["children"]) == 0

    # Case 2: max_depth=2 (Root + Children)
    tags = await service.get_tags(db=mock_db_session, max_depth=2)
    assert len(tags) == 1
    root = tags[0]
    assert len(root["children"]) == 2  # Child 1 and Child 2

    # Check that grandchildren are pruned (Child 1 has a child at depth 3)
    child1 = root["children"][0]
    assert len(child1["children"]) == 0


@pytest.mark.asyncio
async def test_get_tags_caching(mock_db_session, sample_tags):
    # Setup mock return
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = sample_tags
    mock_db_session.execute.return_value = mock_result

    service = CaseTagsService()
    service._cache = None

    # First call
    await service.get_tags(db=mock_db_session)
    assert mock_db_session.execute.call_count == 1

    # Second call
    await service.get_tags(db=mock_db_session)
    # Should use cache, no new DB call
    assert mock_db_session.execute.call_count == 1
