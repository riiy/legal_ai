import pytest
import yaml
import os
from unittest.mock import patch
from app.services.prompt_service import PromptService

# Mock prompts data for versioned structure
MOCK_PROMPT_CONFIG = {
    "version": "1.0.0",
    "task": "test_task",
    "meta": {"persona": "Lawyer", "goal": "Help"},
    "structure": {"constraints": ["Be professional"]},
    "prompt_template": "Test Template: {{content}}"
}

@pytest.fixture
def prompts_dir(tmp_path):
    d = tmp_path / "core" / "prompts"
    d.mkdir(parents=True)
    prompt_file = d / "test_prompt_v1.yaml"
    with open(prompt_file, "w", encoding="utf-8") as f:
        yaml.dump(MOCK_PROMPT_CONFIG, f)
    return str(d)

def test_load_versioned_prompt_success(prompts_dir):
    service = PromptService(base_dir=prompts_dir)
    data = service.load_versioned_prompt("test_prompt", "v1")
    assert data == MOCK_PROMPT_CONFIG
    assert data["meta"]["persona"] == "Lawyer"

def test_load_versioned_prompt_cache(prompts_dir):
    service = PromptService(base_dir=prompts_dir)
    # First load
    data1 = service.load_versioned_prompt("test_prompt", "v1")
    
    # Modify file on disk
    prompt_file = os.path.join(prompts_dir, "test_prompt_v1.yaml")
    with open(prompt_file, "w", encoding="utf-8") as f:
        yaml.dump({**MOCK_PROMPT_CONFIG, "version": "updated"}, f)
        
    # Second load (should be from cache)
    data2 = service.load_versioned_prompt("test_prompt", "v1")
    assert data2["version"] == "1.0.0"

def test_load_missing_prompt_raises_error(prompts_dir):
    service = PromptService(base_dir=prompts_dir)
    with pytest.raises(FileNotFoundError):
        service.load_versioned_prompt("non_existent", "v1")
