"""
自动评分器 — 结合规则检查和 AI 评委对 prompt 输出进行多维度打分。
"""

from __future__ import annotations

import asyncio
import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from prompt_eval.config import (
    RESULTS_DIR,
    SCORING_DIMENSIONS,
    ScoringDimension,
    ensure_dirs,
)

logger = logging.getLogger(__name__)


# ═════════════════════════════════════════════════════════════════════════════
# 规则检查（无需 AI 调用）
# ═════════════════════════════════════════════════════════════════════════════


def _rule_check_case_analysis(output: Any) -> dict[str, float]:
    """对 case_analysis 输出进行规则检查，返回各维度的基础分。"""
    scores: dict[str, float] = {}

    if not isinstance(output, dict):
        return {"format_correctness": 0.0, "structure_completeness": 0.0}

    # 格式正确性
    required_fields = [
        "title",
        "summary",
        "win_rate",
        "legal_field",
        "dispute_focus",
        "logic_chain",
        "evidence_evaluation",
        "verdict_forecast",
        "next_steps",
    ]
    present = sum(1 for f in required_fields if f in output)
    scores["format_correctness"] = round(present / len(required_fields) * 10, 1)

    # 结构完整性
    completeness = present / len(required_fields)
    # 检查嵌套结构
    if isinstance(output.get("logic_chain"), list) and len(output["logic_chain"]) > 0:
        completeness += 0.1
    if isinstance(output.get("evidence_evaluation"), dict):
        ee = output["evidence_evaluation"]
        if all(k in ee for k in ("strengths", "weaknesses")):
            completeness += 0.1
    if isinstance(output.get("dispute_focus"), list) and len(output["dispute_focus"]) > 0:
        completeness += 0.05
    scores["structure_completeness"] = round(min(completeness, 1.0) * 10, 1)

    # win_rate 类型检查
    wr = output.get("win_rate")
    if isinstance(wr, (int, float)) and 0 <= wr <= 100:
        scores["format_correctness"] = min(scores["format_correctness"] + 1.0, 10.0)

    return scores


def _rule_check_evidence_analysis(output: Any) -> dict[str, float]:
    """对 evidence_analysis 输出进行规则检查。"""
    scores: dict[str, float] = {}

    if not isinstance(output, list):
        return {"format_correctness": 0.0}

    scores["format_correctness"] = 10.0 if len(output) > 0 else 2.0

    # 检查每个条目结构
    valid = 0
    for item in output:
        if isinstance(item, dict) and all(k in item for k in ("item", "status", "proof_objective")):
            if item["status"] in ("available", "missing"):
                valid += 1

    if output:
        scores["status_accuracy"] = round(valid / len(output) * 10, 1)

    return scores


def _rule_check_chat_system(output: Any) -> dict[str, float]:
    """对 chat_system 输出进行规则检查。"""
    scores: dict[str, float] = {}

    if not isinstance(output, dict) or "turns" not in output:
        return {"format_correctness": 0.0}

    turns = output.get("turns", [])
    format_ok = 0
    for turn in turns:
        assistant = turn.get("assistant")
        if isinstance(assistant, dict):
            if "response" in assistant and "suggested_replies" in assistant:
                format_ok += 1

    scores["format_correctness"] = round(format_ok / max(len(turns), 1) * 10, 1)
    return scores


_RULE_CHECKERS = {
    "case_analysis": _rule_check_case_analysis,
    "evidence_analysis": _rule_check_evidence_analysis,
    "chat_system": _rule_check_chat_system,
}


# ═════════════════════════════════════════════════════════════════════════════
# AI 评委评分
# ═════════════════════════════════════════════════════════════════════════════

_JUDGE_PROMPT_TEMPLATE = """\
你是一位专业的 AI 法律系统评委。请对以下 AI 生成的法律内容进行评分。

# 评分任务
- **Prompt 类型**: {prompt_type}
- **测试用例**: {test_case_name}

# 原始输入
===== 案情描述 =====
{case_description}
===== 描述结束 =====

# AI 输出（待评分）
===== AI 输出 =====
{ai_output}
===== 输出结束 =====

# 评分维度
请对以下每个维度打 1-10 分（10 分最高），并给出简短理由：

{dimensions_text}

# 输出格式
请直接输出 JSON 对象，格式如下：
{{
  "scores": {{
{scores_template}
  }},
  "overall_comment": "整体评价（一句话）"
}}
"""


async def _ai_judge(
    ai_service: Any,
    prompt_type: str,
    test_case: dict[str, Any],
    ai_output: Any,
    dimensions: list[ScoringDimension],
) -> dict[str, Any]:
    """用 AI 评委对单个输出打分。"""
    dimensions_text = "\n".join(f"- **{d.name}** ({d.description})" for d in dimensions)
    scores_template = ",\n".join(f'    "{d.name}": {{"score": <1-10>, "reason": "<简短理由>"}}' for d in dimensions)

    output_str = json.dumps(ai_output, ensure_ascii=False, indent=2) if not isinstance(ai_output, str) else ai_output

    prompt = _JUDGE_PROMPT_TEMPLATE.format(
        prompt_type=prompt_type,
        test_case_name=test_case.get("name", test_case.get("id", "unknown")),
        case_description=test_case.get("case_description", test_case.get("initial_message", "")),
        ai_output=output_str[:8000],  # 截断过长输出
        dimensions_text=dimensions_text,
        scores_template=scores_template,
    )

    messages = [{"role": "user", "content": prompt}]

    try:
        content, tokens = await ai_service._generate_response(messages, temperature=0.2, response_format="json_object")
        parsed = ai_service._parse_json(content)
        return {
            "scores": parsed.get("scores", {}),
            "overall_comment": parsed.get("overall_comment", ""),
            "tokens": tokens,
        }
    except Exception as e:
        logger.error(f"AI 评委打分失败: {e}")
        return {"scores": {}, "overall_comment": f"评分失败: {e}", "tokens": 0}


# ═════════════════════════════════════════════════════════════════════════════
# 主评测流程
# ═════════════════════════════════════════════════════════════════════════════


async def evaluate_results(
    eval_results_path: Path,
    test_cases_path: Path | None = None,
    output_dir: Path | None = None,
) -> Path:
    """
    对评测结果进行打分。

    Args:
        eval_results_path: run_evaluation 输出的评测结果 JSON
        test_cases_path: 原始测试用例 JSON（用于获取输入上下文）
        output_dir: 评分结果输出目录

    Returns:
        评分结果 JSON 文件路径
    """
    ensure_dirs()
    target_dir = output_dir or RESULTS_DIR

    from app.services.ai_service import AIService

    ai_service = AIService()

    with open(eval_results_path, encoding="utf-8") as f:
        eval_data = json.load(f)

    prompt_type = eval_data["prompt_type"]
    dimensions = SCORING_DIMENSIONS.get(prompt_type, [])
    rule_checker = _RULE_CHECKERS.get(prompt_type)

    # 加载测试用例以获取原始输入
    test_cases_map: dict[str, dict] = {}
    if test_cases_path and test_cases_path.exists():
        with open(test_cases_path, encoding="utf-8") as f:
            tc_data = json.load(f)
        for tc in tc_data["test_cases"]:
            test_cases_map[tc.get("id", "")] = tc

    all_scores: dict[str, list[dict]] = {}

    for ver, ver_results in eval_data["results"].items():
        logger.info(f"评分版本 {ver}...")
        ver_scores = []

        for run in ver_results:
            tc_id = run["test_case_id"]
            tc = test_cases_map.get(tc_id, {})
            score_entry: dict[str, Any] = {
                "test_case_id": tc_id,
                "test_case_name": run["test_case_name"],
                "success": run["success"],
            }

            if not run["success"]:
                # 失败的用例得 0 分
                score_entry["dimensions"] = {d.name: {"score": 0, "reason": "运行失败"} for d in dimensions}
                score_entry["rule_scores"] = {}
                score_entry["weighted_total"] = 0.0
            else:
                output = run["output"]

                # 1. 规则检查
                rule_scores = rule_checker(output) if rule_checker else {}
                score_entry["rule_scores"] = rule_scores

                # 2. AI 评委评分
                if ai_service.client and tc:
                    judge_result = await _ai_judge(ai_service, prompt_type, tc, output, dimensions)
                    score_entry["dimensions"] = judge_result["scores"]
                    score_entry["overall_comment"] = judge_result["overall_comment"]
                    score_entry["judge_tokens"] = judge_result["tokens"]
                    await asyncio.sleep(1)  # rate limit
                else:
                    score_entry["dimensions"] = {}
                    score_entry["overall_comment"] = "AI 评委未配置"

                # 3. 计算加权总分
                total = 0.0
                weight_sum = 0.0
                for d in dimensions:
                    dim_scores = score_entry["dimensions"]
                    if d.name in dim_scores:
                        s = dim_scores[d.name]
                        score_val = s.get("score", 0) if isinstance(s, dict) else s
                        total += score_val * d.weight
                        weight_sum += d.weight
                    elif d.name in rule_scores:
                        total += rule_scores[d.name] * d.weight
                        weight_sum += d.weight

                score_entry["weighted_total"] = round(total / max(weight_sum, 1.0), 2)

            ver_scores.append(score_entry)

        all_scores[ver] = ver_scores

    # 汇总每个版本的平均分
    version_summaries = {}
    for ver, ver_scores in all_scores.items():
        avg_total = sum(s["weighted_total"] for s in ver_scores) / max(len(ver_scores), 1)
        version_summaries[ver] = {
            "avg_weighted_score": round(avg_total, 2),
            "cases_evaluated": len(ver_scores),
            "cases_successful": sum(1 for s in ver_scores if s["success"]),
        }

    output_data = {
        "prompt_type": prompt_type,
        "timestamp": datetime.now(UTC).isoformat(),
        "scoring_dimensions": [{"name": d.name, "description": d.description, "weight": d.weight} for d in dimensions],
        "version_summaries": version_summaries,
        "detailed_scores": all_scores,
    }

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = target_dir / f"scores_{prompt_type}_{ts}.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2, default=str)

    logger.info(f"评分完成 → {output_path}")
    return output_path
