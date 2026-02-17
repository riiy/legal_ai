from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User


async def register_and_login(client: AsyncClient, session: AsyncSession, email: str, password: str, name: str):
    # Register
    await client.post(
        "/api/auth/register",
        json={"email": email, "password": password, "name": name},
    )

    # Manually verify email in DB
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalars().first()
    if user:
        user.is_email_verified = True
        await session.commit()

    # Login
    login_res = await client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )
    if login_res.status_code != 200:
        raise Exception(f"Login failed: {login_res.text}")

    return login_res.json()["session"]["access_token"]
