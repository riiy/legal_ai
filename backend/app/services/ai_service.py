import json
import re
import logging

from openai import AsyncOpenAI
from google import genai
from google.genai import types
from typing import Optional, Union

from app.config import settings
from app.services.case_tags_service import CaseTagsService
from app.services.prompt_service import PromptService

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.client = None
        self.provider = settings.AI_PROVIDER.lower()
        
        if self.provider == "openai" and settings.OPENAI_API_KEY:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_BASE_URL)
        elif self.provider == "gemini" and settings.GEMINI_API_KEY:
            self.client = genai.Client(api_key=settings.GEMINI_API_KEY, http_options={'api_version': 'v1alpha'})
        
        self.prompt_service = PromptService()

    async def _generate_response(self, messages: list, temperature: float = 0.5, response_format: str = None) -> tuple[str, int]:
        """
         Unified method to generate content from LLM provider.
         messages: List of dicts [{"role": "user/system", "content": "..."}] (OpenAI format)
         Returns: (response_text, tokens_used)
        """
        if not self.client:
            raise ValueError(f"AI Service ({self.provider}) not configured.")

        try:
            if self.provider == "gemini":
                # Convert OpenAI messages to Gemini contents
                gemini_contents = []
                system_instruction = None
                
                for msg in messages:
                    if msg["role"] == "system":
                        system_instruction = msg["content"]
                    else:
                        role = "user" if msg["role"] == "user" else "model"
                        gemini_contents.append(types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])]))
                
                config_params = {"temperature": temperature}
                if system_instruction:
                    config_params["system_instruction"] = system_instruction
                if response_format == "json_object":
                    config_params["response_mime_type"] = "application/json"

                response = await self.client.aio.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=gemini_contents,
                    config=types.GenerateContentConfig(**config_params)
                )
                
                return response.text, (response.usage_metadata.total_token_count if response.usage_metadata else 0)

            else:
                # OpenAI
                kwargs = {
                    "model": settings.OPENAI_MODEL,
                    "messages": messages,
                    "temperature": temperature,
                }
                if response_format:
                    kwargs["response_format"] = {"type": response_format}
                
                response = await self.client.chat.completions.create(**kwargs)
                
                tokens_used = 0
                if hasattr(response, 'usage') and response.usage:
                    tokens_used = response.usage.total_tokens
                
                return response.choices[0].message.content, tokens_used

        except Exception as e:
            logger.error(f"{self.provider.capitalize()} Generation Error: {e}", exc_info=True)
            raise e

    async def chat(self, history: list, context: str = "") -> str:
        # Trim history to avoid context overflow (keep last 10 messages)
        if len(history) > 10:
            history = history[-10:]
        """
        Conducts a guided conversation with the user to understand their legal problem.
        history: List of dicts [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
        """
        response_text, _ = await self.chat_with_tokens(history, context)
        return response_text

    async def chat_with_tokens(self, history: list, context: str = "") -> tuple[str, int]:
        """
        Conducts a guided conversation and returns both the response and token usage.
        Returns: (response_text, total_tokens_used)
        """
        if not self.client:
            return f"AI Service ({self.provider}) not configured.", 0

        system_prompt = self.prompt_service.get_prompt("chat_system", default="You are a legal assistant.")
        
        if "{context}" in system_prompt:
             formatted_system_prompt = system_prompt.format(context=context)
        else:
             formatted_system_prompt = system_prompt

        try:
             messages = [{"role": "system", "content": formatted_system_prompt}] + history
             return await self._generate_response(messages, temperature=0.5)
        except Exception:
            return "Sorry, I am having trouble connecting to the legal brain right now. Please try again.", 0

    def extract_win_rate(self, win_rate_str: str) -> Optional[int]:
        """
        Extracts an integer percentage from a win rate string (e.g., "75%" -> 75).
        """
        if not win_rate_str:
            return None
            
        # Try to find a number in the string
        match = re.search(r'(\d+)', win_rate_str)
        if match:
            val = int(match.group(1))
            # Basic validation: 0-100
            if 0 <= val <= 100:
                return val
        return None

    async def analyze_evidence_needs(self, case_description: str) -> tuple[list[dict], int]:
        """
        Analyzes the case description to suggest a list of evidence with initial status.
        Returns a list of dicts: [{"item": "Name", "status": "available" | "missing"}]
        """
        if not self.client:
            return [{"item": "Evidence analysis unavailable", "status": "missing"}], 0

        prompt_template = self.prompt_service.get_prompt("evidence_analysis")
        if prompt_template and "{case_description}" in prompt_template:
            prompt = prompt_template.format(case_description=case_description)
        else:
            # Fallback if prompt missing or invalid
            logger.warning("Using fallback prompt for evidence analysis")
            prompt = f"""
            Analyze the following case description and list 3-5 key pieces of evidence needed.
            Output JSON array: [{{"item": "name", "status": "available/missing", "proof_objective": "purpose of evidence"}}]
            
            Case: {case_description}
            """

        try:
            if self.provider == "gemini":
                response = await self.client.aio.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=[prompt],
                    config=types.GenerateContentConfig(
                        temperature=0.3,
                        response_mime_type="application/json"
                    )
                )
                content = response.text
                if hasattr(response, 'usage_metadata') and response.usage_metadata:
                    tokens_used = response.usage_metadata.total_token_count
                else:
                    tokens_used = 0
            else:
                response = await self.client.chat.completions.create(
                    model=settings.OPENAI_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                content = response.choices[0].message.content
                tokens_used = 0
                if hasattr(response, 'usage') and response.usage:
                    tokens_used = response.usage.total_tokens

            data = self._parse_json(content)
            
            if isinstance(data, list):
                return data, tokens_used
            
            # If wrapped in a key (common with json_object mode)
            if isinstance(data, dict) and data:
                first_key = list(data.keys())[0]
                if isinstance(data[first_key], list):
                    return data[first_key], tokens_used
                
            return [], tokens_used
        except Exception as e:
            logger.error(f"{self.provider.capitalize()} Evidence Error: {e}", exc_info=True)
            return [{"item": "Error gathering evidence suggestions", "status": "missing"}], 0

    async def generate_report(self, case_data: dict) -> tuple[dict, int]:
        """
        Generates a case analysis report including win rate and verification.
        """
        if not self.client:
            return {"error": "AI Service not configured"}, 0
            
        description = case_data.get("description", "")
        evidence = case_data.get("evidence", [])
        
        # Get available tags to help AI choose the right category
        tags_service = CaseTagsService()
        flattened_tags = []
        def get_leaf_names(nodes):
            names = []
            for node in nodes:
                if not node.get("children"):
                    names.append(node["name"])
                else:
                    names.extend(get_leaf_names(node["children"]))
            return names
        
        all_tags = get_leaf_names(tags_service.get_tags(max_depth=3))
        tags_hint = ", ".join(all_tags[:100]) # Give some examples but not all to avoid token bloat
        
        evidence_list = ', '.join([e['name'] for e in evidence]) if evidence else '暂无'
        
        prompt_template = self.prompt_service.get_prompt("case_report")
        if prompt_template:
            prompt = prompt_template.format(
                description=description,
                evidence_list=evidence_list,
                tags_hint=tags_hint
            )
        else:
            # Fallback prompt
            logger.warning("Using fallback prompt for case report")
            prompt = f"""
            Analyze the following case and generate a JSON report with title, summary, analysis (legal syllogism), win_rate, verdict_prediction (standard civil judgment format), next_steps, legal_field, success_justification, disclaimer.
            
            Case: {description}
            Evidence: {evidence_list}
            Tags Hint: {tags_hint}
            """
        
        try:
            messages = [{"role": "user", "content": prompt}]
            content, tokens_used = await self._generate_response(messages, temperature=0.4, response_format="json_object")
            logger.info(f"Report Generation Raw Output: {content}")

            report_data = self._parse_json(content)
            logger.info(f"Report Generation Parsed Output: {report_data}")
            # Ensure next_steps exists
            if "next_steps" not in report_data:
                logger.warning("AI response missing 'next_steps', adding default.")
                report_data["next_steps"] = [
                    "建议您即刻收集并保存所有相关证据，避免灭失。",
                    "尝试与对方进行友好协商，必要时可发送律师函。",
                    "如协商不成，请准备好起诉状向法院提起诉讼。"
                ]
            
            return report_data, tokens_used
        except Exception:
            return {"error": "Failed to generate report"}, 0
        except Exception as e:
            logger.error(f"{self.provider.capitalize()} Report Generation Error: {e}", exc_info=True)
            return {"error": "Failed to generate report"}, 0

    async def generate_verdict(self, case_data: dict) -> tuple[str, int]:
        """
        Generates a detailed simulated judgment verdict.
        Returns the verdict text string.
        """
        if not self.client:
            return "AI Service not configured", 0

        # Serialize case_data to JSON for the prompt
        case_data_json = json.dumps(case_data, indent=2, ensure_ascii=False)
        
        # Get prompt
        prompt_template = self.prompt_service.get_prompt("verdict_generation")
        if prompt_template and "{case_data_json}" in prompt_template:
             prompt = prompt_template.format(case_data_json=case_data_json)
        else:
             logger.warning("Using fallback prompt for verdict generation")
             prompt = f"Please generate a detailed simulated judgment for the following case data: {case_data_json}"

        try:
            messages = [{"role": "user", "content": prompt}]
            return await self._generate_response(messages, temperature=0.5)
        except Exception:
             return "Failed to generate verdict.", 0
        except Exception as e:
             logger.error(f"{self.provider.capitalize()} Verdict Generation Error: {e}", exc_info=True)
             return "Failed to generate verdict.", 0

    def _parse_json(self, content: str):
        """
        Robust JSON parser that handles code blocks and string cleanup.
        """
        try:
            # Try to find JSON in markdown code blocks
            match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', content)
            if match:
                content = match.group(1)
            
            # Clean up potential leading/trailing whitespace
            content = content.strip()
            return json.loads(content)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse JSON content: {content}")
            return {}
ai_service = AIService()
