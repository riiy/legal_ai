# Design Document: Legal Case Import Script

**Date:** 2026-03-02
**Topic:** Case Import Script
**Author:** Claude (Anthropic)

## Overview
A new standalone script will be created to import legal case data from a source JSON file into the PostgreSQL database, utilizing the existing `CaseSearchService` to generate vector embeddings automatically during import.

## Goals
- Allow developers/admins to bulk-import initial legal case data from JSON.
- Ensure that the imported cases are fully searchable via the system's vector database functionality.
- Provide a simple, reliable CLI interface without requiring extra third-party dependencies.

## Architecture & Implementation

### Location and Interface
- **File**: `backend/import_cases.py` (parallel to `seed_lawyers.py`).
- **Standard Library**: Will use `argparse` to handle CLI arguments (no `typer` to keep dependencies clean).
- **Arguments**:
  - `--file` (required): The path to the source JSON file.
  - `--skip-embeddings` (optional flag): If passed, the script will skip generating AI embeddings for the imported cases, which is highly useful for local testing or CI pipelines where hitting the OpenAI/Gemini API is undesirable or too slow.

### Execution Flow
1. Parsing: The script parses the target JSON file and loads an array of case dictionaries.
2. Async Database Session: A single `SessionLocal` async context is created for the entire import proccess.
3. Sequential Processing: Iterates through the parsed list of cases sequentially. Sequential processing avoids rate limits from the AI providers.
4. Import Using Core Logic: Each dictionary is passed to `case_search_service.import_case()`, leveraging pre-existing core logic for data ingestion. The `generate_embedding` value passed down will depend on the presence of the `--skip-embeddings` flag.
5. Error Handling: The script is designed to **fail fast**. If `import_case()` throws an exception (e.g. OpenAI rate limit, database connection issue, unique constraint failure), the exception is not swallowed. The script crashes and logs the error immediately so the source issue can be investigated and rectified before continuing.

## Success Criteria
- Script can successfully load a standard `cases.json` file.
- `pgvector` embeddings are generated and stored correctly for each record (unless explicitly skipped via the flag).
- The script crashes loudly when a row fails, preventing partial or corrupt states.
