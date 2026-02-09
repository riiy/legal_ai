import yaml
import os
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class PromptService:
    def __init__(self, prompts_file: str = "app/prompts.yaml"):
        self.prompts_file = prompts_file
        self.prompts: Dict[str, str] = {}
        self.last_mtime: float = 0.0
        
        # Initial load
        self.load_prompts()

    def load_prompts(self) -> Dict[str, str]:
        """
        Loads prompts from the YAML file if modified.
        """
        if not os.path.exists(self.prompts_file):
            logger.warning(f"Prompts file not found: {self.prompts_file}")
            self.prompts = {}
            return self.prompts

        try:
            mtime = os.path.getmtime(self.prompts_file)
            if mtime > self.last_mtime:
                with open(self.prompts_file, "r", encoding="utf-8") as f:
                    self.prompts = yaml.safe_load(f) or {}
                self.last_mtime = mtime
                logger.info(f"Loaded prompts from {self.prompts_file}")
        except Exception as e:
            logger.error(f"Failed to load prompts from {self.prompts_file}: {e}")
            # Keep old prompts if reload fails to avoid downtime
        
        return self.prompts

    def get_prompts(self) -> Dict[str, str]:
        """
        Returns all prompts, reloading if necessary.
        """
        self.load_prompts()
        return self.prompts

    def get_prompt(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Returns a specific prompt by key.
        """
        prompts = self.get_prompts()
        return prompts.get(key, default)
