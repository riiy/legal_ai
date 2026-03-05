"""
CLI 入口 — 通过命令行运行评测系统的各个阶段。

用法:
    python -m prompt_eval generate --type case_analysis
    python -m prompt_eval run --type case_analysis [--versions v3 v4]
    python -m prompt_eval evaluate --results <path>
    python -m prompt_eval report --scores <path> [--results <path>]
    python -m prompt_eval full --type case_analysis [--versions v3 v4]
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

from prompt_eval.config import (
    TEST_CASES_DIR,
    discover_versions,
    ensure_dirs,
    get_supported_prompt_types,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("prompt_eval")


def cmd_generate(args: argparse.Namespace) -> None:
    """生成测试用例。"""
    from prompt_eval.test_data_generator import generate_test_cases

    output_dir = Path(args.output) if args.output else None
    path = generate_test_cases(args.type, output_dir)
    print(f"✅ 测试用例已生成: {path}")


def cmd_run(args: argparse.Namespace) -> None:
    """运行评测。"""
    from prompt_eval.runner import run_evaluation

    data_path = Path(args.data) if args.data else TEST_CASES_DIR / f"{args.type}.json"
    if not data_path.exists():
        print(f"❌ 测试用例文件不存在: {data_path}")
        print(f"   请先运行: python -m prompt_eval generate --type {args.type}")
        sys.exit(1)

    versions = args.versions if args.versions else None
    result = asyncio.run(run_evaluation(args.type, data_path, versions))
    print(f"✅ 评测完成: {result}")


def cmd_evaluate(args: argparse.Namespace) -> None:
    """对评测结果打分。"""
    from prompt_eval.evaluator import evaluate_results

    results_path = Path(args.results)
    if not results_path.exists():
        print(f"❌ 评测结果文件不存在: {results_path}")
        sys.exit(1)

    test_cases_path = Path(args.test_cases) if args.test_cases else None
    scores_path = asyncio.run(evaluate_results(results_path, test_cases_path))
    print(f"✅ 评分完成: {scores_path}")


def cmd_report(args: argparse.Namespace) -> None:
    """生成报告。"""
    from prompt_eval.reporter import generate_report

    scores_path = Path(args.scores)
    if not scores_path.exists():
        print(f"❌ 评分结果文件不存在: {scores_path}")
        sys.exit(1)

    eval_results_path = Path(args.results) if args.results else None
    report_path = generate_report(scores_path, eval_results_path)
    print(f"✅ 报告已生成: {report_path}")


def cmd_full(args: argparse.Namespace) -> None:
    """一键执行全流程: generate → run → evaluate → report。"""
    from prompt_eval.evaluator import evaluate_results
    from prompt_eval.reporter import generate_report
    from prompt_eval.runner import run_evaluation
    from prompt_eval.test_data_generator import generate_test_cases

    prompt_type = args.type
    versions = args.versions if args.versions else None

    print(f"🚀 开始全流程评测: {prompt_type}")
    print("=" * 60)

    # Step 1: Generate
    print("\n📋 Step 1/4: 生成测试用例...")
    tc_path = generate_test_cases(prompt_type)
    print(f"   ✅ {tc_path}")

    # Step 2: Run
    print(f"\n🔄 Step 2/4: 运行评测 (版本: {versions or '全部'})...")
    eval_path = asyncio.run(run_evaluation(prompt_type, tc_path, versions))
    print(f"   ✅ {eval_path}")

    # Step 3: Evaluate
    print("\n📊 Step 3/4: AI 评委打分...")
    scores_path = asyncio.run(evaluate_results(eval_path, tc_path))
    print(f"   ✅ {scores_path}")

    # Step 4: Report
    print("\n📝 Step 4/4: 生成对比报告...")
    report_path = generate_report(scores_path, eval_path)
    print(f"   ✅ {report_path}")

    print("\n" + "=" * 60)
    print("🎉 全流程完成！")
    print(f"   报告: {report_path}")
    print(f"   原始结果: {eval_path}")
    print(f"   评分详情: {scores_path}")


def cmd_list(args: argparse.Namespace) -> None:
    """列出可用的 prompt 类型和版本。"""
    types = get_supported_prompt_types()
    print("可用的 Prompt 类型及版本:")
    print("-" * 40)
    for pt in types:
        try:
            versions = discover_versions(pt)
            print(f"  {pt}: {', '.join(versions)}")
        except Exception as e:
            print(f"  {pt}: (错误: {e})")


def main() -> None:
    """CLI 入口。"""
    ensure_dirs()

    parser = argparse.ArgumentParser(
        prog="prompt_eval",
        description="Prompt 评测系统 — 对比评估不同版本 prompt 的输出质量",
    )
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # generate
    p_gen = subparsers.add_parser("generate", help="生成测试用例")
    p_gen.add_argument("--type", "-t", required=True, help="Prompt 类型")
    p_gen.add_argument("--output", "-o", help="输出目录")
    p_gen.set_defaults(func=cmd_generate)

    # run
    p_run = subparsers.add_parser("run", help="运行评测")
    p_run.add_argument("--type", "-t", required=True, help="Prompt 类型")
    p_run.add_argument("--data", "-d", help="测试用例 JSON 文件路径")
    p_run.add_argument("--versions", "-v", nargs="+", help="要评测的版本列表")
    p_run.set_defaults(func=cmd_run)

    # evaluate
    p_eval = subparsers.add_parser("evaluate", help="对评测结果打分")
    p_eval.add_argument("--results", "-r", required=True, help="评测结果 JSON 路径")
    p_eval.add_argument("--test-cases", "-tc", help="原始测试用例 JSON 路径")
    p_eval.set_defaults(func=cmd_evaluate)

    # report
    p_report = subparsers.add_parser("report", help="生成报告")
    p_report.add_argument("--scores", "-s", required=True, help="评分结果 JSON 路径")
    p_report.add_argument("--results", "-r", help="评测结果 JSON 路径（用于运行统计）")
    p_report.set_defaults(func=cmd_report)

    # full
    p_full = subparsers.add_parser("full", help="一键执行全流程")
    p_full.add_argument("--type", "-t", required=True, help="Prompt 类型")
    p_full.add_argument("--versions", "-v", nargs="+", help="要评测的版本列表")
    p_full.set_defaults(func=cmd_full)

    # list
    p_list = subparsers.add_parser("list", help="列出可用的 prompt 类型和版本")
    p_list.set_defaults(func=cmd_list)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
