
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from tests.auth_helper import register_and_login
from app.case_comment_models import CaseComment

@pytest.mark.asyncio
async def test_case_has_comments(client: AsyncClient, session: AsyncSession):
    # Register and login
    token = await register_and_login(client, session, "comment_vis@example.com", "password123", "Comment Vis User")
    
    # Create case
    case_data = {
        "conversation": [{"role": "user", "content": "Hello"}],
        "evidence": [],
        "status": "draft"
    }
    response = await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
        json=case_data,
    )
    case_id = response.json()["id"]
    
    # Check case details - should have has_comments = False
    get_res = await client.get(
        f"/api/cases/{case_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert get_res.json()["has_comments"] is False
    
    # Add a comment directly to DB (mocking lawyer action)
    comment = CaseComment(
        case_id=case_id,
        lawyer_id="some_lawyer_id",
        content="This is a test comment",
        is_lawyer_comment=True
    )
    session.add(comment)
    await session.commit()
    
    # Check case details again - should have has_comments = True
    get_res_2 = await client.get(
        f"/api/cases/{case_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert get_res_2.json()["has_comments"] is True
    
    # Check list endpoint too
    list_res = await client.get(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"}
    )
    case_in_list = next(c for c in list_res.json()["cases"] if c["id"] == case_id)
    assert case_in_list["has_comments"] is True
