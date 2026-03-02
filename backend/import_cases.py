import argparse
import asyncio
import json
import logging
import os
import sys

# Add parent directory to path to import app correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.services.case_search_service import case_search_service

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def get_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Import legal cases from a JSON file into the database.")
    parser.add_argument(
        "--file", type=str, required=True, help="Path to the JSON file containing an array of case objects."
    )
    parser.add_argument(
        "--skip-embeddings",
        action="store_true",
        help="Skip generating pgvector embeddings via OpenAI/Gemini to avoid hitting rate limits or incurring costs.",
    )
    return parser


async def run_import(file_path: str, skip_embeddings: bool) -> None:
    if not os.path.exists(file_path):
        logger.error(f"File not found: {file_path}")
        sys.exit(1)

    logger.info(f"Loading cases from {file_path}...")
    try:
        with open(file_path, encoding="utf-8") as f:
            content = f.read().strip()
            # Handle standard JSON Array
            if content.startswith("["):
                cases = json.loads(content)
            else:
                # Handle JSONL format where each line is a JSON object
                cases = [json.loads(line) for line in content.split("\n") if line.strip()]
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON file: {e}")
        sys.exit(1)

    if not isinstance(cases, list):
        logger.error("JSON file must contain an array of case objects.")
        sys.exit(1)

    logger.info(f"Found {len(cases)} cases to import.")
    generate_embeddings = not skip_embeddings

    if not generate_embeddings:
        logger.info("Skipping embedding generation (--skip-embeddings is active).")

    success_count = 0
    # Use standard SessionLocal context manager
    async with SessionLocal() as session:
        for idx, case_data in enumerate(cases, 1):
            title = case_data.get("title", f"Unknown Case #{idx}")
            logger.info(f"Importing case {idx}/{len(cases)}: {title}")

            try:
                # We do NOT catch exceptions here because we want to FAIL FAST.
                # If an error occurs (e.g., API limit, DB constraint), it bubbles up and crashes the script.
                await case_search_service.import_case(
                    db=session, case_data=case_data, generate_embedding=generate_embeddings
                )

                # Commit after each inserted case to ensure we don't hold a massive transaction
                # (and if it crashes later, previous cases are preserved).
                await session.commit()
                success_count += 1

            except Exception as e:
                logger.error(f"Failed at case {idx} ('{title}'): {e}")
                await session.rollback()
                raise e  # Failing fast

    logger.info(f"Import complete! Successfully imported {success_count} cases.")


def main():
    parser = get_parser()
    args = parser.parse_args()

    # Run the async loop
    try:
        asyncio.run(run_import(args.file, args.skip_embeddings))
    except KeyboardInterrupt:
        logger.info("Import aborted by user.")
        sys.exit(1)
    except Exception as e:
        logger.critical(f"Import failed due to a critical error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
