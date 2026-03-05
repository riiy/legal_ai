"""
评测系统配置：prompt 版本发现、评分维度定义、路径常量。
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

# ── 路径常量 ─────────────────────────────────────────────────────────────────

# prompt_eval/ 所在目录
_MODULE_DIR = Path(__file__).resolve().parent

# backend/ 根目录
BACKEND_DIR = _MODULE_DIR.parent

# 存放 YAML prompt 的目录
PROMPTS_DIR = BACKEND_DIR / "app" / "core" / "prompts"

# 存放评测数据的目录
DATA_DIR = _MODULE_DIR / "data"
TEST_CASES_DIR = DATA_DIR / "test_cases"
RESULTS_DIR = DATA_DIR / "results"
REPORTS_DIR = DATA_DIR / "reports"

# registry.json 路径
REGISTRY_PATH = PROMPTS_DIR / "registry.json"


# ── 评分维度 ─────────────────────────────────────────────────────────────────


@dataclass
class ScoringDimension:
    """一个评分维度。"""

    name: str
    description: str
    weight: float = 1.0


# 按 prompt 类型定义评分维度
SCORING_DIMENSIONS: dict[str, list[ScoringDimension]] = {
    "case_analysis": [
        ScoringDimension("legal_accuracy", "法律条文引用是否正确，案由判断是否合理", 2.0),
        ScoringDimension("reasoning_depth", "法律三段论推导是否充分，争议焦点是否完整", 2.0),
        ScoringDimension(
            "structure_completeness", "输出是否包含所有必要字段（title/summary/win_rate/logic_chain 等）", 1.5
        ),
        ScoringDimension("readability", "语言是否通俗易懂，普通用户能否理解", 1.0),
        ScoringDimension("format_correctness", "JSON 格式是否有效，字段类型是否正确", 1.0),
        ScoringDimension("evidence_analysis", "对证据的评估是否到位，是否指出关键缺失", 1.5),
    ],
    "evidence_analysis": [
        ScoringDimension("completeness", "证据清单是否覆盖案件所需的全部关键证据", 2.0),
        ScoringDimension("proof_objective_quality", "每项证据的证明目的是否准确、具体", 2.0),
        ScoringDimension("priority_ordering", "证据是否按重要程度正确排序", 1.0),
        ScoringDimension("status_accuracy", "available/missing 状态标注是否正确", 1.5),
        ScoringDimension("format_correctness", "JSON 数组格式是否有效", 1.0),
    ],
    "verdict_generation": [
        ScoringDimension("legal_format", "判决书格式是否符合中国法院判决书规范", 2.0),
        ScoringDimension("legal_accuracy", "法律适用和判项内容是否准确", 2.0),
        ScoringDimension("completeness", "判决书各部分是否完整（首部、事实、理由、判项）", 1.5),
        ScoringDimension("language_quality", "措辞是否严谨、规范", 1.0),
    ],
    "chat_system": [
        ScoringDimension("guidance_quality", "引导提问是否有效、循序渐进", 2.0),
        ScoringDimension("empathy", "是否展现了适度的同理心", 1.0),
        ScoringDimension("suggested_replies_quality", "建议回复是否合理、有帮助", 1.5),
        ScoringDimension("professional_accuracy", "法律知识是否准确", 1.5),
        ScoringDimension("format_correctness", "JSON 格式是否正确", 1.0),
    ],
}


# ── 版本发现 ─────────────────────────────────────────────────────────────────


def discover_versions(prompt_type: str) -> list[str]:
    """
    从 registry.json 中读取指定 prompt 类型的所有版本标签。
    返回如 ["v1", "v2", "v3", "v4"]。
    """
    if not REGISTRY_PATH.exists():
        raise FileNotFoundError(f"Registry not found: {REGISTRY_PATH}")

    with open(REGISTRY_PATH, encoding="utf-8") as f:
        registry = json.load(f)

    prompt_entry = registry.get("prompts", {}).get(prompt_type)
    if not prompt_entry:
        raise ValueError(f"Prompt type '{prompt_type}' not found in registry.")

    versions = []
    for item in prompt_entry.get("history", []):
        # version 格式为 "4.0.0"，我们需要 "v4"
        ver = item["version"]
        major = ver.split(".")[0]
        versions.append(f"v{major}")

    return versions


def get_supported_prompt_types() -> list[str]:
    """返回 registry.json 中注册的所有 prompt 类型。"""
    if not REGISTRY_PATH.exists():
        return []
    with open(REGISTRY_PATH, encoding="utf-8") as f:
        registry = json.load(f)
    return list(registry.get("prompts", {}).keys())


# ── 确保目录存在 ─────────────────────────────────────────────────────────────


def ensure_dirs() -> None:
    """创建评测所需的数据目录。"""
    for d in (DATA_DIR, TEST_CASES_DIR, RESULTS_DIR, REPORTS_DIR):
        d.mkdir(parents=True, exist_ok=True)
