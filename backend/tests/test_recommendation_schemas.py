from app.schemas import RecommendRequest
import pytest
from pydantic import ValidationError

def test_recommend_request_valid():
    data = {
        "legal_field": "Criminal Defense",
        "location": "New York",
        "limit": 10
    }
    req = RecommendRequest(**data)
    assert req.legal_field == "Criminal Defense"
    assert req.location == "New York"
    assert req.limit == 10

def test_recommend_request_defaults():
    data = {
        "legal_field": "Family Law"
    }
    req = RecommendRequest(**data)
    assert req.legal_field == "Family Law"
    assert req.limit == 5
    assert req.location is None

def test_recommend_request_validation_error():
    with pytest.raises(ValidationError):
        RecommendRequest(legal_field="Test", limit=0) # Limit must be >= 1

    with pytest.raises(ValidationError):
        RecommendRequest(legal_field="Test", limit=21) # Limit must be <= 20
