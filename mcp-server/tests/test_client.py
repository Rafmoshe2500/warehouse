import httpx
import pytest

from app.client import WarehouseAPIError, WarehouseClient
from app.context import request_bearer_token


@pytest.mark.asyncio
async def test_client_forwards_per_request_bearer_token():
    captured_headers = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured_headers.update(dict(request.headers))
        return httpx.Response(200, json={"items": [], "total": 0})

    client = WarehouseClient(base_url="http://test-backend")
    client._client = httpx.AsyncClient(
        base_url="http://test-backend",
        transport=httpx.MockTransport(handler),
    )

    token_ctx = request_bearer_token.set("user-jwt-123")
    try:
        result = await client.get("/api/items", params={"page": 1, "search": None})
    finally:
        request_bearer_token.reset(token_ctx)
        await client.close()

    assert result == {"items": [], "total": 0}
    assert captured_headers["authorization"] == "Bearer user-jwt-123"


@pytest.mark.asyncio
async def test_client_service_account_login_and_401_refresh():
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path, request.headers.get("authorization")))
        if request.url.path == "/api/auth/login":
            token = "token-1" if len([c for c in calls if c[1] == "/api/auth/login"]) == 1 else "token-2"
            return httpx.Response(200, json={"access_token": token, "token_type": "bearer"})
        if request.headers.get("authorization") == "Bearer token-1":
            return httpx.Response(401, json={"detail": "Token expired"})
        return httpx.Response(200, json={"ok": True})

    client = WarehouseClient(
        base_url="http://test-backend",
        username="svc-mcp",
        password="secret",
    )
    client._client = httpx.AsyncClient(
        base_url="http://test-backend",
        transport=httpx.MockTransport(handler),
    )

    result = await client.get("/api/analytics/dashboard")
    await client.close()

    assert result == {"ok": True}
    assert len([c for c in calls if c[1] == "/api/auth/login"]) == 2
    assert calls[-1][2] == "Bearer token-2"


@pytest.mark.asyncio
async def test_client_raises_warehouse_api_error_on_403():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403, json={"detail": "Admin required"})

    client = WarehouseClient(base_url="http://test-backend")
    client.set_service_token("some-token")
    client._client = httpx.AsyncClient(
        base_url="http://test-backend",
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(WarehouseAPIError) as exc_info:
        await client.get("/api/admin/users")
    await client.close()

    assert exc_info.value.status_code == 403
    assert "Admin required" in exc_info.value.detail
