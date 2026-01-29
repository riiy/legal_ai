
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import IPRateLimit
from app.services.rate_limit_service import check_rate_limit
from datetime import datetime, timedelta

@pytest.mark.asyncio
async def test_rate_limit_creation(session: AsyncSession):
    ip = "127.0.0.1"
    allowed = await check_rate_limit(ip, session)
    assert allowed is True
    
    # Check if record is created
    result = await session.get(IPRateLimit, ip)
    assert result is not None
    assert result.request_count == 1

@pytest.mark.asyncio
async def test_rate_limit_enforcement(session: AsyncSession):
    ip = "192.168.1.1"
    
    # Consume all allowed requests
    for _ in range(10):
        allowed = await check_rate_limit(ip, session)
        assert allowed is True
        
    # Next one should fail
    allowed = await check_rate_limit(ip, session)
    assert allowed is False

@pytest.mark.asyncio
async def test_rate_limit_reset(session: AsyncSession):
    ip = "10.0.0.1"
    
    # Create a record from yesterday with max count
    yesterday = datetime.now() - timedelta(days=1)
    record = IPRateLimit(ip=ip, request_count=10, last_request_date=yesterday.date())
    session.add(record)
    await session.commit()
    
    # Should be allowed today and count reset to 1
    allowed = await check_rate_limit(ip, session)
    assert allowed is True
    
    await session.refresh(record)
    assert record.request_count == 1
    assert record.last_request_date == datetime.now().date()
