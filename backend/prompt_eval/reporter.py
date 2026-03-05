"""
报告生成器 — 将评分结果转化为可读的 Markdown 对比报告。
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path

from prompt_eval.config import REPORTS_DIR, ensure_dirs

logger = logging.getLogger(__name__)


def generate_report(
    scores_path: Path,
    eval_results_path: Path | None = None,
    output_dir: Path | None = None,
) -> Path:
    """
    根据评分结果生成 Markdown 对比报告。

    Args:
        scores_path: evaluate_results 输出的评分 JSON
        eval_results_path: 原始评测结果 JSON（用于补充运行统计）
        output_dir: 报告输出目录

    Returns:
        生成的 Markdown 报告路径
    """
    ensure_dirs()
    target_dir = output_dir or REPORTS_DIR

    with open(scores_path, encoding="utf-8") as f:
        scores_data = json.load(f)

    eval_data = None
    if eval_results_path and eval_results_path.exists():
        with open(eval_results_path, encoding="utf-8") as f:
            eval_data = json.load(f)

    prompt_type = scores_data["prompt_type"]
    version_summaries = scores_data["version_summaries"]
    dimensions = scores_data["scoring_dimensions"]
    detailed_scores = scores_data["detailed_scores"]

    lines: list[str] = []

    # ── 标题 ───────────────────────────────────────────────────────────────
    lines.append(f"# Prompt 评测报告 — {prompt_type}")
    lines.append("")
    lines.append(f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")

    # ── 1. 版本总览 ─────────────────────────────────────────────────────────
    lines.append("## 1. 版本总览")
    lines.append("")

    # 排序：按综合分从高到低
    sorted_versions = sorted(
        version_summaries.items(),
        key=lambda x: x[1]["avg_weighted_score"],
        reverse=True,
    )

    lines.append("| 排名 | 版本 | 综合加权分 | 成功率 | 评测用例数 |")
    lines.append("|:----:|:----:|:---------:|:-----:|:--------:|")
    for rank, (ver, summary) in enumerate(sorted_versions, 1):
        success_rate = f"{summary['cases_successful']}/{summary['cases_evaluated']}"
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, str(rank))
        lines.append(
            f"| {medal} | **{ver}** | **{summary['avg_weighted_score']:.2f}** | {success_rate} | {summary['cases_evaluated']} |"
        )
    lines.append("")

    # ── 2. 运行统计（如有） ─────────────────────────────────────────────────
    if eval_data and "summary" in eval_data:
        lines.append("## 2. 运行统计")
        lines.append("")
        lines.append("| 版本 | Token 用量 | 平均耗时(s) | 成功 | 失败 |")
        lines.append("|:----:|:---------:|:----------:|:----:|:----:|")
        for ver, stats in eval_data["summary"].items():
            lines.append(
                f"| {ver} | {stats['total_tokens']:,} | {stats['avg_elapsed']:.1f} | {stats['success']} | {stats['failed']} |"
            )
        lines.append("")
        lines.append(f"> 总 Token 用量: **{eval_data.get('total_tokens_used', 0):,}**")
        lines.append("")

    # ── 3. 各维度对比 ───────────────────────────────────────────────────────
    lines.append("## 3. 各维度对比")
    lines.append("")

    versions_list = [v for v, _ in sorted_versions]

    # 表头
    header = "| 维度 | 权重 | " + " | ".join(versions_list) + " |"
    sep = "|:-----|:----:|" + "|:----:" * len(versions_list) + "|"
    lines.append(header)
    lines.append(sep)

    for dim in dimensions:
        dim_name = dim["name"]
        weight = dim["weight"]
        row = f"| {dim_name} | {weight} |"

        for ver in versions_list:
            ver_scores = detailed_scores.get(ver, [])
            dim_vals = []
            for sc in ver_scores:
                dim_data = sc.get("dimensions", {}).get(dim_name, {})
                if isinstance(dim_data, dict):
                    val = dim_data.get("score", "-")
                elif isinstance(dim_data, (int, float)):
                    val = dim_data
                else:
                    val = "-"
                if isinstance(val, (int, float)):
                    dim_vals.append(val)

            if dim_vals:
                avg = sum(dim_vals) / len(dim_vals)
                row += f" {avg:.1f} |"
            else:
                row += " - |"

        lines.append(row)

    lines.append("")

    # ── 4. 逐用例详情 ──────────────────────────────────────────────────────
    lines.append("## 4. 逐用例详情")
    lines.append("")

    # 获取所有测试用例 ID
    first_ver = versions_list[0] if versions_list else None
    if first_ver:
        tc_list = [(s["test_case_id"], s["test_case_name"]) for s in detailed_scores.get(first_ver, [])]

        for tc_id, tc_name in tc_list:
            lines.append(f"### {tc_name}")
            lines.append("")
            lines.append("| 版本 | 加权总分 | " + " | ".join(d["name"] for d in dimensions) + " |")
            lines.append("|:----:|:-------:|" + "|:----:" * len(dimensions) + "|")

            for ver in versions_list:
                ver_scores = detailed_scores.get(ver, [])
                tc_score = next((s for s in ver_scores if s["test_case_id"] == tc_id), None)
                if tc_score:
                    row = f"| {ver} | {tc_score['weighted_total']:.2f} |"
                    for dim in dimensions:
                        dim_data = tc_score.get("dimensions", {}).get(dim["name"], {})
                        if isinstance(dim_data, dict):
                            val = dim_data.get("score", "-")
                        elif isinstance(dim_data, (int, float)):
                            val = dim_data
                        else:
                            val = "-"
                        row += f" {val} |"
                    lines.append(row)

            # 评委评语
            lines.append("")
            for ver in versions_list:
                ver_scores = detailed_scores.get(ver, [])
                tc_score = next((s for s in ver_scores if s["test_case_id"] == tc_id), None)
                if tc_score and tc_score.get("overall_comment"):
                    lines.append(f"- **{ver}**: {tc_score['overall_comment']}")
            lines.append("")

    # ── 5. 结论 ────────────────────────────────────────────────────────────
    lines.append("## 5. 结论")
    lines.append("")
    if sorted_versions:
        best_ver, best_summary = sorted_versions[0]
        lines.append(f"**推荐版本: {best_ver}**（综合加权分 {best_summary['avg_weighted_score']:.2f}）")
        lines.append("")
        if len(sorted_versions) > 1:
            worst_ver, worst_summary = sorted_versions[-1]
            diff = best_summary["avg_weighted_score"] - worst_summary["avg_weighted_score"]
            lines.append(f"最佳版本 ({best_ver}) 比最低版本 ({worst_ver}) 高 **{diff:.2f}** 分。")
    lines.append("")
    lines.append("---")
    lines.append("*此报告由 Prompt 评测系统自动生成*")

    # 写入文件
    report_content = "\n".join(lines)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = target_dir / f"report_{prompt_type}_{ts}.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    logger.info(f"报告生成 → {output_path}")
    return output_path
