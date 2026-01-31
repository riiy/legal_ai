
import asyncio
from sqlalchemy import select, update
from app.database import engine, Base, SessionLocal
from app.models import Case

async def fix_null_evidence_checklist():
    async with SessionLocal() as session:
        # Find all cases where evidence_checklist is NULL
        query = select(Case).where(Case.evidence_checklist == None)
        result = await session.execute(query)
        cases_to_fix = result.scalars().all()
        
        if not cases_to_fix:
            print("No cases found with NULL evidence_checklist.")
            return

        print(f"Found {len(cases_to_fix)} cases with NULL evidence_checklist. Fixing...")
        
        # Update them all to []
        stmt = update(Case).where(Case.evidence_checklist == None).values(evidence_checklist=[])
        await session.execute(stmt)
        await session.commit()
        print("Successfully updated all cases.")

if __name__ == "__main__":
    asyncio.run(fix_null_evidence_checklist())
