from typing import Any, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Dashboard Analytics",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_dashboard_stats(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> dict[str, Any]:
    """Retrieve high-level warehouse dashboard KPIs and inventory statistics (optional ISO date range)."""
    return await warehouse_client.get(
        "/api/analytics/dashboard",
        params={"start_date": start_date, "end_date": end_date},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Activity Analytics",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_activity_stats(days: int = 7) -> dict[str, Any]:
    """Retrieve warehouse activity trends over the last N days (default 7)."""
    return await warehouse_client.get("/api/analytics/activity", params={"days": days})


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Item Project Stats",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_item_project_stats(catalog_number: str) -> dict[str, Any]:
    """Retrieve project allocation and stock analytics for a specific catalog number (מק\"ט)."""
    return await warehouse_client.get(f"/api/analytics/item/{catalog_number}")
