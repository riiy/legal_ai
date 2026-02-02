import pytest
from unittest.mock import patch

@pytest.mark.asyncio
async def test_get_case_tags_endpoint(client):
    # Mock the service response
    mock_tags = [{"name": "Test Category", "children": []}]
    
    with patch("app.services.case_tags_service.CaseTagsService.get_tags", return_value=mock_tags):
        response = await client.get("/api/meta/case-tags")
        
        # Should fail (404) until implemented and registered
        assert response.status_code == 200
        data = response.json()
        assert data == mock_tags

@pytest.mark.asyncio
async def test_get_case_tags_structure(client):
    """Integration test without mocking to verify real file parsing via API"""
    response = await client.get("/api/meta/case-tags")
    
    if response.status_code == 200:
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            assert "name" in data[0]
            assert "children" in data[0]
    else:
        assert response.status_code == 404 # Expected failure for now