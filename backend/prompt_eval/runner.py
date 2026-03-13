"""
评测运行器 — 对每个 prompt 版本运行测试用例，收集 AI 输出。
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from collections.abc import Callable, Coroutine
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from prompt_eval.config import RESULTS_DIR, discover_versions, ensure_dirs  # type: ignore

logger = logging.getLogger(__name__)


def _round2(val: float) -> float:
    return float(f"{val:.2f}")


async def _run_case_analysis(
    ai_service: Any,
    version: str,
    test_case: dict[str, Any],
) -> dict[str, Any]:
    """运行 case_analysis prompt 的一个测试用例。"""
    t0 = time.monotonic()
    try:
        result, tokens = await ai_service.analyze_case(
            case_description=test_case["case_description"],
            evidence_list=test_case.get("evidence_list", []),
            version=version,
        )
        elapsed = time.monotonic() - t0
        success = isinstance(result, dict) and "error" not in result
        return {
            "success": success,
            "output": result,
            "tokens_used": tokens,
            "elapsed_seconds": _round2(elapsed),
            "error": None if success else result.get("error"),
        }
    except Exception as e:
        return {
            "success": False,
            "output": None,
            "tokens_used": 0,
            "elapsed_seconds": _round2(time.monotonic() - t0),
            "error": str(e),
        }


async def _run_evidence_analysis(
    ai_service: Any,
    version: str,
    test_case: dict[str, Any],
) -> dict[str, Any]:
    """运行 evidence_analysis prompt 的一个测试用例。"""
    t0 = time.monotonic()
    try:
        # 直接调用 _render_and_generate 以支持版本参数
        result, tokens = await ai_service._render_and_generate(
            "evidence_analysis", version, {"case_description": test_case["case_description"]}, temperature=0.3
        )
        elapsed = time.monotonic() - t0
        success = isinstance(result, (list, dict)) and not (isinstance(result, dict) and "error" in result)
        return {
            "success": success,
            "output": result,
            "tokens_used": tokens,
            "elapsed_seconds": _round2(elapsed),
            "error": None,
        }
    except Exception as e:
        return {
            "success": False,
            "output": None,
            "tokens_used": 0,
            "elapsed_seconds": _round2(time.monotonic() - t0),
            "error": str(e),
        }


async def _run_verdict_generation(
    ai_service: Any,
    version: str,
    test_case: dict[str, Any],
) -> dict[str, Any]:
    """运行 verdict_generation prompt 的一个测试用例。"""
    t0 = time.monotonic()
    try:
        case_data = {
            "description": test_case["case_description"],
            "evidence": test_case.get("evidence_list", []),
        }
        case_data_json = json.dumps(case_data, indent=2, ensure_ascii=False)
        result, tokens = await ai_service._render_and_generate(
            "verdict_generation", version, {"case_data_json": case_data_json}, temperature=0.5
        )
        elapsed = time.monotonic() - t0
        return {
            "success": True,
            "output": result,
            "tokens_used": tokens,
            "elapsed_seconds": _round2(elapsed),
            "error": None,
        }
    except Exception as e:
        return {
            "success": False,
            "output": None,
            "tokens_used": 0,
            "elapsed_seconds": _round2(time.monotonic() - t0),
            "error": str(e),
        }


async def _run_chat_system(
    ai_service: Any,
    version: str,
    test_case: dict[str, Any],
) -> dict[str, Any]:
    """运行 chat_system prompt 的一个测试用例（多轮对话）。"""
    t0 = time.monotonic()
    try:
        history = [{"role": "user", "content": test_case["initial_message"]}]

        # 运行初始消息
        result, tokens = await ai_service._render_and_generate(
            "chat_system", version, {"context": ""}, history=history, temperature=0.5
        )

        turns = [{"user": test_case["initial_message"], "assistant": result, "tokens": tokens}]
        total_tokens = tokens

        # 运行后续消息
        for msg in test_case.get("follow_up_messages", []):
            if isinstance(result, dict):
                history.append({"role": "assistant", "content": json.dumps(result, ensure_ascii=False)})
            else:
                history.append({"role": "assistant", "content": str(result)})
            history.append({"role": "user", "content": msg})

            result, tokens = await ai_service._render_and_generate(
                "chat_system", version, {"context": ""}, history=history, temperature=0.5
            )
            total_tokens += tokens
            turns.append({"user": msg, "assistant": result, "tokens": tokens})

        elapsed = time.monotonic() - t0
        return {
            "success": True,
            "output": {"turns": turns},
            "tokens_used": total_tokens,
            "elapsed_seconds": _round2(elapsed),
            "error": None,
        }
    except Exception as e:
        return {
            "success": False,
            "output": None,
            "tokens_used": 0,
            "elapsed_seconds": _round2(time.monotonic() - t0),
            "error": str(e),
        }


# prompt_type → 运行函数映射
RunnerFn = Callable[[Any, str, dict[str, Any]], Coroutine[Any, Any, dict[str, Any]]]

_RUNNERS: dict[str, RunnerFn] = {
    "case_analysis": _run_case_analysis,
    "evidence_analysis": _run_evidence_analysis,
    "verdict_generation": _run_verdict_generation,
    "chat_system": _run_chat_system,
}


async def run_evaluation(
    prompt_type: str,
    test_cases_path: Path,
    versions: list[str] | None = None,
    output_dir: Path | None = None,
) -> Path:
    """
    对指定 prompt 类型的每个版本运行所有测试用例。

    Args:
        prompt_type: prompt 类型名称
        test_cases_path: 测试用例 JSON 文件路径
        versions: 要评测的版本列表（None = 全部版本）
        output_dir: 结果输出目录

    Returns:
        生成的评测结果 JSON 文件路径
    """
    ensure_dirs()
    target_dir = output_dir or Path(RESULTS_DIR)  # type: ignore

    # 延迟导入 AIService 以避免循环依赖
    from app.services.ai_service import AIService  # type: ignore

    ai_service = AIService()

    if not ai_service.client:
        raise RuntimeError("AI Service 未配置。请检查 .env 中的 API 密钥设置。")

    runner_fn = _RUNNERS.get(prompt_type)
    if not runner_fn:
        raise ValueError(f"不支持的 prompt 类型: {prompt_type}")

    # 加载测试用例
    with open(test_cases_path, encoding="utf-8") as f:
        test_data = json.load(f)

    all_versions = versions or discover_versions(prompt_type)
    test_cases = test_data["test_cases"]

    logger.info(f"开始评测 [{prompt_type}] — {len(all_versions)} 个版本 × {len(test_cases)} 个用例")

    results: dict[str, list[dict]] = {}

    for ver in all_versions:
        logger.info(f"  运行版本 {ver}...")
        ver_results = []

        for i, tc in enumerate(test_cases):
            tc_id = tc.get("id", f"tc_{i}")
            tc_name = tc.get("name", tc_id)
            logger.info(f"    [{i + 1}/{len(test_cases)}] {tc_name}")

            run_result = await runner_fn(ai_service, ver, tc)
            run_result["test_case_id"] = tc_id
            run_result["test_case_name"] = tc_name
            ver_results.append(run_result)

            # 短暂延迟以避免 rate limit
            await asyncio.sleep(1)

        results[ver] = ver_results

    # 汇总统计
    summary = {}
    total_tokens = 0
    for ver, ver_results in results.items():
        success_count = sum(1 for r in ver_results if r["success"])
        ver_tokens = sum(r["tokens_used"] for r in ver_results)
        total_tokens += ver_tokens
        summary[ver] = {
            "total": len(ver_results),
            "success": success_count,
            "failed": len(ver_results) - success_count,
            "total_tokens": ver_tokens,
            "avg_elapsed": _round2(sum(r["elapsed_seconds"] for r in ver_results) / max(len(ver_results), 1)),
        }

    output = {
        "prompt_type": prompt_type,
        "timestamp": datetime.now(UTC).isoformat(),
        "versions_tested": all_versions,
        "test_cases_count": len(test_cases),
        "total_tokens_used": total_tokens,
        "summary": summary,
        "results": results,
    }

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = target_dir / f"eval_{prompt_type}_{ts}.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2, default=str)

    logger.info(f"评测完成 → {output_path} (共使用 {total_tokens} tokens)")
    return output_path
