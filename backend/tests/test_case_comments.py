"""
案件评论 API 测试
Tests for the case comments API endpoints.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth_utils import get_password_hash
from app.models import Case, Lawyer, User
from app.services.point_service import point_service


async def create_verified_user(session: AsyncSession, email: str, name: str, password: str = "password123") -> str:
    """Helper to create a verified user directly in DB. Returns user ID."""
    user = User(email=email, name=name, hashed_password=get_password_hash(password), is_email_verified=True)
    session.add(user)
    await session.commit()
    await session.refresh(user)

    user_id = user.id  # Get ID before any additional operations that might detach the object

    # Create user points account
    await point_service.create_user_account(user_id, session, initial_points=0)
    await session.commit()

    return user_id


async def create_verified_lawyer(session: AsyncSession, email: str, name: str, password: str = "password123") -> str:
    """Helper to create a verified lawyer directly in DB. Returns lawyer ID."""
    lawyer = Lawyer(
        email=email,
        name=name,
        hashed_password=get_password_hash(password),
        law_firm="测试律所",
        license_number="12345" + email[:5],  # Unique license
        specialties=["民事诉讼"],
        phone="13800138000",
        is_email_verified=True,
    )
    session.add(lawyer)
    await session.commit()
    await session.refresh(lawyer)

    lawyer_id = lawyer.id  # Get ID before any additional operations that might detach the object

    # Create lawyer points account
    await point_service.create_lawyer_account(lawyer_id, session, initial_points=0)
    await session.commit()

    return lawyer_id


async def create_case(session: AsyncSession, user_id: str) -> str:
    """Helper to create a case directly in DB. Returns case ID."""
    case = Case(
        user_id=user_id,
        conversation=[{"role": "user", "content": "这是一个测试案件描述"}],
        status="analyzed",
        is_deleted=False,
    )
    session.add(case)
    await session.commit()
    await session.refresh(case)
    case_id = case.id  # Cache ID before it expires
    return case_id


async def get_user_token(client: AsyncClient, email: str, password: str = "password123"):
    """获取用户 token"""
    response = await client.post("/api/auth/login", json={"email": email, "password": password})
    return response.json()["session"]["access_token"]


async def get_lawyer_token(client: AsyncClient, email: str, password: str = "password123"):
    """获取律师 token"""
    response = await client.post("/api/lawyer/auth/login", json={"email": email, "password": password})
    return response.json()["session"]["access_token"]


@pytest.mark.asyncio
async def test_lawyer_create_first_comment_gets_points(client: AsyncClient, session: AsyncSession):
    """测试律师首次评论获得积分"""
    # Create test data
    user_id = await create_verified_user(session, "comments_user1@test.com", "测试用户1")
    await create_verified_lawyer(session, "comments_lawyer1@test.com", "测试律师1")
    case_id = await create_case(session, user_id)

    # Get auth token
    token = await get_lawyer_token(client, "comments_lawyer1@test.com")

    response = await client.post(
        f"/api/lawyer/cases/{case_id}/comments",
        json={"content": "这是律师的专业评价"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["isFirstComment"]
    assert data["pointsAwarded"] > 0
    assert "评论已发表" in data["message"]
    assert data["comment"]["content"] == "这是律师的专业评价"
    assert data["comment"]["isLawyerComment"]


@pytest.mark.asyncio
async def test_lawyer_second_comment_no_points(client: AsyncClient, session: AsyncSession):
    """测试律师第二次评论不获得积分"""
    # Create test data
    user_id = await create_verified_user(session, "comments_user2@test.com", "测试用户2")
    await create_verified_lawyer(session, "comments_lawyer2@test.com", "测试律师2")
    case_id = await create_case(session, user_id)

    token = await get_lawyer_token(client, "comments_lawyer2@test.com")
    headers = {"Authorization": f"Bearer {token}"}

    # 第一次评论
    await client.post(f"/api/lawyer/cases/{case_id}/comments", json={"content": "第一条评论"}, headers=headers)

    # 第二次评论
    response = await client.post(
        f"/api/lawyer/cases/{case_id}/comments", json={"content": "第二条评论"}, headers=headers
    )

    assert response.status_code == 200
    data = response.json()
    assert not data["isFirstComment"]
    assert data["pointsAwarded"] == 0


@pytest.mark.asyncio
async def test_user_reply_comment(client: AsyncClient, session: AsyncSession):
    """测试用户回复评论"""
    # Create test data
    user_id = await create_verified_user(session, "comments_user3@test.com", "测试用户3")
    case_id = await create_case(session, user_id)

    token = await get_user_token(client, "comments_user3@test.com")

    response = await client.post(
        f"/api/cases/{case_id}/comments",
        json={"content": "这是用户的回复"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "这是用户的回复"
    assert not data["isLawyerComment"]
    assert data["userId"] == user_id


@pytest.mark.asyncio
async def test_lawyer_get_comments(client: AsyncClient, session: AsyncSession):
    """测试律师获取评论列表"""
    # Create test data
    user_id = await create_verified_user(session, "comments_user4@test.com", "测试用户4")
    await create_verified_lawyer(session, "comments_lawyer4@test.com", "测试律师4")
    case_id = await create_case(session, user_id)

    token = await get_lawyer_token(client, "comments_lawyer4@test.com")
    headers = {"Authorization": f"Bearer {token}"}

    # 先发一条评论
    await client.post(f"/api/lawyer/cases/{case_id}/comments", json={"content": "律师的评论"}, headers=headers)

    # 获取评论列表
    response = await client.get(f"/api/lawyer/cases/{case_id}/comments", headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert len(data["comments"]) >= 1
    assert data["hasCommented"]


@pytest.mark.asyncio
async def test_user_get_all_comments(client: AsyncClient, session: AsyncSession):
    """测试用户获取所有评论"""
    # Create test data
    user_id = await create_verified_user(session, "comments_user5@test.com", "测试用户5")
    await create_verified_lawyer(session, "comments_lawyer5@test.com", "测试律师5")
    case_id = await create_case(session, user_id)

    # 律师先评论
    lawyer_token = await get_lawyer_token(client, "comments_lawyer5@test.com")
    await client.post(
        f"/api/lawyer/cases/{case_id}/comments",
        json={"content": "律师的评论"},
        headers={"Authorization": f"Bearer {lawyer_token}"},
    )

    # 用户获取评论列表
    user_token = await get_user_token(client, "comments_user5@test.com")
    response = await client.get(f"/api/cases/{case_id}/comments", headers={"Authorization": f"Bearer {user_token}"})

    assert response.status_code == 200
    data = response.json()
    assert len(data["comments"]) >= 1


@pytest.mark.asyncio
async def test_case_not_found(client: AsyncClient, session: AsyncSession):
    """测试案件不存在"""
    await create_verified_lawyer(session, "comments_lawyer6@test.com", "测试律师6")
    token = await get_lawyer_token(client, "comments_lawyer6@test.com")

    response = await client.post(
        "/api/lawyer/cases/nonexistent-case-id/comments",
        json={"content": "这是评论"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404
    assert "案件不存在" in response.json()["detail"]


@pytest.mark.asyncio
async def test_lawyer_first_comment_points_exception(client: AsyncClient, session: AsyncSession):
    user_id = await create_verified_user(session, "cm_usr_exc@test.com", "User Exc")
    await create_verified_lawyer(session, "cm_lwy_exc@test.com", "Lawyer Exc")
    case_id = await create_case(session, user_id)
    token = await get_lawyer_token(client, "cm_lwy_exc@test.com")

    from unittest.mock import patch

    with patch("app.api.case_comments.point_service.add_points", side_effect=Exception("DB fail")):
        res = await client.post(
            f"/api/lawyer/cases/{case_id}/comments",
            json={"content": "Comment with exception"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert res.status_code == 200
        data = res.json()
        assert data["pointsAwarded"] == 0
        assert data["comment"]["content"] == "Comment with exception"


@pytest.mark.asyncio
async def test_lawyer_get_comments_not_found(client: AsyncClient, session: AsyncSession):
    await create_verified_lawyer(session, "lwy_not_found_get@test.com", "not found")
    token = await get_lawyer_token(client, "lwy_not_found_get@test.com")
    res = await client.get("/api/lawyer/cases/nonexistent/comments", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_user_create_comment_not_found(client: AsyncClient, session: AsyncSession):
    await create_verified_user(session, "usr_not_found_create@test.com", "not found")
    token = await get_user_token(client, "usr_not_found_create@test.com")
    res = await client.post(
        "/api/cases/nonexistent/comments", json={"content": "Hello"}, headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_user_get_comments_not_found(client: AsyncClient, session: AsyncSession):
    await create_verified_user(session, "usr_not_found_get@test.com", "not found")
    token = await get_user_token(client, "usr_not_found_get@test.com")
    res = await client.get("/api/cases/nonexistent/comments", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 404
