from typing import Any

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp


@mcp.tool(
    annotations=ToolAnnotations(
        title="Global Unified Search",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def global_search(q: str, limit: int = 5) -> dict[str, Any]:
    """Unified search across inventory items, procurement orders, and collections.

    Args:
        q: Search query string (1-200 characters).
        limit: Max results per category (1-20, default 5).
    """
    return await warehouse_client.get("/api/search", params={"q": q, "limit": limit})


@mcp.tool(
    annotations=ToolAnnotations(
        title="Search Users",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def search_users(q: str) -> list[dict[str, Any]]:
    """Search users by username or email (available to any authenticated user, min 2 chars)."""
    return await warehouse_client.get("/api/users/search", params={"q": q})


@mcp.tool(
    annotations=ToolAnnotations(
        title="Search Groups",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def search_groups(q: str) -> list[dict[str, Any]]:
    """Search access groups by name (available to any authenticated user, min 2 chars)."""
    return await warehouse_client.get("/api/users/groups/search", params={"q": q})


@mcp.tool(
    annotations=ToolAnnotations(
        title="Retrain AI BOM Classifier (Admin)",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def retrain_ai_classifier() -> dict[str, Any]:
    """Retrain the BOM component ML classifier from verified MongoDB data + static CSV (Admin/SuperAdmin only)."""
    return await warehouse_client.post("/api/ai/retrain")
