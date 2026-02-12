import yaml
import os
import logging
from typing import Dict, Optional, Any

logger = logging.getLogger(__name__)

class PromptService:
    def __init__(self, base_dir: str = "app/core/prompts"):
        # Detect absolute path or use relative to current app directory
        if not os.path.isabs(base_dir):
            current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.base_dir = os.path.join(current_dir, "core", "prompts")
        else:
            self.base_dir = base_dir
            
        self.cache: Dict[str, Dict[str, Any]] = {}

    def load_versioned_prompt(self, name: str, version: str = "v1") -> Dict[str, Any]:
        """
        Loads a structured prompt from a versioned YAML file.
        Example: name="case_analysis", version="v1" -> loads "case_analysis_v1.yaml"
        """
        cache_key = f"{name}_{version}"
        
        # Check cache first
        if cache_key in self.cache:
            return self.cache[cache_key]
            
        file_path = os.path.join(self.base_dir, f"{name}_{version}.yaml")
        
        if not os.path.exists(file_path):
            logger.error(f"Prompt file not found: {file_path}")
            raise FileNotFoundError(f"Prompt file {file_path} does not exist.")

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                self.cache[cache_key] = data
                return data
        except Exception as e:
            logger.error(f"Failed to load prompt from {file_path}: {e}")
            raise e

    def get_prompt(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Legacy support for app/prompts.yaml
        """
        # For backward compatibility, check project root prompts.yaml
        try:
            legacy_path = "app/prompts.yaml"
            if os.path.exists(legacy_path):
                with open(legacy_path, "r", encoding="utf-8") as f:
                    prompts = yaml.safe_load(f) or {}
                    return prompts.get(key, default)
        except Exception:
            pass
        return default
