from unittest.mock import MagicMock, patch

import pytest

from app.utils.ip_utils import get_location_from_ip


@pytest.mark.asyncio
async def test_get_location_from_empty_local_ip():
    assert await get_location_from_ip(None) is None
    assert await get_location_from_ip("") is None
    assert await get_location_from_ip("127.0.0.1") is None
    assert await get_location_from_ip("localhost") is None
    assert await get_location_from_ip("::1") is None


@pytest.mark.asyncio
async def test_get_location_from_private_ip():
    assert await get_location_from_ip("192.168.1.1") is None
    assert await get_location_from_ip("10.0.0.5") is None


@pytest.mark.asyncio
async def test_get_location_from_invalid_ip():
    assert await get_location_from_ip("invalid-ip") is None
    assert await get_location_from_ip("999.999.999.999") is None


@pytest.mark.asyncio
async def test_get_location_success():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"status": "success", "city": "Beijing", "regionName": "Beijing"}

    # patch httpx.AsyncClient.get directly inside the class
    class MockClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

        async def get(self, url):
            return mock_resp

    with patch("httpx.AsyncClient", return_value=MockClient()):
        res = await get_location_from_ip("8.8.8.8")
        assert res == "Beijing"


@pytest.mark.asyncio
async def test_get_location_success_fallback_region():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"status": "success", "city": "", "regionName": "Guangdong"}

    class MockClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

        async def get(self, url):
            return mock_resp

    with patch("httpx.AsyncClient", return_value=MockClient()):
        res = await get_location_from_ip("8.8.8.8")
        assert res == "Guangdong"


@pytest.mark.asyncio
async def test_get_location_api_failed_status():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"status": "fail", "message": "private range"}

    class MockClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

        async def get(self, url):
            return mock_resp

    with patch("httpx.AsyncClient", return_value=MockClient()):
        res = await get_location_from_ip("8.8.8.8")
        assert res is None


@pytest.mark.asyncio
async def test_get_location_http_error():
    mock_resp = MagicMock()
    mock_resp.status_code = 500

    class MockClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

        async def get(self, url):
            return mock_resp

    with patch("httpx.AsyncClient", return_value=MockClient()):
        res = await get_location_from_ip("8.8.8.8")
        assert res is None


@pytest.mark.asyncio
async def test_get_location_exception():
    class MockClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

        async def get(self, url):
            raise Exception("Connection error")

    with patch("httpx.AsyncClient", return_value=MockClient()):
        res = await get_location_from_ip("8.8.8.8")
        assert res is None
