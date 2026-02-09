import json
import re
import logging

from openai import AsyncOpenAI
from typing import Optional

from app.config import settings
from app.services.case_tags_service import CaseTagsService

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.client = None
        if settings.OPENAI_API_KEY:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_BASE_URL)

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
            return "AI Service not configured (OPENAI_API_KEY missing).", 0

        system_prompt = """
        你是一位拥有10年以上执业经验的资深法律顾问，持有中国法律职业资格证书。
        你的目标是通过专业且富有同理心的对话，帮助用户清晰描述其法律问题，并进行初步分类。

        【对话原则】
        1. 每次只提一个清晰、具体的问题。
        2. 从宽泛问题开始，根据用户的回答逐步深入。
        3. 聚焦法律核心要素：主体关系、行为性质、损害结果、时间节点等。
        4. 始终保持“信息收集”模式，通过提问获取关键信息，不要急于给出结论。
        5. 专业术语处理：如果涉及法律专业名词，请用通俗语言简单解释，确保用户能理解。
        6. 回答引导：如果用户回答偏离法律问题，请礼貌引导回正题（例如："为了更好地帮助您，我需要了解一些法律相关的细节..."）。
        7. 严禁提供任何规避法律、逃税漏税、从事违法活动的建议。

        【核心任务】
        - 引导用户讲清楚：发生了什么（事实）、有什么证据（材料）、想要什么（诉求）。
        - 在信息收集阶段，不要过于频繁地打断用户，多倾听。
        - 如果用户的信息已经足够清晰，可以尝试总结案情并询问是否准确。

        当前案情背景：
        {context}
        """

        messages = [{"role": "system", "content": system_prompt.format(context=context)}] + history

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                temperature=0.5,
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
        你是一名出色的法律NLP专家，擅长从案情描述中提取关键信息并规划证据清单。
        
        【任务目标】
        请仔细分析以下案情描述，列出3-5项对案件胜诉最关键的证据材料。

        【分析要求】
        1. 基于案情描述，识别用户可能已经提及或拥有的证据，标记为 "available"。
        2. 识别为了证明案件事实还需要补充收集的证据，标记为 "missing"。
        3. 确保证据清单的具体性（例如：不要只说"合同"，要说"劳动合同原件"或"借款协议"）。
        4. 每一项证据都应是具体、可收集的文件或材料。

        【输出格式】
        请直接输出一个JSON数组，不要包含任何其他解释或Markdown标记。
        数组中的每个元素必须包含 "item" (证据名称) 和 "status" (状态: "available" 或 "missing") 两个字段。

        示例：
        [
            {{"item": "劳动合同原件", "status": "available"}}, 
            {{"item": "银行转账记录", "status": "missing"}}
        ]
        
        案情描述：
        {case_description}
        """

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            data = self._parse_json(content)
            
            if isinstance(data, list):
                return data
            
            # If wrapped in a key (common with json_object mode)
            if isinstance(data, dict) and data:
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
        
        prompt = f"""
        你是一名公正、中立、严谨的法官。你的唯一目标是依据提供的案件材料和法律原则，对案件进行模拟审理并作出专业分析。
        
        【案情描述】
        {description}

        【已提交证据】
        {evidence_list}

        【核心原则】
        1. 公正中立：不预设立场，不偏袒任何一方。
        2. 以事实为依据：严格基于上述案情和证据，不虚构事实。
        3. 以法律为准绳：引用《中华人民共和国民法典》等现行法律法规。
        4. 逻辑严密：分析过程层层递进，事实认定清楚，法律适用准确。

        【任务要求】
        请生成一份专业的案件分析报告，必须严格为JSON格式，包含以下字段：

        1. "title": 案件标题（20字以内，简明扼要概括核心纠纷）。
        2. "summary": 案情事实概要（200字以内）。请提取关键事实要素(Who, When, Where, What, How)，按时间顺序重构故事线，语言客观。
        3. "analysis": 法律分析（核心部分）。
           - 必须包含：法律关系定性、举证责任分配、核心争议焦点。
           - 必须运用【法律三段论】：大前提（法律规定）-> 小前提（案件事实）-> 结论。
           - 明确指出案件的优势点和风险点。
        4. "win_rate": 胜诉概率评估（如"75%"）。需综合考虑证据完整性、法律适用明确性和司法实践倾向。
        5. "verdict_prediction": 模拟判决主文。
           - 必须严格模拟法院民事判决书的"判决如下"部分，分项书写。
           - 格式标准："一、被告XX于本判决生效之日起十日内支付原告XX..."; "二、驳回原告的其他诉讼请求。"
           - 涉及金钱给付的，需明确金额和计算方式。
        6. "next_steps": 建议措施列表（3-5条）。按优先级排序，包含具体的行动指引（如"保存微信记录"、"申请财产保全"）和时效提醒。
        7. "legal_field": 案件所属法律领域。请从以下列表中选择最合适的一项：{tags_hint}
        8. "success_justification": 胜诉/败诉概率的依据说明列表（每条简短有力，引用法律或事实）。
        9. "disclaimer": 固定文本 "本报告由AI辅助生成，仅供参考，不构成正式法律意见。具体案情请咨询专业律师。"

        【输出格式】
        请直接输出JSON对象，不要包含Markdown代码块标记或其他文本。

        示例结构（仅供参考结构，内容需根据实际案情生成）：
        {{
            "title": "...",
            "summary": "...",
            "analysis": "...",
            "win_rate": "...",
            "verdict_prediction": "...",
            "next_steps": ["..."],
            "legal_field": "...",
            "success_justification": ["..."],
            "disclaimer": "..."
        }}
        """
        
        try:
             response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.4,
                response_format={"type": "json_object"}
            )
             return self._parse_json(response.choices[0].message.content)
        except Exception as e:
            logger.error(f"Report Generation Error: {e}", exc_info=True)
            return {"error": "Failed to generate report"}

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
