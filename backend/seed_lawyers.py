import asyncio
import os
import random
import re
import sys

# Add parent directory to path to import app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select

from app.auth_utils import get_password_hash
from app.database import SessionLocal
from app.models import Lawyer, LawyerClassicCase

# Import CaseTagsService
from app.services.case_tags_service import CaseTagsService


async def parse_legal_cases(file_path):
    cases = []
    if not os.path.exists(file_path):
        print(f"Warning: Legal cases file not found at {file_path}")
        return cases

    with open(file_path, encoding="utf-8") as f:
        content = f.read()

    # Split by separator
    raw_cases = content.split("----")

    for raw_case in raw_cases:
        lines = [line.strip() for line in raw_case.strip().split("\n") if line.strip()]
        if not lines:
            continue

        title = lines[0]
        full_text = "\n".join(lines)

        # Simple extraction heuristics
        case_type = "民事纠纷"
        if "合同" in title or "借款" in title:
            case_type = "合同纠纷"
        elif "劳动" in title or "工资" in title:
            case_type = "劳动纠纷"
        elif "离婚" in title or "抚养" in title:
            case_type = "婚姻家庭"
        elif "侵权" in title or "赔偿" in title:
            case_type = "侵权责任"
        elif "知识产权" in title or "著作权" in title:
            case_type = "知识产权"

        # Summary: First 150 chars
        summary = full_text[:150] + "..."

        # Client Demand: Look for 请求 or 诉讼请求
        client_demand = "维护合法权益"
        match = re.search(r"(诉讼请求|请求)：(.*?)(事实与理由|本院|被告)", full_text, re.DOTALL)
        if match:
            client_demand = match.group(2).strip()[:200]

        # Final Result: Look for 判决如下 or 裁定如下
        final_result = "详见判决书"
        match = re.search(r"(判决如下|裁定如下)：(.*?)(审\s*判|二〇)", full_text, re.DOTALL)
        if match:
            final_result = match.group(2).strip()[:200]

        cases.append(
            {
                "title": title,
                "summary": summary,
                "case_type": case_type,
                "client_demand": client_demand,
                "final_result": final_result,
            }
        )
    return cases


def flatten_tags(nodes):
    """Recursively extract all leaf node names."""
    leaves = []
    for node in nodes:
        if not node.get("children"):
            leaves.append(node["name"])
        else:
            leaves.extend(flatten_tags(node["children"]))
    return leaves


async def seed_lawyers():
    async with SessionLocal() as db:
        # Load cases
        cases_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "legal_cases_cleaned.txt"
        )
        parsed_cases = await parse_legal_cases(cases_file)
        print(f"Parsed {len(parsed_cases)} cases.")

        # Lawyer Data Generation
        first_names = [
            "张",
            "李",
            "王",
            "赵",
            "刘",
            "陈",
            "杨",
            "黄",
            "吴",
            "周",
            "徐",
            "孙",
            "马",
            "朱",
            "胡",
            "林",
            "郭",
            "何",
            "高",
            "罗",
        ]
        last_names = [
            "伟",
            "芳",
            "娜",
            "敏",
            "静",
            "强",
            "磊",
            "洋",
            "艳",
            "勇",
            "军",
            "杰",
            "涛",
            "超",
            "明",
            "刚",
            "平",
            "辉",
            "鹏",
            "华",
        ]
        firms = [
            "北京德恒律师事务所",
            "盈科律师事务所",
            "中伦律师事务所",
            "金杜律师事务所",
            "君合律师事务所",
            "大成律师事务所",
            "锦天城律师事务所",
            "国浩律师事务所",
        ]

        # Get dynamic specialties from cases_tags.md
        print("Loading specialties from cases_tags.md...")
        tag_service = CaseTagsService()
        # Ensure we are pointing to the correct file path relative to the script
        # The service determines path based on its own location, which is fine as long as we run from correct context
        # But we need to make sure the service can find the file. Service logic uses __file__ relative path.
        # Since we run this script as __main__, app modules are imported.
        # CaseTagsService._get_file_path() uses __file__ of the service module, which should work.

        all_tags = tag_service.get_tags(max_depth=3)
        specialties_pool = flatten_tags(all_tags)

        if not specialties_pool:
            print("Warning: No specialties found from cases_tags.md. Using fallback.")
            specialties_pool = [
                "合同纠纷",
                "劳动纠纷",
                "婚姻家庭",
                "侵权责任",
                "知识产权",
                "刑事辩护",
                "行政诉讼",
                "房产纠纷",
                "交通事故",
                "医疗纠纷",
            ]
        else:
            print(f"Loaded {len(specialties_pool)} specialties.")

        locations = [
            "北京市朝阳区",
            "北京市海淀区",
            "北京市东城区",
            "北京市西城区",
            "上海市浦东新区",
            "上海市黄浦区",
            "广州市天河区",
            "深圳市南山区",
        ]

        created_lawyers = []

        # We start from 1 to 200
        for i in range(1, 200):
            name = f"{random.choice(first_names)}{random.choice(last_names)}律师"
            email = f"lawyer{i}@example.com"

            # Select 3 random specialties
            # Ensure we have enough specialties
            num_to_select = min(20, len(specialties_pool))
            specialty_sample = random.sample(specialties_pool, num_to_select)

            # Deterministic pseudo-random for consistency if re-run with same seed, but here using random is fine

            data = {
                "email": email,
                "name": name,
                "law_firm": random.choice(firms),
                "license_number": f"{100000000000000 + i}",
                "specialties": specialty_sample,
                "phone": f"13{random.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, 9])}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}",
                "password": "password123",
                "experience": random.randint(3, 25),
                "rating": round(random.uniform(4.0, 5.0), 1),
                "case_count": random.randint(50, 500),
                "win_rate": round(random.uniform(70.0, 98.0), 1),
                "location": random.choice(locations),
                "introduction": f"专业负责的{specialty_sample[0]}领域律师，拥有丰富的实战经验。秉承客户至上的原则，致力于为客户提供优质、高效的法律服务。",
                "tags": ["专业", "负责", "高效", "经验丰富"],
                "is_email_verified": True,
            }

            stmt = select(Lawyer).where(Lawyer.email == email)
            result = await db.execute(stmt)
            existing = result.scalars().first()

            if not existing:
                print(f"Creating lawyer: {name}")
                hashed_pw = get_password_hash(data.pop("password"))
                lawyer = Lawyer(**data, hashed_password=hashed_pw)
                db.add(lawyer)
                await db.flush()
                created_lawyers.append(lawyer)
            else:
                print(f"Updating lawyer: {name}")
                # Update existing lawyer fields if necessary
                for k, v in data.items():
                    if k != "password":
                        setattr(existing, k, v)

                # Explicitly add to session to ensure changes are tracked
                db.add(existing)
                created_lawyers.append(existing)

        # Distribute classic cases
        print("Seeding classic cases...")
        for lawyer in created_lawyers:
            # Assign 3-6 random cases to each lawyer
            if parsed_cases:
                lawyer_cases = random.sample(parsed_cases, min(len(parsed_cases), random.randint(3, 6)))

                for case_data in lawyer_cases:
                    # Check if already exists for this lawyer
                    stmt = select(LawyerClassicCase).where(
                        LawyerClassicCase.lawyer_id == lawyer.id, LawyerClassicCase.title == case_data["title"]
                    )
                    result = await db.execute(stmt)
                    if not result.scalars().first():
                        # Randomize case type slightly to match lawyer specialty if possible, else keep parsed
                        ctype = case_data["case_type"]
                        if random.random() > 0.5 and lawyer.specialties:
                            ctype = random.choice(lawyer.specialties)

                        classic_case = LawyerClassicCase(
                            lawyer_id=lawyer.id,
                            title=case_data["title"],
                            summary=case_data["summary"],
                            case_type=ctype,
                            client_demand=case_data["client_demand"],
                            final_result=case_data["final_result"],
                        )
                        db.add(classic_case)

        await db.commit()
        print("Done seeding lawyers and cases.")


if __name__ == "__main__":
    asyncio.run(seed_lawyers())
