import asyncio
import sys
import os
import json
import argparse
import logging
from tqdm.asyncio import tqdm

# Add parent directory to path to import app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.services.case_search_service import case_search_service
from app.legal_case_models import LegalCase
from app import models, point_models, case_comment_models  # Import all models to resolve relationships

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def import_cases(file_path: str, limit: int = 0, batch_size: int = 10):
    """Import cases from a JSONL file."""
    if not os.path.exists(file_path):
        logger.error(f"File not found: {file_path}")
        return

    logger.info(f"Importing cases from {file_path}...")
    
    count = 0
    success_count = 0
    skip_count = 0
    error_count = 0
    
    async with SessionLocal() as db:
        # Check pgvector availability
        has_pgvector = await case_search_service.check_pgvector_available(db)
        if not has_pgvector:
            logger.warning("pgvector extension not found. Embeddings will not be stored as vectors.")

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
            if limit > 0:
                lines = lines[:limit]
            
            total = len(lines)
            logger.info(f"Found {total} cases to process")
            
            # Process in batches to manage memory and commits
            for i in range(0, total, batch_size):
                batch_lines = lines[i:i+batch_size]
                
                for line in batch_lines:
                    if not line.strip():
                        continue
                        
                    try:
                        case_data = json.loads(line)
                        
                        # Check if case exists
                        case_number = case_data.get("s7", "")
                        if not case_number:
                            logger.warning(f"Skipping case without case number: {case_data.get('s1')}")
                            skip_count += 1
                            continue
                            
                        # Simple check if exists (should implement in service ideally)
                        # For now rely on unique constraint exception or service check
                        # case_search_service.import_case handles creation
                        
                        await case_search_service.import_case(db, case_data, generate_embedding=True)
                        success_count += 1
                        
                    except json.JSONDecodeError:
                        logger.error(f"Failed to parse JSON line: {line[:50]}...")
                        error_count += 1
                    except Exception as e:
                        if "unique constraint" in str(e).lower() or "already exists" in str(e).lower():
                             logger.info(f"Case already exists: {case_number}")
                             skip_count += 1
                             await db.rollback()
                        else:
                            logger.error(f"Error importing case: {e}")
                            error_count += 1
                            await db.rollback()
                
                # Commit batch
                try:
                    await db.commit()
                except Exception as e:
                    logger.error(f"Error committing batch: {e}")
                    await db.rollback()
                
                print(f"Processed {min(i+batch_size, total)}/{total} cases. Success: {success_count}, Skipped: {skip_count}, Errors: {error_count}")
                
    logger.info("Import completed.")
    logger.info(f"Total: {total}")
    logger.info(f"Success: {success_count}")
    logger.info(f"Skipped: {skip_count}")
    logger.info(f"Errors: {error_count}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Import legal cases from JSONL file")
    parser.add_argument("file_path", help="Path to samples.json file")
    parser.add_argument("--limit", type=int, default=0, help="Limit number of cases to import (0 for all)")
    parser.add_argument("--batch-size", type=int, default=10, help="Transaction batch size")
    
    args = parser.parse_args()
    
    asyncio.run(import_cases(args.file_path, args.limit, args.batch_size))
