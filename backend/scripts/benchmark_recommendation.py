import asyncio
import random
import time
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.models import Base, Lawyer
from app.schemas import RecommendRequest
from app.services.recommendation_service import RecommendationService

# Setup in-memory SQLite
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
engine = create_async_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = async_sessionmaker(autocommit=False, autoflush=False, bind=engine, class_=AsyncSession)


async def seed_lawyers(session: AsyncSession, count: int):
    specialties_pool = [
        "Criminal Defense",
        "Family Law",
        "Civil Law",
        "Corporate Law",
        "Intellectual Property",
        "Labor Law",
    ]
    locations_pool = ["Beijing", "Shanghai", "Guangzhou", "Shenzhen", "Hangzhou", "Chengdu"]

    lawyers = []
    for i in range(count):
        lawyers.append(
            Lawyer(
                email=f"lawyer{i}@example.com",
                name=f"Lawyer {i}",
                hashed_password="...",
                law_firm=f"Firm {i}",
                license_number=f"L{i}",
                phone=f"P{i}",
                specialties=[random.choice(specialties_pool)],
                verified=random.choice([True, False]),
                is_email_verified=True,
                rating=random.uniform(3.0, 5.0),
                location=random.choice(locations_pool),
                updated_at=datetime.now(),
            )
        )

    session.add_all(lawyers)
    await session.commit()


async def run_benchmark():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestingSessionLocal() as session:
        print("Seeding 1000 lawyers...")
        await seed_lawyers(session, 1000)

        request = RecommendRequest(
            legal_field="Criminal Defense",
            location="Beijing",
            user_location=None,
            case_id=None,
            case_description=None,
            limit=10,
        )

        print("Running 100 recommendation queries...")
        start_time = time.time()
        for _ in range(100):
            await RecommendationService.get_recommendations(session, request)
        end_time = time.time()

        avg_time = (end_time - start_time) / 100 * 1000
        print(f"Average query time: {avg_time:.2f}ms")

        if avg_time < 200:
            print("Performance target met (< 200ms)")
        else:
            print("Performance target NOT met (> 200ms)")


if __name__ == "__main__":
    asyncio.run(run_benchmark())
