from typing import Any

import pytest
from pydantic import ValidationError

from app.schemas import RecommendRequest  # type: ignore[import-not-found]


def test_recommend_request_valid():
    data: dict[str, Any] = {
        "legal_field": "Criminal Defense",
        "location": "New York",
        "limit": 10,
        "case_id": "test_case_id",
        "case_description": "test description",
        "user_location": "New York",
    }
    req = RecommendRequest(**data)
    assert req.legal_field == "Criminal Defense"
    assert req.location == "New York"
    assert req.limit == 10


def test_recommend_request_defaults():
    data: dict[str, Any] = {
        "legal_field": "Family Law",
        "location": None,
        "case_id": "test_case_id",
        "case_description": "test description",
        "user_location": "New York",
    }
    req = RecommendRequest(**data)
    assert req.legal_field == "Family Law"
    assert req.limit == 5
    assert req.location is None


def test_recommend_request_validation_error():
    with pytest.raises(ValidationError):
        RecommendRequest(
            legal_field="Test", location=None, limit=0, case_id="id", case_description="desc", user_location="loc"
        )  # Limit must be >= 1

    with pytest.raises(ValidationError):
        RecommendRequest(
            legal_field="Test", location=None, limit=21, case_id="id", case_description="desc", user_location="loc"
        )  # Limit must be <= 20
