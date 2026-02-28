import os
import sys

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

# Add the project root to sys.path so we can import app
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import Base, get_db
from app.main import app

# Use PostgreSQL for test isolation
SQLALCHEMY_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "postgresql+asyncpg://ai:123456@localhost:5432/ai_test")

SYNC_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("postgresql+asyncpg", "postgresql+psycopg2")


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_database():
    """Create all tables before tests run and drop them after using sync engine."""
    # Use NullPool to avoid keeping connections open during teardown
    sync_engine = create_engine(SYNC_DATABASE_URL, poolclass=NullPool)
    Base.metadata.drop_all(bind=sync_engine)
    Base.metadata.create_all(bind=sync_engine)
    yield
    Base.metadata.drop_all(bind=sync_engine)
    sync_engine.dispose()


@pytest_asyncio.fixture(name="engine")
async def engine_fixture():
    # Use NullPool for tests to prevent connection leakage across async loops
    _engine = create_async_engine(
        SQLALCHEMY_DATABASE_URL,
        poolclass=NullPool,
    )
    yield _engine
    await _engine.dispose()


@pytest_asyncio.fixture(name="session")
async def session_fixture(engine):
    from app.services.points_metrics_collector import points_metrics_collector

    points_metrics_collector.reset()

    # Simple truncate per test
    async with engine.begin() as conn:
        # Tables to truncate
        tables = [table.name for table in Base.metadata.sorted_tables]
        if tables:
            truncate_stmt = f"TRUNCATE TABLE {', '.join([f'"{name}"' for name in tables])} RESTART IDENTITY CASCADE"
            await conn.execute(text(truncate_stmt))

    TestingSessionLocal = async_sessionmaker(
        autocommit=False, autoflush=False, bind=engine, class_=AsyncSession, expire_on_commit=False
    )

    async with TestingSessionLocal() as session:
        yield session


@pytest_asyncio.fixture(name="client")
async def client_fixture(session: AsyncSession):
    async def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()
