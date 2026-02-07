
import asyncio
import sys
import os
from sqlalchemy import select

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import Lawyer

async def check_lawyer_specialties():
    async with SessionLocal() as db:
        stmt = select(Lawyer).where(Lawyer.email == "lawyer1@example.com")
        result = await db.execute(stmt)
        lawyer = result.scalars().first()
        
        if lawyer:
            print(f"Lawyer: {lawyer.name}")
            print(f"Specialties: {lawyer.specialties}")
        else:
            print("Lawyer not found.")

if __name__ == "__main__":
    asyncio.run(check_lawyer_specialties())
