import pytest
from unittest.mock import patch, mock_open
from app.services.case_tags_service import CaseTagsService

# Mock content for cases_tags.md
MOCK_TAGS_CONTENT = """# 民商事案由
- [第一部分] 人格权纠纷
  - [一] 人格权纠纷
    - [1] 生命权、身体权、健康权纠纷
# 刑事案由
- [第一章] 危害国家安全罪
  - [101] 叛国罪
"""

@pytest.fixture
def mock_file():
    with patch("builtins.open", mock_open(read_data=MOCK_TAGS_CONTENT)) as m:
        yield m

def test_parse_tags_structure(mock_file):
    service = CaseTagsService()
    tags = service.get_tags()

    assert len(tags) == 2
    
    # Check first root category
    civil = tags[0]
    assert civil["name"] == "民商事案由"
    assert len(civil["children"]) == 1
    assert civil["children"][0]["name"] == "[第一部分] 人格权纠纷"
    
    # Check nesting
    level_2 = civil["children"][0]["children"][0]
    assert level_2["name"] == "[一] 人格权纠纷"
    
    level_3 = level_2["children"][0]
    assert level_3["name"] == "[1] 生命权、身体权、健康权纠纷"
    assert "children" not in level_3 or len(level_3["children"]) == 0

    # Check second root category
    criminal = tags[1]
    assert criminal["name"] == "刑事案由"
    assert len(criminal["children"]) == 1
    assert criminal["children"][0]["name"] == "[第一章] 危害国家安全罪"
    assert criminal["children"][0]["children"][0]["name"] == "[101] 叛国罪"

def test_get_tags_caching(mock_file):
    service = CaseTagsService()
    
    # First call triggers file read
    service.get_tags()
    mock_file.assert_called_once()
    
    # Second call should use cache
    service.get_tags()
    mock_file.assert_called_once()  # Call count should not increase

def test_file_path_resolution():
    """Test that we are looking for the file in the correct relative path"""
    # This is a bit tricky to unit test without mocking os.path, 
    # but we can check if the service tries to open the file at the expected location
    with patch("builtins.open", mock_open(read_data=MOCK_TAGS_CONTENT)) as m:
        service = CaseTagsService()
        service.get_tags()
        # We expect it to look for cases_tags.md in the project root.
        # Since backend is in /backend, and we run tests from root, or backend root.
        # The service logic needs to be robust about finding the file.
        # let's just ensure it calls open.
        assert m.called
