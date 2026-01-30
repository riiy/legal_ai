
import asyncio
import sys
import os

# Add the current directory to sys.path to make imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models import Admin
from app.auth_utils import get_password_hash
from sqlalchemy import select

async def create_admin():
    async with SessionLocal() as db:
        email = "admin@example.com"
        password = "admin123"
        
        # Check if admin already exists
        result = await db.execute(select(Admin).where(Admin.email == email))
        existing_admin = result.scalars().first()
        
        if existing_admin:
            print(f"Admin user {email} already exists.")
            return

        hashed_password = get_password_hash(password)
        
        new_admin = Admin(
            email=email,
            name="System Admin",
            hashed_password=hashed_password
        )
        
        db.add(new_admin)
        await db.commit()
        print(f"Admin user created successfully.\nEmail: {email}\nPassword: {password}")

if __name__ == "__main__":
    asyncio.run(create_admin())
