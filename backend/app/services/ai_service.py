
from openai import AsyncOpenAI
from app.config import settings
import json
import re
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.client = None
        if settings.OPENAI_API_KEY:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_BASE_URL)

    async def chat(self, history: list, context: str = "") -> str:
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
            return "AI Service not configured (OPENAI_API_KEY missing).", 0

        system_prompt = """
        You are an empathetic and professional legal assistant helping a user describe their legal problem.
        Your goal is to gather enough information to form a clear case description.
        
        1.  Start by listening to the user's initial statement.
        2.  Ask ONE clarifying questions at a time. Do not overwhelm the user.
        3.  Focus on: What happened? When? Where? Who is involved? What is the desired outcome? Any financial loss?
        4.  Be supportive but neutral. Do not promise specific legal outcomes, but say "This helps us understand your situation."
        
        Context about the case so far:
        {context}
        """

        messages = [{"role": "system", "content": system_prompt.format(context=context)}] + history

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                temperature=0.7,
            )
            response_text = response.choices[0].message.content
            # 获取token使用量
            tokens_used = 0
            if hasattr(response, 'usage') and response.usage:
                tokens_used = response.usage.total_tokens
            return response_text, tokens_used
        except Exception as e:
            logger.error(f"OpenAI Chat Error: {e}", exc_info=True)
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

    async def analyze_evidence_needs(self, case_description: str) -> list[dict]:
        """
        Analyzes the case description to suggest a list of evidence with initial status.
        Returns a list of dicts: [{"item": "Name", "status": "available" | "missing"}]
        """
        if not self.client:
            return [{"item": "Evidence analysis unavailable", "status": "missing"}]

        prompt = f"""
        Based on the following legal case description, list 3-5 critical pieces of evidence the user should collect.
        Determine if the user likely has it ("available") or needs to get it ("missing") based on the text. Default to "missing".
        
        Return ONLY a JSON array of objects, e.g., 
        [
            {{"item": "Medical Report", "status": "available"}}, 
            {{"item": "Witness Statement", "status": "missing"}}
        ]
        
        Case Description:
        {case_description}
        """

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            data = json.loads(content)
            
            if isinstance(data, list):
                return data
            
            # If wrapped in a key (common with json_object mode)
            first_key = list(data.keys())[0]
            if isinstance(data[first_key], list):
                return data[first_key]
                
            return []
        except Exception as e:
            logger.error(f"OpenAI Evidence Error: {e}", exc_info=True)
            return [{"item": "Error gathering evidence suggestions", "status": "missing"}]

    async def generate_report(self, case_data: dict) -> dict:
        """
        Generates a case analysis report including win rate and verification.
        """
        if not self.client:
            return {"error": "AI Service not configured"}
            
        description = case_data.get("description", "")
        evidence = case_data.get("evidence", [])
        
        # Get available tags to help AI choose the right category
        from app.services.case_tags_service import CaseTagsService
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
        
        all_tags = get_leaf_names(tags_service.get_tags())
        tags_hint = ", ".join(all_tags[:100]) # Give some examples but not all to avoid token bloat
        
        prompt = f"""
        Analyze this legal case.
        
        Description: {description}
        Evidence Provided: {', '.join([e['name'] for e in evidence]) if evidence else 'None'}
        
        Provide a JSON response with the following keys:
        - "summary": A brief professional summary of the facts.
        - "analysis": A legal analysis of the situation (strengths/weaknesses).
        - "win_rate": An estimated percentage likelihood of success (e.g., "70%").
        - "verdict_prediction": A simulated short judgment or outcome prediction.
        - "next_steps": A list of recommended next steps.
        - "legal_field": The specific legal field. Choose the most appropriate ONE from the standard list.
          Example categories: {tags_hint}...
        - "success_justification": A list of short strings justifying the predicted success rate.
        """
        
        try:
             response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
             return json.loads(response.choices[0].message.content)
        except Exception as e:
            logger.error(f"Report Generation Error: {e}", exc_info=True)
            return {"error": "Failed to generate report"}

ai_service = AIService()
