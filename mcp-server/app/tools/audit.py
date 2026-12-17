from typing import Any, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp


@mcp.tool(
    annotations=ToolAnnotations(
        title="List Audit Logs (Admin)",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def list_audit_logs(
    page: int = 1,
    page_size: int = 50,
    action: Optional[str] = None,
    actor: Optional[str] = None,
    target_user: Optional[str] = None,
    target_resource: Optional[str] = None,
    resource_id: Optional[str] = None,
    search: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> dict[str, Any]:
    """Query system audit logs with optional filters (Admin/SuperAdmin only).

    Args:
        page: Page number (>= 1).
        page_size: Entries per page (1..100, default 50).
        action: Filter by AuditAction (e.g. 'item_create', 'item_update', 'item_delete', 'procurement_create', 'user_login').
        actor: Filter by actor username.
        target_user: Filter by target username.
        target_resource: Filter by target resource type (e.g. 'procurement_order').
        resource_id: Filter by specific resource ID.
        search: Free-text search across audit log entries.
        start_date: ISO-8601 start timestamp.
        end_date: ISO-8601 end timestamp.
    """
    return await warehouse_client.get(
        "/api/audit/logs",
        params={
            "page": page,
            "page_size": page_size,
            "action": action,
            "actor": actor,
            "target_user": target_user,
            "target_resource": target_resource,
            "resource_id": resource_id,
            "search": search,
            "start_date": start_date,
            "end_date": end_date,
        },
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Create Manual Audit Log",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def create_audit_log(
    action: str,
    actor: str,
    actor_role: str = "user",
    target_user: Optional[str] = None,
    target_role: Optional[str] = None,
    target_resource: Optional[str] = None,
    resource_id: Optional[str] = None,
    changes: Optional[dict[str, Any]] = None,
    reason: Optional[str] = None,
    details: Optional[str] = None,
) -> dict[str, Any]:
    """Create a manual audit log entry (e.g. for UNDO actions)."""
    payload = {
        "action": action,
        "actor": actor,
        "actor_role": actor_role,
        "target_user": target_user,
        "target_role": target_role,
        "target_resource": target_resource,
        "resource_id": resource_id,
        "changes": changes,
        "reason": reason,
        "details": details,
    }
    return await warehouse_client.post("/api/audit/logs", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get User Audit Activity (Admin)",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_user_audit_activity(
    username: str,
    page: int = 1,
    page_size: int = 50,
) -> dict[str, Any]:
    """Get all audit activity where the specified user is either the actor or the target (Admin/SuperAdmin only)."""
    return await warehouse_client.get(
        f"/api/audit/users/{username}",
        params={"page": page, "page_size": page_size},
    )
