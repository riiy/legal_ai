
import asyncio
import sys
import os

# Add parent directory to path to import app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import Lawyer
from app.auth_utils import get_password_hash
from sqlalchemy import select

async def seed_lawyers():
    async with SessionLocal() as db:
        # Check if lawyers exist
        result = await db.execute(select(Lawyer))
        if result.scalars().first():
            print("Lawyers already exist in DB.")
            # We might want to update them or add new ones?
            # For now, let's just add new ones if email doesn't exist.
            pass

        lawyers_data = [
            {
                "email": "zhangming@example.com",
                "name": "张明律师",
                "law_firm": "北京德恒律师事务所",
                "license_number": "111111111111111",
                "specialties": ["人身损害赔偿", "合同纠纷", "民事诉讼"],
                "phone": "138-0000-1234",
                "password": "password123",
                "experience": 12,
                "rating": 4.9,
                "case_count": 230,
                "win_rate": 88.0,
                "location": "北京市朝阳区",
                "introduction": "擅长处理各类民事纠纷案件，特别是人身损害赔偿领域有丰富经验。曾成功代理多起标的额较大的案件，为当事人争取到最大利益。执业理念：专业、高效、负责。",
                "tags": ["响应快", "经验丰富", "胜率高"]
            },
            {
                "email": "lihui@example.com",
                "name": "李慧律师",
                "law_firm": "盈科律师事务所",
                "license_number": "222222222222222",
                "specialties": ["房屋租赁纠纷", "侵权责任", "消费者权益"],
                "phone": "139-0000-5678",
                "password": "password123",
                "experience": 8,
                "rating": 4.8,
                "case_count": 156,
                "win_rate": 85.0,
                "location": "北京市海淀区",
                "introduction": "专注于房屋租赁纠纷及相关领域，善于通过调解和诉讼相结合的方式为当事人解决问题。注重与客户的沟通，会根据案件情况制定最优策略。",
                "tags": ["善于沟通", "收费合理", "专业细致"]
            },
            {
                "email": "wangqiang@example.com",
                "name": "王强律师",
                "law_firm": "中伦律师事务所",
                "license_number": "333333333333333",
                "specialties": ["劳动工伤", "民商事诉讼", "法律顾问"],
                "phone": "136-0000-9012",
                "password": "password123",
                "experience": 15,
                "rating": 4.9,
                "case_count": 310,
                "win_rate": 90.0,
                "location": "北京市东城区",
                "introduction": "资深律师，在劳动工伤领域深耕多年。曾在多家知名律所执业，积累了丰富的诉讼经验和人脉资源。注重案件质量，追求最佳效果。",
                "tags": ["资深专业", "人脉广", "办案严谨"]
            }
        ]

        for data in lawyers_data:
            stmt = select(Lawyer).where(Lawyer.email == data["email"])
            result = await db.execute(stmt)
            existing = result.scalars().first()
            
            if not existing:
                print(f"Creating lawyer: {data['name']}")
                hashed_pw = get_password_hash(data.pop("password"))
                lawyer = Lawyer(**data, hashed_password=hashed_pw)
                db.add(lawyer)
            else:
                print(f"Updating lawyer: {data['name']}")
                # Update fields if needed, e.g. new columns
                for k, v in data.items():
                    if k != "password":
                        setattr(existing, k, v)
                db.add(existing)
        
        await db.commit()
        print("Done seeding lawyers.")

if __name__ == "__main__":
    asyncio.run(seed_lawyers())
