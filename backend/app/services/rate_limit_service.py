
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import IPRateLimit
from datetime import datetime

async def check_rate_limit(ip: str, db: AsyncSession, limit: int = 10) -> bool:
    today = datetime.now().date()
    
    result = await db.execute(select(IPRateLimit).where(IPRateLimit.ip == ip))
    record = result.scalars().first()
    
    if not record:
        new_record = IPRateLimit(ip=ip, request_count=1, last_request_date=today)
        db.add(new_record)
        await db.commit()
        return True
    
    if record.last_request_date < today:
        record.request_count = 1
        record.last_request_date = today
        await db.commit()
        return True
    
    if record.request_count < limit:
        record.request_count += 1
        await db.commit()
        return True
        
    return False
