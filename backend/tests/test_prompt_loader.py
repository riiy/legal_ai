import pytest
import yaml
import os
from unittest.mock import patch, mock_open
from app.services.prompt_service import PromptService

# Mock prompts data
MOCK_PROMPTS = {
    "chat_system": "System prompt for chat",
    "evidence_analysis": "Prompt for evidence",
    "case_report": "Prompt for report"
}

@pytest.fixture
def mock_yaml_file(tmp_path):
    prompts_file = tmp_path / "prompts.yaml"
    with open(prompts_file, "w", encoding="utf-8") as f:
        yaml.dump(MOCK_PROMPTS, f)
    return str(prompts_file)

def test_load_prompts_success(mock_yaml_file):
    service = PromptService(prompts_file=mock_yaml_file)
    prompts = service.get_prompts()
    assert prompts == MOCK_PROMPTS
    assert prompts["chat_system"] == "System prompt for chat"

def test_get_prompt_key(mock_yaml_file):
    service = PromptService(prompts_file=mock_yaml_file)
    assert service.get_prompt("chat_system") == "System prompt for chat"
    assert service.get_prompt("non_existent") is None

def test_missing_file_returns_empty_dict():
    service = PromptService(prompts_file="non_existent.yaml")
    assert service.get_prompts() == {}

def test_hot_reload(mock_yaml_file):
    service = PromptService(prompts_file=mock_yaml_file)
    
    # First load
    assert service.get_prompt("chat_system") == "System prompt for chat"
    
    # Modify file
    new_prompts = MOCK_PROMPTS.copy()
    new_prompts["chat_system"] = "Updated prompt"
    with open(mock_yaml_file, "w", encoding="utf-8") as f:
        yaml.dump(new_prompts, f)
        
    # Force modification time update (sometimes fast tests race condition)
    os.utime(mock_yaml_file, None)
    
    # Check if updated
    assert service.get_prompt("chat_system") == "Updated prompt"
