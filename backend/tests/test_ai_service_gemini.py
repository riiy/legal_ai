import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.ai_service import AIService
from google.genai import types

# Mock settings for Gemini
@pytest.fixture
def gemini_settings():
    with patch("app.services.ai_service.settings") as mock_settings:
        mock_settings.AI_PROVIDER = "gemini"
        mock_settings.GEMINI_API_KEY = "fake-key"
        mock_settings.GEMINI_MODEL = "gemini-2.0-flash"
        # Ensure OpenAI key doesn't trigger OpenAI client init
        mock_settings.OPENAI_API_KEY = None 
        yield mock_settings

@pytest.mark.asyncio
async def test_init_gemini(gemini_settings):
    with patch("app.services.ai_service.genai.Client") as MockClient:
        service = AIService()
        assert service.provider == "gemini"
        MockClient.assert_called_once_with(api_key="fake-key", http_options={'api_version': 'v1alpha'})
        assert service.client == MockClient.return_value

@pytest.mark.asyncio
async def test_chat_gemini(gemini_settings):
    with patch("app.services.ai_service.genai.Client") as MockClient:
        mock_client_instance = MockClient.return_value
        
        # Mock response
        mock_response = MagicMock()
        mock_response.text = "Gemini Response"
        mock_response.usage_metadata.total_token_count = 123
        mock_client_instance.aio.models.generate_content = AsyncMock(return_value=mock_response)
        
        service = AIService()
        history = [{"role": "user", "content": "Hello"}]
        
        response, tokens = await service.chat_with_tokens(history)
        
        assert response == "Gemini Response"
        assert tokens == 123
        
        mock_client_instance.aio.models.generate_content.assert_called_once()
        call_kwargs = mock_client_instance.aio.models.generate_content.call_args.kwargs
        assert call_kwargs['model'] == "gemini-2.0-flash"
        
        # We now send history + instruction
        # contents should contain the history messages
        contents = call_kwargs['contents']
        assert len(contents) == 2 # History (1) + Rendered Prompt (1)
        assert contents[0].role == "user"
        assert contents[0].parts[0].text == "Hello"
        # The second content is the rendered instruction
        assert contents[1].role == "user"
        assert "下一步的回应或提问" in contents[1].parts[0].text

@pytest.mark.asyncio
async def test_analyze_evidence_needs_gemini(gemini_settings):
    with patch("app.services.ai_service.genai.Client") as MockClient:
        mock_client_instance = MockClient.return_value
        
        # Mock response with JSON content
        mock_response = MagicMock()
        mock_response.text = '[{"item": "Evidence A", "status": "missing"}]'
        mock_response.usage_metadata.total_token_count = 50
        mock_client_instance.aio.models.generate_content = AsyncMock(return_value=mock_response)
        
        service = AIService()
        result, tokens = await service.analyze_evidence_needs("Case Description")
        
        assert len(result) == 1
        assert result[0]["item"] == "Evidence A"
        assert tokens == 50
        
        call_kwargs = mock_client_instance.aio.models.generate_content.call_args.kwargs
        assert call_kwargs['config'].response_mime_type == "application/json"

@pytest.mark.asyncio
async def test_generate_report_gemini(gemini_settings):
    with patch("app.services.ai_service.genai.Client") as MockClient:
        mock_client_instance = MockClient.return_value
        
        # Mock response with JSON content
        mock_response = MagicMock()
        mock_response.text = '{"title": "Report", "win_rate": 80}'
        mock_response.usage_metadata.total_token_count = 200
        mock_client_instance.aio.models.generate_content = AsyncMock(return_value=mock_response)
        
        service = AIService()
        result, tokens = await service.generate_report({"description": "Test"})
        
        assert result["title"] == "Report"
        assert result["win_rate"] == 80
        assert tokens == 200
        
        call_kwargs = mock_client_instance.aio.models.generate_content.call_args.kwargs
        assert call_kwargs['config'].response_mime_type == "application/json"

@pytest.mark.asyncio
async def test_generate_verdict_gemini(gemini_settings):
    with patch("app.services.ai_service.genai.Client") as MockClient:
        mock_client_instance = MockClient.return_value
        
        mock_response = MagicMock()
        mock_response.text = "Verdict: Guilty"
        mock_response.usage_metadata.total_token_count = 150
        mock_client_instance.aio.models.generate_content = AsyncMock(return_value=mock_response)
        
        service = AIService()
        result, tokens = await service.generate_verdict({"description": "Test"})
        
        assert result == "Verdict: Guilty"
        assert tokens == 150
