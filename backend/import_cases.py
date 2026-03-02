import argparse
import logging
import os
import sys

# Add parent directory to path to import app correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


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


if __name__ == "__main__":
    parser = get_parser()
    args = parser.parse_args()
    logger.info(f"Arguments parsed. File: {args.file}, Skip Embeddings: {args.skip_embeddings}")
