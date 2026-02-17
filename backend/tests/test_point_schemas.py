from datetime import datetime
from typing import Any

from app.schemas.point import CaseDetailForLawyer, CaseSummaryForLawyer


def test_case_summary_for_lawyer_has_win_rate():
    data: Any = {
        "id": "uuid",
        "status": "analyzed",
        "win_rate": 75,
        "total_points_cost": 20,
        "created_at": datetime.now(),
        "summary": "test summary",
        "detail_unlocked": False,
        "contact_unlocked": False,
    }
    summary = CaseSummaryForLawyer(**data)
    assert summary.win_rate == 75


def test_case_detail_for_lawyer_has_win_rate():
    data: Any = {
        "id": "uuid",
        "status": "analyzed",
        "win_rate": 80,
        "conversation": [],
        "evidence": [],
        "analysis": None,
        "total_points_cost": 50,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "user_contact": None,
    }
    detail = CaseDetailForLawyer(**data)
    assert detail.win_rate == 80
