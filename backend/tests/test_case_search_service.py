from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.case_search_service import CaseSearchService


@pytest.fixture
def search_service():
    with patch("app.services.case_search_service.AsyncOpenAI"):
        service = CaseSearchService()
        # Mock client since settings could trigger it
        service.client = MagicMock()
        service.client.embeddings.create = AsyncMock()
        return service


@pytest.mark.asyncio
async def test_get_embedding(search_service):
    # Mock OpenAI response
    mock_response = MagicMock()
    mock_response.data = [MagicMock(embedding=[0.1, 0.2, 0.3])]
    search_service.client.embeddings.create.return_value = mock_response

    embedding = await search_service.get_embedding("test text")

    assert embedding == [0.1, 0.2, 0.3]
    search_service.client.embeddings.create.assert_called_once()


@pytest.mark.asyncio
async def test_get_embedding_no_client():
    service = CaseSearchService()
    service.client = None

    with pytest.raises(ValueError, match="Embedding client not configured"):
        await service.get_embedding("test text")


@pytest.mark.asyncio
async def test_check_pgvector_available_true(search_service):
    db = AsyncMock(spec=AsyncSession)
    mock_result = MagicMock()
    mock_result.fetchone.return_value = (1,)
    db.execute.return_value = mock_result

    # First call hits the DB
    available = await search_service.check_pgvector_available(db)
    assert available is True
    db.execute.assert_called_once()

    # Second call uses cache
    available2 = await search_service.check_pgvector_available(db)
    assert available2 is True
    assert db.execute.call_count == 1


@pytest.mark.asyncio
async def test_check_pgvector_available_false(search_service):
    db = AsyncMock(spec=AsyncSession)
    mock_result = MagicMock()
    mock_result.fetchone.return_value = None
    db.execute.return_value = mock_result

    search_service._pgvector_available = None
    available = await search_service.check_pgvector_available(db)
    assert available is False


@pytest.mark.asyncio
async def test_search_similar_cases_hybrid(search_service):
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(search_service, "check_pgvector_available", return_value=True),
        patch.object(search_service, "_hybrid_search", new_callable=AsyncMock) as mock_hybrid,
    ):
        mock_hybrid.return_value = [{"id": "case1"}]
        search_service.client = MagicMock()  # Ensure client is set

        result = await search_service.search_similar_cases(db, "query", limit=5)

        assert result == [{"id": "case1"}]
        mock_hybrid.assert_called_once_with(db, "query", None, 5, 0.7)


@pytest.mark.asyncio
async def test_search_similar_cases_fallback_no_pgvector(search_service):
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(search_service, "check_pgvector_available", return_value=False),
        patch.object(search_service, "_keyword_search", new_callable=AsyncMock) as mock_keyword,
    ):
        mock_keyword.return_value = [{"id": "case2"}]

        result = await search_service.search_similar_cases(db, "query", limit=5)

        assert result == [{"id": "case2"}]
        mock_keyword.assert_called_once_with(db, "query", None, 5)


@pytest.mark.asyncio
async def test_hybrid_search_success(search_service):
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(search_service, "get_embedding", new_callable=AsyncMock) as mock_get_embedding,
        patch.object(search_service, "_row_to_dict") as mock_row_to_dict,
    ):
        mock_get_embedding.return_value = [0.1, 0.2]

        # Mock DB execute and fetchall
        mock_result = MagicMock()
        mock_row = MagicMock()
        mock_result.fetchall.return_value = [mock_row]
        db.execute.return_value = mock_result

        mock_row_to_dict.return_value = {"id": "case3"}

        result = await search_service._hybrid_search(db, "query", "type", 10, 0.8)

        assert result == [{"id": "case3"}]
        db.execute.assert_called_once()
        mock_get_embedding.assert_called_once_with("query")


@pytest.mark.asyncio
async def test_hybrid_search_fallback_on_embedding_error(search_service):
    db = AsyncMock(spec=AsyncSession)

    with (
        patch.object(search_service, "get_embedding", side_effect=Exception("API Error")),
        patch.object(search_service, "_keyword_search", new_callable=AsyncMock) as mock_keyword,
    ):
        mock_keyword.return_value = [{"id": "case4"}]

        result = await search_service._hybrid_search(db, "query", "type", 10, 0.8)

        assert result == [{"id": "case4"}]
        mock_keyword.assert_called_once_with(db, "query", "type", 10)


@pytest.mark.asyncio
async def test_keyword_search(search_service):
    db = AsyncMock(spec=AsyncSession)

    with patch.object(search_service, "_row_to_dict") as mock_row_to_dict:
        # Mock DB execute and fetchall
        mock_result = MagicMock()
        mock_result.fetchall.return_value = [MagicMock()]
        db.execute.return_value = mock_result

        mock_row_to_dict.return_value = {"id": "case5"}

        result = await search_service._keyword_search(db, "query", "type", 5)

        assert result == [{"id": "case5"}]
        db.execute.assert_called_once()


def test_row_to_dict(search_service):
    mock_row = MagicMock()
    mock_row.id = "123"
    mock_row.case_number = "NO.1"
    mock_row.title = "Test Case"
    mock_row.court_name = "Supreme Court"
    mock_row.case_type = "Civil"
    mock_row.procedure_stage = "First Instance"
    mock_row.judgment_date = "2023-01-01"
    mock_row.case_category_texts = ["Cat1"]
    mock_row.keywords = ["Key1"]
    mock_row.facts_summary = "Facts"
    mock_row.court_opinion = "Opinion"
    mock_row.judgment_result = "Result"
    mock_row.legal_provisions = ["Law1"]
    mock_row.combined_score = 0.95
    mock_row.semantic_score = 0.9
    mock_row.keyword_score = 0.8

    result = search_service._row_to_dict(mock_row)

    assert result["id"] == "123"
    assert result["case_number"] == "NO.1"
    assert result["similarity_score"] == 0.95


@pytest.mark.asyncio
async def test_import_case(search_service):
    db = AsyncMock(spec=AsyncSession)

    case_data = {
        "case_number": "Test Number",
        "title": "Test Title",
        "court_name": "Test Court",
        "case_type": "Test Type",
        "procedure_stage": "Test Stage",
        "judgment_date": "2023-01-01",
    }

    with (
        patch("app.models.LegalCase.from_json") as mock_from_json,
        patch.object(search_service, "get_embedding", new_callable=AsyncMock) as mock_get_embedding,
    ):
        mock_case = MagicMock()
        mock_case.id = "case123"
        mock_case.case_number = "Test Number"
        mock_case.get_searchable_text.return_value = "search text"
        mock_case.case_category_texts = ["Cat1"]
        mock_case.keywords = ["Key1"]
        mock_case.facts_summary = "Facts summary text here"
        mock_case.court_opinion = "Court opinion text here"
        mock_case.title = "Test Title"

        mock_from_json.return_value = mock_case
        mock_get_embedding.return_value = [0.1, 0.2]

        result = await search_service.import_case(db, case_data, generate_embedding=True)

        assert result == mock_case
        db.add.assert_called_once_with(mock_case)
        db.flush.assert_called_once()
        db.execute.assert_called_once()


@pytest.mark.asyncio
async def test_import_case_embedding_error(search_service):
    db = AsyncMock(spec=AsyncSession)

    case_data = {"title": "Test"}

    with (
        patch("app.models.LegalCase.from_json") as mock_from_json,
        patch.object(search_service, "get_embedding", side_effect=Exception("API Error")),
    ):
        mock_case = MagicMock()
        mock_case.case_number = "Test Case"
        mock_case.get_searchable_text.return_value = "text"
        mock_case.case_category_texts = []
        mock_case.keywords = []
        mock_case.facts_summary = "Facts"
        mock_case.court_opinion = "Opinion"
        mock_case.title = "Test"
        mock_from_json.return_value = mock_case

        # Should not raise exception
        result = await search_service.import_case(db, case_data, generate_embedding=True)

        assert result == mock_case
        db.add.assert_called_once_with(mock_case)


@pytest.mark.asyncio
async def test_get_case_by_id(search_service):
    db = AsyncMock(spec=AsyncSession)
    mock_result = MagicMock()
    mock_case = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_case
    db.execute.return_value = mock_result

    result = await search_service.get_case_by_id(db, "123")

    assert result == mock_case
    db.execute.assert_called_once()


@pytest.mark.asyncio
async def test_get_case_count(search_service):
    db = AsyncMock(spec=AsyncSession)
    mock_result = MagicMock()
    mock_result.scalar.return_value = 42
    db.execute.return_value = mock_result

    result = await search_service.get_case_count(db)

    assert result == 42
    db.execute.assert_called_once()
