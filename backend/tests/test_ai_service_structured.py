import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.ai_service import AIService

@pytest.fixture
def ai_service():
    with patch("app.services.ai_service.AsyncOpenAI") as mock_openai:
        # Mock OpenAI Client
        mock_instance = mock_openai.return_value
        mock_instance.chat = MagicMock()
        mock_instance.chat.completions = MagicMock()
        mock_instance.chat.completions.create = AsyncMock()
        
        service = AIService()
        # Ensure we are in openai mode for this test
        service.provider = "openai"
        service.client = mock_instance
        return service

@pytest.mark.asyncio
async def test_analyze_case_structured(ai_service):
    # Mock AI Response
    mock_json_response = {
        "summary": "测试案情摘要",
        "win_rate": 85,
        "legal_field": "民事纠纷",
        "dispute_focus": ["焦点1"],
        "logic_chain": [{"point": "点", "rule": "法", "analysis": "解"}],
        "evidence_evaluation": {"strengths": [], "weaknesses": [], "action_required": []},
        "verdict_forecast": "预测",
        "next_steps": ["步骤1"]
    }
    
    # Setup mock return value
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock(message=MagicMock(content=import_json_str(mock_json_response)))]
    mock_completion.usage = MagicMock(total_tokens=100)
    ai_service.client.chat.completions.create.return_value = mock_completion

    # Execute
    case_description = "我遇到了房屋租赁纠纷"
    evidence_list = [{"name": "租赁合同", "type": "pdf", "status": "available"}]
    
    result, tokens = await ai_service.analyze_case(case_description, evidence_list)

    # Verify
    assert result["win_rate"] == 85
    assert result["legal_field"] == "民事纠纷"
    assert tokens == 100
    ai_service.client.chat.completions.create.assert_called_once()

def import_json_str(data):
    import json
    return json.dumps(data)
