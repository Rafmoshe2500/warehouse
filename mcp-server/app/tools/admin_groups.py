from typing import Any, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp


@mcp.tool(
    annotations=ToolAnnotations(
        title="List Groups (Admin)",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def list_groups() -> dict[str, Any]:
    """List all access groups (Admin/SuperAdmin only)."""
    return await warehouse_client.get("/api/admin/groups")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Group by ID (Admin)",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_group(group_id: str) -> dict[str, Any]:
    """Get details for a single access group by ID (Admin/SuperAdmin only)."""
    return await warehouse_client.get(f"/api/admin/groups/{group_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Create Group (Admin)",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def create_group(
    name: str,
    role: str = "user",
    permissions: Optional[list[str]] = None,
) -> dict[str, Any]:
    """Create a new access group (Admin/SuperAdmin only).

    Args:
        name: Group name (2-100 characters).
        role: Role assigned to group members (default 'user').
        permissions: Optional list of fine-grained permission strings.
    """
    return await warehouse_client.post(
        "/api/admin/groups",
        json={"name": name, "role": role, "permissions": permissions or []},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Update Group (Admin)",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def update_group(
    group_id: str,
    name: Optional[str] = None,
    role: Optional[str] = None,
    permissions: Optional[list[str]] = None,
    is_active: Optional[bool] = None,
) -> dict[str, Any]:
    """Update an existing access group's name, role, permissions, or active status (Admin/SuperAdmin only)."""
    payload = {
        k: v
        for k, v in {
            "name": name,
            "role": role,
            "permissions": permissions,
            "is_active": is_active,
        }.items()
        if v is not None
    }
    return await warehouse_client.put(f"/api/admin/groups/{group_id}", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Delete Group (Admin)",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def delete_group(group_id: str, reason: str) -> dict[str, Any]:
    """Delete an access group (Admin/SuperAdmin only, requires reason >= 3 chars)."""
    return await warehouse_client.delete(
        f"/api/admin/groups/{group_id}",
        json={"reason": reason},
    )
