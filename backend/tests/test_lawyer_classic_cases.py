
import pytest
import pytest_asyncio
from httpx import AsyncClient


@pytest_asyncio.fixture
async def lawyer_token(client: AsyncClient) -> str:
    """注册律师并返回认证 token"""
    response = await client.post(
        "/api/lawyer/auth/register",
        json={
            "email": "classic_case_lawyer@example.com",
            "password": "password123",
            "name": "Classic Case Lawyer",
            "lawFirm": "Test Firm",
            "licenseNumber": "CC12345",
            "phone": "555-1234",
            "specialties": ["婚姻家庭", "刑事辩护", "劳动争议"]
        },
    )
    assert response.status_code == 200
    return response.json()["session"]["access_token"]


@pytest.fixture
def classic_case_data():
    """经典案例测试数据"""
    return {
        "title": "离婚财产分割案",
        "summary": "成功帮助当事人争取到合理的财产分割方案",
        "caseType": "婚姻家庭",
        "clientDemand": "希望能够获得公平的财产分割，包括房产、存款等",
        "finalResult": "成功帮助当事人获得50%的共同财产，包括一套房产和100万存款"
    }


@pytest.mark.asyncio
async def test_create_classic_case_success(client: AsyncClient, lawyer_token: str, classic_case_data: dict):
    """测试创建经典案例成功"""
    response = await client.post(
        "/api/lawyer/classic-cases",
        headers={"Authorization": f"Bearer {lawyer_token}"},
        json=classic_case_data
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == classic_case_data["title"]
    assert data["summary"] == classic_case_data["summary"]
    assert data["caseType"] == classic_case_data["caseType"]
    assert data["clientDemand"] == classic_case_data["clientDemand"]
    assert data["finalResult"] == classic_case_data["finalResult"]
    assert "id" in data
    assert "lawyerId" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_create_classic_case_invalid_type(client: AsyncClient, lawyer_token: str):
    """测试创建经典案例时使用无效类型"""
    response = await client.post(
        "/api/lawyer/classic-cases",
        headers={"Authorization": f"Bearer {lawyer_token}"},
        json={
            "title": "测试案例",
            "summary": "测试简介",
            "caseType": "不存在的类型",  # 不在 specialties 中
            "clientDemand": "测试诉求",
            "finalResult": "测试结果"
        }
    )
    assert response.status_code == 400
    assert "擅长领域" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_my_classic_cases(client: AsyncClient, lawyer_token: str, classic_case_data: dict):
    """测试获取当前律师的经典案例列表"""
    # 先创建一个案例
    await client.post(
        "/api/lawyer/classic-cases",
        headers={"Authorization": f"Bearer {lawyer_token}"},
        json=classic_case_data
    )
    
    # 获取列表
    response = await client.get(
        "/api/lawyer/classic-cases",
        headers={"Authorization": f"Bearer {lawyer_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["title"] == classic_case_data["title"]


@pytest.mark.asyncio
async def test_update_classic_case(client: AsyncClient, lawyer_token: str, classic_case_data: dict):
    """测试更新经典案例"""
    # 创建案例
    create_response = await client.post(
        "/api/lawyer/classic-cases",
        headers={"Authorization": f"Bearer {lawyer_token}"},
        json=classic_case_data
    )
    case_id = create_response.json()["id"]
    
    # 更新案例
    update_response = await client.put(
        f"/api/lawyer/classic-cases/{case_id}",
        headers={"Authorization": f"Bearer {lawyer_token}"},
        json={"title": "更新后的标题", "caseType": "刑事辩护"}
    )
    assert update_response.status_code == 200
    data = update_response.json()
    assert data["title"] == "更新后的标题"
    assert data["caseType"] == "刑事辩护"
    # 未更新的字段保持不变
    assert data["summary"] == classic_case_data["summary"]


@pytest.mark.asyncio
async def test_delete_classic_case(client: AsyncClient, lawyer_token: str, classic_case_data: dict):
    """测试删除经典案例"""
    # 创建案例
    create_response = await client.post(
        "/api/lawyer/classic-cases",
        headers={"Authorization": f"Bearer {lawyer_token}"},
        json=classic_case_data
    )
    case_id = create_response.json()["id"]
    
    # 删除案例
    delete_response = await client.delete(
        f"/api/lawyer/classic-cases/{case_id}",
        headers={"Authorization": f"Bearer {lawyer_token}"}
    )
    assert delete_response.status_code == 204
    
    # 验证已删除
    get_response = await client.get(
        "/api/lawyer/classic-cases",
        headers={"Authorization": f"Bearer {lawyer_token}"}
    )
    case_ids = [c["id"] for c in get_response.json()]
    assert case_id not in case_ids


@pytest.mark.asyncio
async def test_get_classic_cases_unauthorized(client: AsyncClient):
    """测试未授权访问"""
    response = await client.get("/api/lawyer/classic-cases")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_public_get_lawyer_classic_cases(client: AsyncClient, lawyer_token: str, classic_case_data: dict):
    """测试公开获取律师的经典案例"""
    # 创建案例
    create_response = await client.post(
        "/api/lawyer/classic-cases",
        headers={"Authorization": f"Bearer {lawyer_token}"},
        json=classic_case_data
    )
    lawyer_id = create_response.json()["lawyerId"]
    
    # 公开获取
    response = await client.get(f"/api/lawyers/{lawyer_id}/classic-cases")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_public_get_nonexistent_lawyer_cases(client: AsyncClient):
    """测试获取不存在律师的经典案例"""
    response = await client.get("/api/lawyers/nonexistent-id/classic-cases")
    assert response.status_code == 404
