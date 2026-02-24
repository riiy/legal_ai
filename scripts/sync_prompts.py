import json
import os
import subprocess
from datetime import datetime

# Configuration
REGISTRY_PATH = "backend/app/core/prompts/registry.json"
CHANGELOG_PATH = "backend/app/core/prompts/PROMPTS_CHANGELOG.md"


def get_git_sha():
    """Returns the current git commit SHA."""
    try:
        return (
            subprocess.check_output(["git", "rev-parse", "HEAD"])
            .decode("ascii")
            .strip()
        )
    except Exception:
        return "unknown"


def load_registry():
    if not os.path.exists(REGISTRY_PATH):
        print(f"Error: Registry file not found at {REGISTRY_PATH}")
        return None
    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_registry(data):
    with open(REGISTRY_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def generate_markdown(data):
    """Generates a clean Markdown changelog from the registry data."""
    md = [
        "# 提示词变更日志 (Prompt Engineering Changelog)",
        f"*最后更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
        "\n本文档由 `scripts/sync_prompts.py` 自动从 `registry.json` 生成。请勿手动编辑。\n",
    ]

    for prompt_id, info in data.get("prompts", {}).items():
        md.append(f"## {prompt_id.replace('_', ' ').title()}")
        md.append(f"**当前版本:** `{info.get('latest_version')}`\n")

        md.append("| 版本 | 日期 | 作者 | 变更说明 | Git Commit | 指标 |")
        md.append("| :--- | :--- | :--- | :--- | :--- | :--- |")

        # History is usually sorted oldest to newest, we show newest first
        for entry in reversed(info.get("history", [])):
            version = entry.get("version", "N/A")
            date = entry.get("timestamp", "N/A").split("T")[0]
            author = entry.get("author", "N/A")
            log = entry.get("change_log", "N/A")
            sha = entry.get("commit_sha", "N/A")
            if sha != "initial" and sha != "unknown":
                sha_display = f"`{sha[:7]}`"
            else:
                sha_display = sha

            metrics = entry.get("metrics", {})
            metrics_str = (
                ", ".join([f"{k}: {v}" for k, v in metrics.items() if v is not None])
                if metrics
                else "-"
            )

            md.append(
                f"| {version} | {date} | {author} | {log} | {sha_display} | {metrics_str} |"
            )
        md.append("\n")

    return "\n".join(md)


def sync():
    print("🚀 Starting Prompt Registry Sync...")

    data = load_registry()
    if not data:
        return

    current_sha = get_git_sha()
    updated = False

    # Update any 'HEAD' placeholders with actual current SHA
    for prompt_id, info in data.get("prompts", {}).items():
        for entry in info.get("history", []):
            if entry.get("commit_sha") == "HEAD":
                entry["commit_sha"] = current_sha
                updated = True
                print(
                    f"✅ Updated version {entry.get('version')} of {prompt_id} with SHA {current_sha[:7]}"
                )

    if updated:
        from datetime import UTC

        data["last_updated"] = datetime.now(UTC).isoformat().replace("+00:00", "Z")
        save_registry(data)
        print(f"💾 Registry updated at {REGISTRY_PATH}")

    # Generate Markdown
    markdown_content = generate_markdown(data)
    with open(CHANGELOG_PATH, "w", encoding="utf-8") as f:
        f.write(markdown_content)

    print(f"📝 Changelog generated at {CHANGELOG_PATH}")
    print("✨ Sync complete.")


if __name__ == "__main__":
    sync()
