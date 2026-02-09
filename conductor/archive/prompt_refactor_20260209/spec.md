# Track Specification: AI Service Prompt Refactoring

## 1. Overview
Refactor `backend/app/services/ai_service.py` to externalize LLM prompts into a configuration file (`prompts.yaml`). This change aims to decouple prompt engineering from code logic, allow for hot-reloading of prompts during development, and upgrade the prompt quality by incorporating the sophisticated instructions from `prompts_sample.txt` while strictly maintaining the existing API JSON output formats.

## 2. Functional Requirements

### 2.1 External Prompt Management
-   **File Format:** Store all prompts in `backend/app/prompts.yaml`.
-   **Loading Mechanism:** Implement a mechanism to load prompts from the YAML file.
-   **Hot Reloading:** The system must reload the prompts from the file on each request (or check for modification) to allow for immediate iteration without server restarts.

### 2.2 Prompt Updates & Mapping
Update the system prompts in `ai_service.py` to use the content from `prompts_sample.txt`, mapped as follows:

1.  **Chat (`chat`)**
    -   **Source:** `prompts_sample.txt` -> `## 生成法律问题` (Generate Legal Questions).
    -   **Goal:** Replace the existing "You are a lawyer..." system prompt with the detailed "Generate Legal Questions" system prompt.
    -   **Constraint:** Maintain the existing input/output signature of the `chat` method.

2.  **Evidence Analysis (`analyze_evidence_needs`)**
    -   **Source:** `prompts_sample.txt` -> `## 生成证据列表` (Generate Evidence List).
    -   **Goal:** Replace the existing evidence prompt.
    -   **Constraint:** The output MUST remain a JSON list of objects with `item` and `status` keys. The prompt must strictly enforce this JSON structure.

3.  **Case Report (`generate_report`)**
    -   **Source:** `prompts_sample.txt` -> Consolidated instructions from `## 生成裁决预判` (Judgment Prejudgment) and `## 生成案件描述` (Case Description).
    -   **Goal:** Improve the quality of the report analysis, win rate extraction, and verdict prediction using the improved instructions.
    -   **Constraint:** The output **MUST strictly** adhere to the existing JSON schema:
        ```json
        {
            "title": "...",
            "summary": "...",
            "analysis": "...",
            "win_rate": "...",
            "verdict_prediction": "...",
            "next_steps": ["..."],
            "legal_field": "...",
            "success_justification": ["..."],
            "disclaimer": "..."
        }
        ```
    -   *Note:* The "Integrate Information" section from the sample may be used to improve the `summary` generation if applicable, but the primary focus is the Report generation.

## 3. Technical Implementation
-   **Dependency:** Add `PyYAML` to `pyproject.toml` (if not already present).
-   **Error Handling:** Fallback to default hardcoded prompts (or raise a clear error) if `prompts.yaml` is missing or malformed to prevent service crash.
-   **Location:** Place `prompts.yaml` in `backend/app/` (sibling to `main.py` or similar) or `backend/config/`.

## 4. Acceptance Criteria
-   [ ] `prompts.yaml` exists and contains the migrated prompt templates.
-   [ ] Changing a prompt in `prompts.yaml` immediately affects the next API call (hot reload).
-   [ ] `analyze_evidence_needs` returns valid JSON with `item` and `status`.
-   [ ] `generate_report` returns valid JSON with all required fields (`title`, `summary`, `win_rate`, etc.).
-   [ ] `chat` functionality works with the new "Generate Legal Questions" persona.
-   [ ] Existing unit tests for `ai_service.py` pass (or are updated if the *quality* change requires it, but structural tests should pass).
