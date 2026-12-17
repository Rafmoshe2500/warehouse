from typing import Any, Literal, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp

UserRole = Literal["superadmin", "admin", "user"]
UserType = Literal["local", "ad"]


@mcp.tool(
    annotations=ToolAnnotations(
        title="List Users (Admin)",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def list_users() -> dict[str, Any]:
    """List all warehouse system users (Admin/SuperAdmin only)."""
    return await warehouse_client.get("/api/admin/users")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get User by ID (Admin)",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_user(user_id: str) -> dict[str, Any]:
    """Get details for a single user by ID (Admin/SuperAdmin only)."""
    return await warehouse_client.get(f"/api/admin/users/{user_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Create User (Admin)",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def create_user(
    username: str,
    password: Optional[str] = None,
    user_type: UserType = "local",
    role: UserRole = "user",
    permissions: Optional[list[str]] = None,
) -> dict[str, Any]:
    """Create a new warehouse user (Admin/SuperAdmin only).

    Args:
        username: Unique username (3-50 characters).
        password: Required for local users (min 4 chars); omit for AD users.
        user_type: 'local' or 'ad' (Active Directory).
        role: User role ('user', 'admin', or 'superadmin').
        permissions: Optional list of fine-grained permission strings.
    """
    payload: dict[str, Any] = {
        "username": username,
        "user_type": user_type,
        "role": role,
        "permissions": permissions or [],
    }
    if password is not None:
        payload["password"] = password
    return await warehouse_client.post("/api/admin/users", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Update User (Admin)",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def update_user(
    user_id: str,
    username: Optional[str] = None,
    role: Optional[UserRole] = None,
    permissions: Optional[list[str]] = None,
    is_active: Optional[bool] = None,
    user_type: Optional[UserType] = None,
) -> dict[str, Any]:
    """Update a user's username, role, permissions, user_type, or active status (Admin/SuperAdmin only)."""
    payload = {
        k: v
        for k, v in {
            "username": username,
            "role": role,
            "permissions": permissions,
            "is_active": is_active,
            "user_type": user_type,
        }.items()
        if v is not None
    }
    return await warehouse_client.put(f"/api/admin/users/{user_id}", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Delete User (Admin)",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def delete_user(user_id: str, reason: str) -> dict[str, Any]:
    """Delete a user account (Admin/SuperAdmin only, requires reason >= 3 chars)."""
    return await warehouse_client.delete(
        f"/api/admin/users/{user_id}",
        json={"reason": reason},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get User Statistics (Admin)",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_user_stats() -> dict[str, Any]:
    """Get user statistics for the admin dashboard (Admin/SuperAdmin only)."""
    return await warehouse_client.get("/api/admin/stats")
