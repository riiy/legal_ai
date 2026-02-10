import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.ai_service import AIService
import json

@pytest.mark.asyncio
async def test_generate_verdict_prompt_structure():
    mock_client = AsyncMock()
    mock_completion = MagicMock()
    # Mock successful response
    mock_completion.choices = [MagicMock(message=MagicMock(content='Simulated Verdict Content'))]
    mock_client.chat.completions.create.return_value = mock_completion
    
    # Mock PromptService
    with patch('app.services.ai_service.PromptService') as MockPromptService:
        mock_prompt_service = MockPromptService.return_value
        # Mock receiving the prompt template
        mock_prompt_service.get_prompt.return_value = "Generate verdict for {case_data_json}"
        
        service = AIService()
        service.client = mock_client
        
        case_data = {
            "description": "Test Case",
            "evidence": [{"item": "Contract", "status": "available"}],
            "legal_field": "Contract Law"
        }
        
        verdict, _ = await service.generate_verdict(case_data)
        
        # Verify result
        assert verdict == "Simulated Verdict Content"
        
        # Verify prompt service called with correct key
        mock_prompt_service.get_prompt.assert_called_with("verdict_generation")
        
        # Verify OpenAI called with correct prompt
        call_args = mock_client.chat.completions.create.call_args
        messages = call_args.kwargs['messages']
        user_message = messages[0]['content']
        
        # Verify case data was properly serialized and injected
        assert "Generate verdict for" in user_message
        assert '"description": "Test Case"' in user_message
        assert '"Contract Law"' in user_message

@pytest.mark.asyncio
async def test_generate_verdict_fallback():
    mock_client = AsyncMock()
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock(message=MagicMock(content='Fallback Verdict'))]
    mock_client.chat.completions.create.return_value = mock_completion
    
    with patch('app.services.ai_service.PromptService') as MockPromptService:
        mock_prompt_service = MockPromptService.return_value
        # Mock missing prompt
        mock_prompt_service.get_prompt.return_value = None
        
        service = AIService()
        service.client = mock_client
        
        case_data = {"description": "Test Case"}
        await service.generate_verdict(case_data)
        
        # Verify OpenAI called with fallback prompt
        call_args = mock_client.chat.completions.create.call_args
        messages = call_args.kwargs['messages']
        user_message = messages[0]['content']
        
        assert "Please generate a detailed simulated judgment" in user_message

@pytest.mark.asyncio
async def test_generate_verdict_no_client():
    service = AIService()
    service.client = None
    
    result, _ = await service.generate_verdict({})
    assert result == "AI Service not configured"
