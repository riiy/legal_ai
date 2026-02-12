# 提示词工程（Prompt Engineering）维护指南

本项目采用 **资产化 YAML + Jinja2 模板 + 结构化注册表** 的工业级提示词管理方案。

## 1. 核心架构与资产分布

### 目录结构
*   **资产中心**: `backend/app/core/prompts/`
    *   `*.yaml`: 提示词模板（如 `chat_system_v2.yaml`）。
    *   `registry.json`: **唯一事实来源**，记录版本历史、指标与关联文件。
    *   `PROMPTS_CHANGELOG.md`: 自动生成的版本日志（严禁手动修改）。
*   **引擎逻辑**: `backend/app/services/ai_service.py`
    *   负责加载版本、注入数据、调用 AI 模型并解析返回结果。

### YAML 资产标准结构
每个 `.yaml` 文件必须包含以下四个部分：
1.  **meta**: 定义 AI 的身份（persona）和核心目标（goal）。
2.  **structure**: 
    *   `input`: 声明预期的输入变量。
    *   `constraints`: 业务约束逻辑。
    *   `output_format`: 定义返回格式（Text 或 JSON Schema）。
3.  **prompt_template**: 使用 Jinja2 语法的指令正文。

---

## 2. 标准迭代工作流 (强制执行)

### 第一步：版本衍生 (Versioning)
**原则：只新增，不原地修改。**
*   复制当前最高版本文件，例如：`cp case_analysis_v2.yaml case_analysis_v3.yaml`。
*   版本号遵循 `v{N}` 命名规范，文件名必须与 `registry.json` 对应。

### 第二步：逻辑优化 (Engineering)
*   在 `constraints` 中增加防御性指令（如“严禁泄露商业机密”）。
*   在 `prompt_template` 中使用 `{% for %}` 等语法处理列表数据。
*   确保 `input` 变量在 `ai_service.py` 的调用参数中已定义。

### 第三步：代码路由切换 (Routing)
*   在 `backend/app/services/ai_service.py` 中更新函数默认参数。
*   **示例**: `async def analyze_case(..., version: str = "v3")`。
*   此步骤确保新流量立即切换到新提示词。

### 第四步：注册与同步 (Registration)
*   更新 `registry.json`：
    1. 修改 `latest_version`。
    2. 在 `history` 数组末尾新增记录，`commit_sha` 暂时填为 `"HEAD"`。
*   **执行同步**: 运行 `python3 scripts/sync_prompts.py`。
    *   该脚本会自动抓取最新的 Git Commit SHA 替换 `"HEAD"`，并更新 `PROMPTS_CHANGELOG.md`。

### 第五步：自动化回归测试 (Verification)
*   运行测试集，重点验证 JSON 解析是否失效：
    ```bash
    cd backend
    uv run pytest tests/test_ai_service.py tests/test_ai_service_structured.py
    ```

---

## 3. 最佳实践与禁令

*   **🚫 严禁硬编码**: 严禁在 Python 代码中通过字符串拼接 Prompt，所有逻辑必须在 YAML 资产中沉淀。
*   **🚫 废弃 Legacy**: `app/prompts.yaml` 已被彻底删除，禁止再次引入单体 Prompt 配置文件。
*   **✅ 显式证明目的**: 针对 `evidence_analysis` 提示词，必须要求 AI 为每项证据明确“证明目的”。
*   **✅ 三段论原则**: 法律分析类提示词必须强制 AI 使用“大前提-小前提-结论”逻辑。
*   **✅ 错误容灾**: 在 `ai_service.py` 中对 AI 的 JSON 输出进行 `_parse_json` 鲁棒处理，并提供默认 fallback（如 `next_steps`）。

## 4. 常见问题排查 (Troubleshooting)

| 现象 | 可能原因 | 修复建议 |
| :--- | :--- | :--- |
| `FileNotFoundError` | `registry.json` 中的文件名与磁盘不符 | 核对文件版本后缀（v1 vs v2） |
| `Jinja2 Rendering Error` | 模板中引用了 `ai_service.py` 未传递的变量 | 在 `template_data` 字典中补齐变量 |
| `JSON Parsing Error` | AI 返回了非 JSON 字符或 Markdown 格式错误 | 优化 `output_format` 中的约束指令 |
