# Implementation Plan - Track: AI Service Prompt Refactoring

## Phase 1: Infrastructure & Configuration
- [x] **Task: Add Dependency**
    - [ ] Add `PyYAML` to `backend/pyproject.toml`.
    - [ ] Run `uv sync` to update the lock file and environment.
- [x] **Task: Create Prompts Configuration**
    - [ ] Extract content from `prompts_sample.txt`.
    - [ ] Create `backend/app/prompts.yaml`.
    - [ ] Structure the YAML with keys: `chat_system`, `evidence_analysis`, `case_report`.
    - [ ] **Critical:** Adapt the raw prompts from the text file to include the *specific JSON output instructions* required by the existing `ai_service.py` (especially for evidence and report), ensuring the "System" persona from the text file is preserved while the "Format" constraints are enforced.
- [x] **Task: Implement Prompt Loader (TDD)**
    - [ ] Create test `backend/tests/test_prompt_loader.py`.
    - [ ] Define requirements: Load YAML, handle missing file (default/error), support hot-reload (check file mtime or load on call).
    - [ ] Implement `PromptService` or helper in `backend/app/services/prompt_service.py`.
- [x] **Task: Conductor - User Manual Verification 'Infrastructure & Configuration' (Protocol in workflow.md)**

## Phase 2: Refactor AI Service
- [x] **Task: Refactor Chat Prompt**
    - [ ] Update `backend/tests/test_ai_service.py` to verify the new system prompt is being used (mocking the OpenAI call or checking the constructed messages).
    - [ ] Modify `backend/app/services/ai_service.py` to use `PromptService` for the `chat` method.
    - [ ] Map `## 生成法律问题` from YAML to the chat context.
- [x] **Task: Refactor Evidence Analysis Prompt**
    - [ ] Update `backend/tests/test_ai_service.py` to ensure JSON structure resilience.
    - [ ] Modify `backend/app/services/ai_service.py` to use `PromptService` for `analyze_evidence_needs`.
    - [ ] Ensure the prompt template in YAML includes the `[{"item": "...", "status": "..."}]` JSON instruction.
- [ ] **Task: Refactor Case Report Prompt**
    - [ ] Update `backend/tests/test_ai_service.py`.
    - [ ] Modify `backend/app/services/ai_service.py` to use `PromptService` for `generate_report`.
    - [ ] Construct the final prompt by combining the "Judgment" and "Description" sections from YAML, but **strictly** appending the existing JSON schema requirement (`title`, `summary`, `win_rate`, `verdict_prediction`, etc.) to ensure the frontend doesn't break.
- [ ] **Task: Conductor - User Manual Verification 'Refactor AI Service' (Protocol in workflow.md)**

## Phase 3: Final Verification
- [ ] **Task: Full Suite Regression**
    - [ ] Run `uv run pytest` to ensure no regressions in other services.
- [ ] **Task: Manual Hot-Reload Check**
    - [ ] Manually modify `prompts.yaml` while the server is running and verify the next request picks up the change.
- [ ] **Task: Conductor - User Manual Verification 'Final Verification' (Protocol in workflow.md)**
