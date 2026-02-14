import asyncio
import re
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.append(str(Path(__file__).parent))

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.models import CaseTag

# Import CaseComment to ensure it is registered with SQLAlchemy


async def seed_case_tags():
    """
    Parse cases_tags.md and populate the case_tags table in the database.
    """
    print("Starting case tags seeding...")

    # 1. Database Connection
    engine = create_async_engine(settings.DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    # 2. Parse Markdown File
    md_path = Path(__file__).parent / "seeds_data/cases_tags.md"
    if not md_path.exists():
        print(f"Error: Could not find {md_path}")
        return

    print(f"Reading tags from {md_path}")
    with open(md_path, encoding="utf-8") as f:
        lines = f.readlines()

    async with async_session() as session:
        async with session.begin():
            # Clear existing tags
            print("Clearing existing tags...")
            await session.execute(delete(CaseTag))

            # Tracking parents at each level
            # level_parents[0] = root node (CaseTag object)
            # level_parents[1] = level 1 node (CaseTag object)
            level_parents = {}

            count = 0

            for line in lines:
                stripped = line.strip()
                if not stripped:
                    continue

                # Level 0: Top-level headers (e.g., # 民商事案由)
                if stripped.startswith("# "):
                    name = stripped[2:].strip()
                    tag = CaseTag(name=name, origin_name=name, parent_id=None, level=0, is_active=True)
                    session.add(tag)
                    await session.flush()  # Flush to get ID

                    level_parents[0] = tag
                    count += 1
                    continue

                # Level 1+: List items (e.g., - [Code] Name)
                match = re.match(r"^(\s*)-\s+(.+)", line)
                if match:
                    indent_str = match.group(1)
                    content = match.group(2)

                    origin_name = content.strip()
                    # Remove [xxx] prefix for display name
                    name = re.sub(r"^\[.*?\]\s*", "", origin_name)

                    # Calculate level: 2 spaces = 1 level increment
                    # Top headers are level 0.
                    # "- [Part]" (0 indent) is level 1
                    # "  - [Chapter]" (2 indent) is level 2
                    indent_len = len(indent_str)
                    level = (indent_len // 2) + 1

                    # Find parent
                    parent = level_parents.get(level - 1)
                    if not parent:
                        print(f"Warning: Orphan tag found: {line.strip()} (Level {level})")
                        continue

                    tag = CaseTag(name=name, origin_name=origin_name, parent_id=parent.id, level=level, is_active=True)
                    session.add(tag)
                    await session.flush()

                    level_parents[level] = tag
                    count += 1

            print(f"Successfully inserted {count} tags.")

    await engine.dispose()
    print("Seeding completed.")


if __name__ == "__main__":
    asyncio.run(seed_case_tags())
