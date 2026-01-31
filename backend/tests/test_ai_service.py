import pytest
from unittest.mock import AsyncMock, MagicMock
from app.services.ai_service import AIService
import json

@pytest.mark.asyncio
async def test_generate_report_prompt_structure():
    mock_client = AsyncMock()
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock(message=MagicMock(content='{}'))]
    mock_client.chat.completions.create.return_value = mock_completion
    
    service = AIService()
    service.client = mock_client
    
    await service.generate_report({"description": "test"})
    
    # Verify the prompt contains new instructions
    call_args = mock_client.chat.completions.create.call_args
    messages = call_args.kwargs['messages']
    prompt = messages[0]['content']
    
    assert "legal_field" in prompt
    assert "success_justification" in prompt

def test_extract_win_rate():
    service = AIService()
    assert service.extract_win_rate("70%") == 70
    assert service.extract_win_rate("85") == 85
    assert service.extract_win_rate("High (90%)") == 90
    assert service.extract_win_rate("invalid") is None
    assert service.extract_win_rate("") is None
