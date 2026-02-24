"""
Conftest for pure unit tests that don't need a database.
Overrides the session-scoped setup_database fixture from the parent conftest.
"""

import pytest_asyncio


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_database():
    """No-op override: unit tests don't need a database."""
    yield
