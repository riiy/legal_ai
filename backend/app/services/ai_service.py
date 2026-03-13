import json
import logging
import re
import time
from typing import Any

# mypy: disable-error-code="assignment,arg-type,attr-defined"
from google import genai
from google.genai import types
from jinja2 import Template
from openai import AsyncOpenAI

from app.config import settings
from app.services.case_tags_service import CaseTagsService
from app.services.prompt_metrics_service import prompt_metrics_service
from app.services.prompt_service import PromptService

logger = logging.getLogger(__name__)


class AIService:
    def __init__(self):
        self.client = None
        self.provider = settings.AI_PROVIDER.lower()

        if self.provider == "openai" and settings.OPENAI_API_KEY:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_BASE_URL)
        elif self.provider == "gemini" and settings.GEMINI_API_KEY:
            self.client = genai.Client(api_key=settings.GEMINI_API_KEY, http_options={"api_version": "v1alpha"})

        self.prompt_service = PromptService()
        self.metrics = prompt_metrics_service

    async def _generate_response(
        self, messages: list, temperature: float = 0.5, response_format: str | None = None
    ) -> tuple[str, int]:
        if not self.client:
            raise ValueError(f"AI Service ({self.provider}) not configured.")

        try:
            if self.provider == "gemini":
                gemini_contents = []
                system_instruction = None

                for msg in messages:
                    if msg["role"] == "system":
                        system_instruction = msg["content"]
                    else:
                        role = "user" if msg["role"] == "user" else "model"
                        gemini_contents.append(
                            types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])])
                        )

                config_params = {"temperature": temperature}
                if system_instruction:
                    config_params["system_instruction"] = system_instruction
                if response_format == "json_object":
                    config_params["response_mime_type"] = "application/json"

                response = await self.client.aio.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=gemini_contents,
                    config=types.GenerateContentConfig(**config_params),
                )

                return response.text, (response.usage_metadata.total_token_count if response.usage_metadata else 0)

            else:
                kwargs = {
                    "model": settings.OPENAI_MODEL,
                    "messages": messages,
                    "temperature": temperature,
                }
                if response_format == "json_object":
                    kwargs["response_format"] = {"type": "json_object"}

                response = await self.client.chat.completions.create(**kwargs)  # type: ignore[call-overload]

                tokens_used = 0
                if hasattr(response, "usage") and response.usage:
                    tokens_used = response.usage.total_tokens

                return response.choices[0].message.content, tokens_used

        except Exception as e:
            logger.error(f"{self.provider.capitalize()} Generation Error: {e}", exc_info=True)
            raise e

    async def _render_and_generate(
        self,
        prompt_name: str,
        version: str,
        template_data: dict,
        history: list = None,
        response_format: str | None = "AUTO",
        temperature: float = 0.3,
    ) -> tuple[Any, int]:
        """
        Unified method to render structured prompts and generate AI responses.

        response_format: "AUTO" (default) reads output_format.type from the YAML
        config to determine the response format. Pass an explicit value to override.
        """
        t0 = time.monotonic()

        config = self.prompt_service.load_versioned_prompt(prompt_name, version)

        # Prepare data for template rendering
        structure = config.get("structure", {})
        render_data = {**config.get("meta", {}), "constraints": structure.get("constraints", []), **template_data}

        if "output_format" in structure and "schema" in structure["output_format"]:
            render_data["output_format_description"] = json.dumps(
                structure["output_format"]["schema"], indent=2, ensure_ascii=False
            )

        template = Template(config["prompt_template"])
        prompt_content = template.render(**render_data)

        # Auto-detect response_format from YAML output_format.type
        if response_format == "AUTO":
            output_type = structure.get("output_format", {}).get("type", "")
            if output_type in ("json", "json_array", "json_object"):
                response_format = "json_object"
            else:
                response_format = None

        # Build messages list — the rendered prompt already contains role/persona/goal
        # via the YAML template's # 角色 section, so no separate system message needed.
        messages = []

        if history:
            messages.extend(history)

        # The rendered prompt serves as the full instruction (system context + task)
        messages.append({"role": "user", "content": prompt_content})

        try:
            content, tokens_used = await self._generate_response(
                messages, temperature=temperature, response_format=response_format
            )
            latency_ms = (time.monotonic() - t0) * 1000

            # ── Metrics collection (sync, <0.2ms, deque.append only) ──
            json_parse_success = None
            json_repair_used = None
            parsed_result = content

            if response_format == "json_object":
                parsed, json_parse_success, json_repair_used = self._parse_json_with_metrics(content)
                parsed_result = parsed
            else:
                parsed = content

            try:
                self.metrics.collect(
                    prompt_type=prompt_name,
                    prompt_version=version,
                    total_tokens=tokens_used,
                    latency_ms=latency_ms,
                    provider=self.provider,
                    model=self._get_model_name(),
                    json_parse_success=json_parse_success,
                    json_repair_used=json_repair_used,
                    parsed_result=parsed_result,
                    is_success=True,
                    raw_output_sample=content if isinstance(content, str) else None,
                )
            except Exception:
                pass  # Never let metrics fail the main flow

            return parsed, tokens_used
        except Exception as e:
            # Record failure metric
            latency_ms = (time.monotonic() - t0) * 1000
            try:
                self.metrics.collect(
                    prompt_type=prompt_name,
                    prompt_version=version,
                    latency_ms=latency_ms,
                    provider=self.provider,
                    model=self._get_model_name(),
                    is_success=False,
                    error_type=type(e).__name__,
                    error_message=str(e)[:500],
                )
            except Exception:
                pass
            logger.error(f"Error in _render_and_generate for {prompt_name}: {e}")
            raise e

    def _get_model_name(self) -> str:
        """Return the current model name."""
        if self.provider == "gemini":
            return settings.GEMINI_MODEL
        return settings.OPENAI_MODEL

    async def _get_tags_hint(self) -> str:
        """
        Helper to get a list of available legal tags for AI guidance.
        """
        tags_service = CaseTagsService()

        def get_leaf_names(nodes):
            names = []
            for node in nodes:
                if not node.get("children"):
                    names.append(node["name"])
                else:
                    names.extend(get_leaf_names(node["children"]))
            return names

        tags = await tags_service.get_tags(max_depth=3)
        all_tags = get_leaf_names(tags)
        return ", ".join(all_tags[:100])

    async def analyze_case(
        self, case_description: str, evidence_list: list[dict[str, Any]], version: str = "v4"
    ) -> tuple[dict[str, Any], int]:
        """
        Structured case analysis using versioned prompts and Jinja2 templates.
        """
        evidence_str = (
            "\n".join(
                [
                    f"- {e.get('item', e.get('name', '未知'))} ({e.get('type', '未知')}): "
                    f"状态={e.get('status', '未知')}"
                    + (f"，证明目的：{e['proof_objective']}" if e.get("proof_objective") else "")
                    for e in evidence_list
                ]
            )
            if evidence_list
            else "暂无证据材料"
        )

        template_data = {
            "case_description": case_description,
            "evidence_status": evidence_str,
            "tags_hint": await self._get_tags_hint(),
        }

        try:
            result, tokens = await self._render_and_generate("case_analysis", version, template_data, temperature=0.3)
            # Safety check for next_steps
            if isinstance(result, dict) and "next_steps" not in result and "error" not in result:
                logger.warning("AI response missing 'next_steps', adding default.")
                result["next_steps"] = [
                    "建议您即刻收集并保存所有相关证据，避免灭失。",
                    "尝试与对方进行友好协商，必要时可发送律师函。",
                    "如协商不成，请准备好起诉状向法院提起诉讼。",
                ]
            return result, tokens
        except Exception:
            return {"error": "Failed to analyze case"}, 0

    async def chat(self, history: list, context: str = "") -> str:
        if len(history) > 10:
            history = history[-10:]
        response_text, _, _, _ = await self.chat_with_tokens(history, context)
        return response_text

    async def chat_with_tokens(self, history: list, context: str = "") -> tuple[str, list[str], int, str]:
        """
        Conducts a guided conversation using versioned prompts.
        Returns: (response_text, suggested_replies, tokens_used, reply_type)
        """
        if not self.client:
            return f"AI Service ({self.provider}) not configured.", [], 0, "single"

        try:
            content, tokens = await self._render_and_generate(
                "chat_system",
                "v5",
                {"context": context},
                history=history,
                temperature=0.5,
            )

            if isinstance(content, dict):
                response_text = content.get("response", "")
                suggested_replies = content.get("suggested_replies", [])
                reply_type = content.get("reply_type", "single")  # Default to single if not provided
                # Ensure suggested_replies is a list of strings
                if not isinstance(suggested_replies, list):
                    suggested_replies = []
                # Validate reply_type value
                if reply_type not in ["single", "multiple"]:
                    reply_type = "single"  # Default fallback
                return response_text, suggested_replies, tokens, reply_type

            # Fallback if response wasn't parsed as dict (shouldn't happen with response_format="json_object")
            return str(content), [], tokens, "single"

        except Exception as e:
            logger.error(f"Chat Error: {e}")
            return (
                "Sorry, I am having trouble connecting to the legal brain right now. Please try again.",
                [],
                0,
                "single",
            )

    def extract_win_rate(self, win_rate_str: str) -> int | None:
        """
        Extracts an integer percentage from a win rate string (e.g., "75%" -> 75).
        """
        if not win_rate_str:
            return None
        match = re.search(r"(\d+)", str(win_rate_str))
        if match:
            val = int(match.group(1))
            if 0 <= val <= 100:
                return val
        return None

    async def analyze_evidence_needs(self, case_description: str) -> tuple[list[dict], int]:
        """
        Analyzes the case description to suggest a list of evidence.
        """
        if not self.client:
            return [{"item": "Evidence analysis unavailable", "status": "missing"}], 0

        try:
            result, tokens = await self._render_and_generate(
                "evidence_analysis", "v3", {"case_description": case_description}, temperature=0.3
            )

            if isinstance(result, list):
                return result, tokens
            if isinstance(result, dict) and result:
                # Handle cases where AI wraps list in an object
                first_key = list(result.keys())[0]
                if isinstance(result[first_key], list):
                    return result[first_key], tokens
            return [], tokens
        except Exception as e:
            logger.error(f"Evidence Needs Error: {e}", exc_info=True)
            return [{"item": "Error gathering evidence suggestions", "status": "missing"}], 0

    async def generate_report(self, case_data: dict) -> tuple[dict, int]:
        """
        Legacy support for existing generate_report calls, but redirecting to analyze_case logic.
        """
        description = case_data.get("description", "")
        evidence = case_data.get("evidence", [])
        return await self.analyze_case(description, evidence)

    async def generate_verdict(self, case_data: dict) -> tuple[str, int]:
        """
        Generates a detailed simulated judgment verdict.
        """
        if not self.client:
            return "AI Service not configured", 0

        case_data_json = json.dumps(case_data, indent=2, ensure_ascii=False)

        try:
            content, tokens = await self._render_and_generate(
                "verdict_generation", "v3", {"case_data_json": case_data_json}, temperature=0.5
            )
            return content, tokens
        except Exception as e:
            logger.error(f"Verdict Generation Error: {e}")
            return "Failed to generate verdict.", 0

    @staticmethod
    def _repair_json_quotes(raw: str) -> str:
        """
        Attempt to fix unescaped double-quotes inside JSON string values.

        Walks the string character by character.  When inside a JSON string,
        any `"` that is NOT followed by a JSON structural character
        (, : } ] or whitespace/EOF) is treated as an interior quote that
        the LLM forgot to escape, and is replaced with `\"`.
        """
        result: list[str] = []
        i = 0
        in_string = False
        n = len(raw)

        while i < n:
            ch = raw[i]

            if ch == "\\" and in_string:
                # Escaped character — keep the pair as-is
                result.append(raw[i : i + 2])
                i += 2
                continue

            if ch == '"':
                if not in_string:
                    # Opening quote of a JSON string
                    in_string = True
                    result.append(ch)
                else:
                    # We're inside a string and hit a `"`.
                    # Decide: is this the *closing* quote, or an interior one?
                    # Look ahead at the next non-whitespace character.
                    j = i + 1
                    while j < n and raw[j] in " \t\r\n":
                        j += 1
                    next_ch = raw[j] if j < n else ""
                    if next_ch in ("", ",", ":", "}", "]"):
                        # Looks like a real closing quote
                        in_string = False
                        result.append(ch)
                    else:
                        # Interior quote — escape it
                        result.append('\\"')
                i += 1
                continue

            result.append(ch)
            i += 1

        return "".join(result)

    def _parse_json(self, content: str) -> dict[str, Any] | list:
        """Parse JSON from AI output. Legacy method (no metrics)."""
        parsed, _, _ = self._parse_json_with_metrics(content)
        return parsed

    def _parse_json_with_metrics(self, content: str) -> tuple[dict[str, Any] | list, bool, bool]:
        """
        Parse JSON and return (result, parse_success, repair_used).
        """
        # Strip markdown code-fence wrapper if present
        match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", content)
        if match:
            content = match.group(1)
        content = content.strip()

        # Fast path: try direct parse
        try:
            return json.loads(content), True, False
        except json.JSONDecodeError:
            pass

        # Fallback: attempt to repair unescaped interior quotes
        try:
            repaired = self._repair_json_quotes(content)
            parsed = json.loads(repaired)
            logger.info("Successfully parsed JSON after repairing unescaped quotes")
            return parsed, True, True
        except json.JSONDecodeError:
            logger.error(f"Failed to parse JSON content: {content}")
            return {"error": "Failed to parse AI response as JSON"}, False, False


ai_service = AIService()
