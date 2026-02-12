import pytest
from unittest.mock import AsyncMock, MagicMock, patch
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
    
    # Verify the prompt contains expected structure descriptions from v2 prompt
    call_args = mock_client.chat.completions.create.call_args
    messages = call_args.kwargs['messages']
    # The persona/goal are in system message
    assert "资深法官" in messages[0]['content']
    # The structured instruction is in the last user message
    prompt = messages[-1]['content']
    
    # These are part of the structured case_analysis_v2 template or schema
    assert "案情输入" in prompt
    assert "核心分析指令" in prompt

def test_extract_win_rate():
    service = AIService()
    assert service.extract_win_rate("70%") == 70
    assert service.extract_win_rate("85") == 85
    assert service.extract_win_rate("High (90%)") == 90
    assert service.extract_win_rate("invalid") is None
    assert service.extract_win_rate("") is None

def test_parse_json_robustness():
    service = AIService()
    
    # Standard JSON
    assert service._parse_json('{"key": "value"}') == {"key": "value"}
    
    # Markdown wrapped JSON
    markdown_json = """```json
    {
        "key": "value"
    }
    ```"""
    assert service._parse_json(markdown_json) == {"key": "value"}
    
    # Markdown wrapped without language
    markdown_plain = """```
    {
        "key": "value"
    }
    ```"""
    assert service._parse_json(markdown_plain) == {"key": "value"}
    
    # Dirty string
    dirty_json = """
    Here is the JSON:
    ```json
    {"key": "value"}
    ```
    """
    assert service._parse_json(dirty_json) == {"key": "value"}

@pytest.mark.asyncio
async def test_generate_report_disclaimer_prompt():
    mock_client = AsyncMock()
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock(message=MagicMock(content='{}'))]
    mock_client.chat.completions.create.return_value = mock_completion
    
    service = AIService()
    service.client = mock_client
    
    await service.generate_report({"description": "test"})
    
    call_args = mock_client.chat.completions.create.call_args
    messages = call_args.kwargs['messages']
    prompt = messages[-1]['content']
    
    # v2 schema includes disclaimer field description
    assert "disclaimer" in prompt

@pytest.mark.asyncio
async def test_generate_report_verdict_format():
    """测试生成报告中的判决书格式"""
    mock_client = AsyncMock()
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock(message=MagicMock(content='{}'))]
    mock_client.chat.completions.create.return_value = mock_completion
    
    service = AIService()
    service.client = mock_client
    
    # 构造模拟数据
    case_data = {
        "description": "张三借给李四5000元，有借条，到期未还。",
        "evidence": [{"name": "借条", "url": "http://example.com/iou.jpg"}]
    }
    
    # Execute generation and unpack the result
    report, _ = await service.generate_report(case_data)
    
    call_args = mock_client.chat.completions.create.call_args
    messages = call_args.kwargs['messages']
    prompt = messages[-1]['content']
    
    # v2 uses verdict_forecast instead of verdict_prediction
    assert "verdict_forecast" in prompt

@pytest.mark.asyncio
async def test_chat_uses_prompt_service():
    mock_client = AsyncMock()
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock(message=MagicMock(content='Response'))]
    mock_client.chat.completions.create.return_value = mock_completion
    
    # Mock PromptService
    with patch('app.services.ai_service.PromptService') as MockPromptService:
        mock_prompt_service = MockPromptService.return_value
        # Mock structured prompt config
        mock_prompt_service.load_versioned_prompt.return_value = {
            "meta": {"persona": "Lawyer", "goal": "Help"},
            "structure": {"constraints": ["Be nice"]},
            "prompt_template": "Context: {{context}}"
        }
        
        service = AIService()
        service.client = mock_client
        
        await service.chat([], context="Test Context")
        
        # Verify load_versioned_prompt was called
        mock_prompt_service.load_versioned_prompt.assert_called_with("chat_system", "v1")
        
        # Verify prompt content was rendered
        call_args = mock_client.chat.completions.create.call_args
        messages = call_args.kwargs['messages']
        user_message = messages[-1]['content']
        assert "Context: Test Context" in user_message

@pytest.mark.asyncio
async def test_analyze_evidence_uses_prompt_service():
    mock_client = AsyncMock()
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock(message=MagicMock(content='[{"item": "Test Evidence", "status": "missing"}]'))]
    mock_client.chat.completions.create.return_value = mock_completion
    
    with patch('app.services.ai_service.PromptService') as MockPromptService:
        mock_prompt_service = MockPromptService.return_value
        mock_prompt_service.load_versioned_prompt.return_value = {
            "meta": {"persona": "Lawyer", "goal": "Evidence"},
            "structure": {"constraints": []},
            "prompt_template": "Desc: {{case_description}}"
        }
        
        service = AIService()
        service.client = mock_client
        
        await service.analyze_evidence_needs("Test Description")
        
        mock_prompt_service.load_versioned_prompt.assert_called_with("evidence_analysis", "v1")
        
        call_args = mock_client.chat.completions.create.call_args
        messages = call_args.kwargs['messages']
        user_message = messages[-1]['content']
        assert "Desc: Test Description" in user_message

@pytest.mark.asyncio
async def test_generate_report_uses_prompt_service():
    mock_client = AsyncMock()
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock(message=MagicMock(content='{}'))]
    mock_client.chat.completions.create.return_value = mock_completion
    
    with patch('app.services.ai_service.PromptService') as MockPromptService:
        mock_prompt_service = MockPromptService.return_value
        mock_prompt_service.load_versioned_prompt.return_value = {
            "meta": {"persona": "Judge", "goal": "Report"},
            "structure": {"constraints": []},
            "prompt_template": "Desc: {{case_description}}"
        }
        
        service = AIService()
        service.client = mock_client
        
        await service.generate_report({"description": "Test Desc", "evidence": []})
        
        mock_prompt_service.load_versioned_prompt.assert_called_with("case_analysis", "v2")
        
        call_args = mock_client.chat.completions.create.call_args
        messages = call_args.kwargs['messages']
        user_message = messages[-1]['content']
        assert "Desc: Test Desc" in user_message

@pytest.mark.asyncio
async def test_generate_report_missing_next_steps():
    # Mock the AI client response
    mock_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    # Return JSON without next_steps
    mock_response.choices[0].message.content = '{"summary": "Test Summary", "win_rate": 80}'
    mock_response.usage.total_tokens = 100
    mock_client.chat.completions.create.return_value = mock_response

    with patch('app.services.ai_service.settings') as mock_settings:
        mock_settings.AI_PROVIDER = "openai"
        mock_settings.OPENAI_API_KEY = "test_key"
        mock_settings.OPENAI_BASE_URL = "http://test-url"
        
        service = AIService()
        service.client = mock_client
        
        # Test generate_report
        case_data = {"description": "test case", "evidence": []}
        report, tokens = await service.generate_report(case_data)
        
        # Verify next_steps is added via safety check
        assert "next_steps" in report
        assert len(report["next_steps"]) == 3
        assert report["summary"] == "Test Summary"

@pytest.mark.asyncio
async def test_generate_report_with_next_steps():
    # Mock response WITH next_steps
    mock_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = '{"summary": "Test Summary", "next_steps": ["Step 1", "Step 2"]}'
    mock_response.usage.total_tokens = 100
    mock_client.chat.completions.create.return_value = mock_response

    with patch('app.services.ai_service.settings') as mock_settings:
        mock_settings.AI_PROVIDER = "openai"
        mock_settings.OPENAI_API_KEY = "test_key"
        mock_settings.OPENAI_BASE_URL = "http://test-url"
        
        service = AIService()
        service.client = mock_client
        
        report, tokens = await service.generate_report({"description": "test", "evidence": []})
        
        # Verify original next_steps preserved
        assert "next_steps" in report
        assert report["next_steps"] == ["Step 1", "Step 2"]
