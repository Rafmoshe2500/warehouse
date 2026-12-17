from typing import Any

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp


@mcp.tool(
    annotations=ToolAnnotations(
        title="Backend Health Check",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def health_check() -> dict[str, Any]:
    """Check the health of the Warehouse backend API and its MongoDB connection."""
    return await warehouse_client.health_check()


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Current User",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_current_user() -> dict[str, Any]:
    """Return the authenticated user's username, role, and user_id."""
    return await warehouse_client.get("/api/auth/me")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Login to Warehouse",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def login(username: str, password: str, save_session: bool = True) -> dict[str, Any]:
    """Authenticate with username and password and obtain a JWT access token.

    Args:
        username: Account username.
        password: Account password.
        save_session: When True, caches the token for subsequent MCP tool calls in this session.
    """
    result = await warehouse_client.post(
        "/api/auth/login",
        json={"username": username, "password": password},
        auth_required=False,
    )
    if save_session and isinstance(result, dict) and result.get("access_token"):
        warehouse_client.set_service_token(result["access_token"])
    return {
        "authenticated": True,
        "token_type": result.get("token_type", "bearer") if isinstance(result, dict) else "bearer",
        "session_saved": save_session,
    }


@mcp.tool(
    annotations=ToolAnnotations(
        title="Domain Login (ADFS)",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def domain_login(username: str, save_session: bool = True) -> dict[str, Any]:
    """Authenticate via domain login (ADFS) using a domain username.

    Args:
        username: Domain username.
        save_session: When True, caches the token for subsequent MCP tool calls in this session.
    """
    result = await warehouse_client.post(
        "/api/auth/domain-login",
        json={"username": username},
        auth_required=False,
    )
    if save_session and isinstance(result, dict) and result.get("access_token"):
        warehouse_client.set_service_token(result["access_token"])
    return {
        "authenticated": True,
        "token_type": result.get("token_type", "bearer") if isinstance(result, dict) else "bearer",
        "session_saved": save_session,
    }


@mcp.tool(
    annotations=ToolAnnotations(
        title="Change Own Password",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def change_password(current_password: str, new_password: str) -> dict[str, Any]:
    """Change the currently authenticated user's password.

    Args:
        current_password: The user's current password.
        new_password: The new password (minimum 4 characters).
    """
    return await warehouse_client.put(
        "/api/auth/password",
        json={"current_password": current_password, "new_password": new_password},
    )
