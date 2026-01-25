
from openai import AsyncOpenAI
from app.config import settings
import json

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
        if not self.client:
            return "AI Service not configured (OPENAI_API_KEY missing)."

        system_prompt = """
        You are an empathetic and professional legal assistant helping a user describe their legal problem.
        Your goal is to gather enough information to form a clear case description.
        
        1.  Start by listening to the user's initial statement.
        2.  Ask ONE or TWO clarifying questions at a time. Do not overwhelm the user.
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
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI Error: {e}")
            return "Sorry, I am having trouble connecting to the legal brain right now. Please try again."

    async def analyze_evidence_needs(self, case_description: str) -> list[str]:
        """
        Analyzes the case description to suggest a list of evidence.
        Returns a list of strings.
        """
        if not self.client:
            return ["Evidence analysis unavailable."]

        prompt = f"""
        Based on the following legal case description, list 3-5 critical pieces of evidence the user should collect.
        Return ONLY a JSON array of strings, e.g., ["Medical Report", "Witness Statement"].
        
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
            # Ensure it's parsed as a list
            data = json.loads(content)
            # Handle potential different json structures if the model is creative, strictly we asked for array but json object enforcement might wrap it.
            # actually response_format={"type": "json_object"} requires the word JSON in the prompt, done.
            # But usually it returns {"evidence": [...]}. Let's be robust.
            if isinstance(data, list):
                return data
            return list(data.values())[0] if data else []
        except Exception as e:
            print(f"OpenAI Evidence Error: {e}")
            return ["Error gathering evidence suggestions."]

    async def generate_report(self, case_data: dict) -> dict:
        """
        Generates a case analysis report including win rate and verification.
        """
        if not self.client:
            return {"error": "AI Service not configured"}
            
        description = case_data.get("description", "")
        evidence = case_data.get("evidence", [])
        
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
            print(f"Report Gen Error: {e}")
            return {"error": "Failed to generate report"}

ai_service = AIService()
