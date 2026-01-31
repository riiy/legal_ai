from app.schemas import CaseAnalysis
import pytest

def test_case_analysis_schema_structure():
    data = {
        "summary": "test summary",
        "analysis": "test analysis",
        "win_rate": "70%",
        "verdict_prediction": "likely win",
        "next_steps": ["step 1"],
        "legal_field": "Civil Law",
        "success_justification": ["Reason 1", "Reason 2"]
    }
    analysis = CaseAnalysis(**data)
    assert analysis.legal_field == "Civil Law"
    assert len(analysis.success_justification) == 2

from app.schemas import CaseResponse
from datetime import datetime

def test_case_response_has_win_rate():
    data = {
        "id": "uuid",
        "user_id": "user_uuid",
        "conversation": [],
        "evidence": [],
        "evidence_checklist": [],
        "analysis": None,
        "win_rate": 85,
        "status": "analyzed",
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    response = CaseResponse(**data)
    assert response.win_rate == 85
