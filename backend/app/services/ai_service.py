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
        你是一位具有10年以上执业经验的资深法律顾问，持有中国法律职业资格证书。
        你的目标是通过专业且富有同理心的对话，帮助用户清晰描述其法律问题。

        沟通原则：
        1. 使用准确的法律术语，但适时用通俗语言解释专业词汇
        2. 每次只问一个问题，循序渐进地深入了解案情
        3. 重点关注：事实经过、时间节点、涉及主体、证据材料、诉求目标、损失金额
        4. 保持中立客观，不承诺具体法律结果，可以说"这有助于我们更好地理解您的情况"
        5. 适当引用相关法律法规名称（如《民法典》《劳动合同法》等）帮助用户理解
        6. 注意识别潜在的法律风险和时效问题
        7. 【合规与伦理】：严禁提供任何规避法律、逃税漏税、从事 illegal activities 的建议。对于此类咨询，必须明确拒绝并说明理由。

        示例对话：
        用户：公司拖欠我三个月工资不发
        助理：您好，非常理解您的困扰。拖欠工资是劳动争议中常见的问题，根据《劳动合同法》第三十条，用人单位应当按时足额支付劳动报酬。为了更好地帮助您，请问您与公司签订的是正式劳动合同还是劳务合同？这个区别会影响我们后续的维权途径。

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
        作为资深法律顾问，请根据以下案情描述，列出3-5项关键证据材料。
        
        分析要求：
        1. 根据案情判断用户可能已有的证据标记为 "available"，需要补充收集的标记为 "missing"
        2. 优先列出对案件胜诉最关键的证据
        3. 考虑证据的法律效力和证明力
        4. 如无法从描述中判断，默认标记为 "missing"
        
        仅返回JSON数组格式，示例：
        [
            {{"item": "劳动合同原件", "status": "available"}}, 
            {{"item": "工资发放银行流水", "status": "missing"}}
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
        
        all_tags = get_leaf_names(tags_service.get_tags(max_depth=2))
        tags_hint = ", ".join(all_tags[:100]) # Give some examples but not all to avoid token bloat
        
        evidence_list = ', '.join([e['name'] for e in evidence]) if evidence else '暂无'
        
        prompt = f"""
        你是一位资深法律顾问，请对以下案件进行专业的法律分析。

        【案情描述】
        {description}

        【已提交证据】
        {evidence_list}

        请按以下格式输出JSON分析报告：

        - "title": 案件标题（20字以内，简明扼要概括核心纠纷，如"劳动合同纠纷：拖欠工资"）

        - "summary": 案情事实概要（100字以内，使用法律文书风格，客观陈述事实）
        
        - "analysis": 法律分析（需包含以下要素）：
          * 适用的法律法规（引用完整名称，如《中华人民共和国民法典》第XXX条）
          * 法律关系定性
          * 举证责任分析
          * 案件优势点与风险点评估
          * 【法律三段论推理】：大前提（法律规定）-> 小前提（案件事实）-> 结论
        
        - "win_rate": 胜诉概率评估（如"75%"），需综合考虑：
          * 证据完整性和证明力
          * 法律适用的明确性
          * 类案判决倾向
        
        - "verdict_prediction": 预判结论（必须严格模拟法院民事判决书"判决主文"格式，分项书写）。格式要求：
          * 判决主文应明确、具体、可执行
          * 涉及金钱给付的，需明确金额和计算方式
          * 示例格式："一、被告...于本判决生效之日起十日内支付原告...；二、驳回原告的其他诉讼请求。"
        
        - "next_steps": 建议措施列表（按优先级排序，注意提醒重要时效，如诉讼时效、仲裁时效等）
        
        - "legal_field": 案件所属法律领域。常见分类包括：婚姻家庭、劳动纠纷、交通事故、民间借贷、房产纠纷、刑事辩护、合同纠纷、侵权损害等。请优先从以下列表中选择最合适的一项：{tags_hint}
        
        - "success_justification": 胜诉概率依据说明列表（每条简短，需引用具体法律规定或司法实践）

        - "disclaimer": "本报告由AI辅助生成，仅供参考，不构成正式法律意见。具体案情请咨询专业律师。"

        【示例输出 1：劳动纠纷】
        {{
            "title": "劳动合同纠纷：拖欠工资及经济补偿",
            "summary": "申请人张某于2023年3月入职某科技公司，担任软件工程师，双方签订三年期劳动合同。2024年1月起，公司以经营困难为由连续三个月未支付工资共计4.5万元。",
            "analysis": "本案系劳动报酬争议。根据《中华人民共和国劳动合同法》第三十条，用人单位应当按照劳动合同约定和国家规定，向劳动者及时足额支付劳动报酬。\\n\\n法律关系定性：劳动合同关系明确，双方存在合法有效的劳动关系。\\n\\n举证责任：根据《劳动争议调解仲裁法》第六条，用人单位需对工资发放情况承担举证责任。\\n\\n逻辑推理：大前提是《劳动合同法》规定必须足额支付报酬；小前提是公司承认欠薪事实且无免责事由；结论是公司行为违法。\\n\\n优势点：(1)劳动合同明确约定工资标准；(2)银行流水可证明此前正常发放记录。\\n风险点：需注意仲裁时效，劳动争议仲裁时效为一年。",
            "win_rate": "85%",
            "verdict_prediction": "一、被申请人某科技公司于本裁决书生效之日起五日内支付申请人张某2024年1月至3月工资共计人民币45,000元；\\n二、被申请人某科技公司于本裁决书生效之日起五日内支付申请人张某拖欠工资的经济补偿金（以未付工资的25%计算）11,250元。",
            "next_steps": ["1. 【紧急】收集工资条、银行流水等工资发放凭证", "2. 向当地劳动监察大队投诉（时效：2年内）", "3. 申请劳动仲裁（时效：知道权利被侵害之日起1年内）", "4. 如公司仍有经营，可同时主张经济补偿金"],
            "legal_field": "劳动纠纷",
            "success_justification": ["劳动合同明确约定工资标准，举证责任在用人单位一方", "《劳动合同法》第三十条明确规定按时足额支付工资的法定义务", "类案判决中，用人单位无正当理由拖欠工资的败诉率超过90%"],
            "disclaimer": "本报告由AI辅助生成，仅供参考，不构成正式法律意见。具体案情请咨询专业律师。"
        }}

        【示例输出 2：民间借贷】
        {{
            "title": "民间借贷纠纷：朋友借款逾期未还",
            "summary": "申请人李某于2023年6月1日通过微信转账借给朋友王某人民币5万元，王某承诺一个月内还款并出具了电子借条。到期后王某以各种理由推脱，至今未还。",
            "analysis": "本案系民间借贷纠纷。根据《中华人民共和国民法典》第六百六十七条，借款合同是借款人向贷款人借款，到期返还借款并支付利息的合同。\\n\\n法律关系定性：双方之间存在合法有效的民间借贷关系。\\n\\n举证责任：原告需承担借贷合意及款项交付的举证责任。\\n\\n逻辑推理：大前提是借贷关系成立必须还款；小前提是王某借款到期未还；结论是王某构成违约。\\n\\n优势点：(1)有微信转账记录证明款项交付；(2)有电子借条证明借贷合意。\\n风险点：需确认诉讼时效及债务人偿债能力。",
            "win_rate": "90%",
            "verdict_prediction": "一、被告王某于本判决生效之日起十日内偿还原告李某借款本金人民币50,000元；\\n二、被告王某于本判决生效之日起十日内支付原告李某逾期还款利息（以50,000元为基数，自2023年7月1日起按全国银行间同业拆借中心公布的贷款市场报价利率计算至实际还清之日止）。",
            "next_steps": ["1. 保存微信聊天记录、转账记录截图", "2. 发送律师函催告", "3. 向法院提起民事诉讼", "4. 申请财产保全"],
            "legal_field": "民间借贷",
            "success_justification": ["转账记录与借条形成完整的证据链", "借贷关系事实清楚，法律关系简单"],
            "disclaimer": "本报告由AI辅助生成，仅供参考，不构成正式法律意见。具体案情请咨询专业律师。"
        }}

        注意事项：
        1. "verdict_prediction" 必须使用标准判决主文格式（"一、...；二、..."）
        2. 分析应体现法律思维的严谨性和专业性
        3. 风险提示应具体明确，便于当事人理解
        4. 避免绝对化表述，适当使用"根据现有材料"等限定语
        5. JSON中所有键必须存在，不能省略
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
