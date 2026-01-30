
import asyncio
import sys
import os

# Add the current directory to sys.path to make imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models import User, Lawyer
from sqlalchemy import update

async def fix_null_verification():
    async with SessionLocal() as db:
        # Update Users
        print("Updating Users...")
        # SQLAlchemy's .is_(None) is the standard way to check for NULL
        await db.execute(
            update(User)
            .where(User.is_email_verified.is_(None))
            .values(is_email_verified=False)
        )
        
        # Update Lawyers
        print("Updating Lawyers...")
        await db.execute(
            update(Lawyer)
            .where(Lawyer.is_email_verified.is_(None))
            .values(is_email_verified=False)
        )
        
        await db.commit()
        print("Done. All null is_email_verified fields set to False.")

if __name__ == "__main__":
    asyncio.run(fix_null_verification())
