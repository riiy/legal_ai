# 提示词变更日志 (Prompt Engineering Changelog)
*最后更新时间: 2026-02-16 19:54:42*

本文档由 `scripts/sync_prompts.py` 自动从 `registry.json` 生成。请勿手动编辑。

## Case Analysis
**当前版本:** `3.0.0`

| 版本 | 日期 | 作者 | 变更说明 | Git Commit | 指标 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 3.0.0 | 2026-02-12 | AI Agent | Unified logic with legacy case_report from prompts.yaml, enhanced judge persona | `569c0a8` | json_parsing_success: 1.0, legal_depth: high |
| 2.0.0 | 2026-02-12 | AI Agent | Merged IRAC logic and court verdict format | `df8efb3` | json_parsing_success: 1.0, legal_accuracy: 0.95 |
| 1.0.0 | 2026-02-12 | AI Agent | Initial structured frame | initial | json_parsing_success: 1.0 |


## Evidence Analysis
**当前版本:** `2.0.0`

| 版本 | 日期 | 作者 | 变更说明 | Git Commit | 指标 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2.0.0 | 2026-02-12 | AI Agent | Enhanced with legacy details from prompts.yaml, refined proof objectives | `569c0a8` | json_parsing_success: 1.0 |
| 1.0.0 | 2026-02-12 | AI Agent | Initial structured frame | `N/A` | - |


## Verdict Generation
**当前版本:** `2.0.0`

| 版本 | 日期 | 作者 | 变更说明 | Git Commit | 指标 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2.0.0 | 2026-02-12 | AI Agent | Unified with legacy verdict_generation from prompts.yaml, improved legal structure | `569c0a8` | format_compliance: 1.0 |
| 1.0.0 | 2026-02-12 | AI Agent | Initial structured frame | `N/A` | - |


## Chat System
**当前版本:** `4.0.0`

| 版本 | 日期 | 作者 | 变更说明 | Git Commit | 指标 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 4.0.0 | 2026-02-16 | AI Agent | Add reply_type field to support single or multiple selection for quick replies | `377ffde` | json_parsing_success: 1.0 |
| 3.0.0 | 2026-02-13 | AI Agent | Support JSON output and suggested replies for quick reply feature | `61cc79c` | json_parsing_success: 1.0 |
| 2.0.0 | 2026-02-12 | AI Agent | Migration of rich legal logic and examples from legacy prompts.yaml | `569c0a8` | legal_depth: enhanced |
| 1.0.0 | 2026-02-12 | AI Agent | Initial structured frame | `N/A` | - |

