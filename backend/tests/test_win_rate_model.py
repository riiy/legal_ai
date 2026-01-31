
import pytest
from app.models import Case

def test_case_model_has_win_rate():
    case = Case()
    assert hasattr(case, 'win_rate')
