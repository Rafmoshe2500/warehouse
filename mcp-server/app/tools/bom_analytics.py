from typing import Any, Literal, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp


@mcp.tool(
    annotations=ToolAnnotations(
        title="Seed BOM Historical Analytics",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def seed_bom_analytics() -> dict[str, Any]:
    """Initialize/refresh historical BOM price data by scanning all existing procurement orders."""
    return await warehouse_client.post("/api/bom-analytics/seed")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Search BOM Part Numbers",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def search_bom_parts(
    q: str,
    item_type: Optional[Literal["main", "component"]] = None,
    limit: int = 15,
) -> dict[str, Any]:
    """Autocomplete search returning distinct BOM part numbers matching q."""
    return await warehouse_client.get(
        "/api/bom-analytics/search-parts",
        params={"q": q, "item_type": item_type, "limit": limit},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get BOM Part Price Trends",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_bom_part_trends(
    part_number: str,
    item_type: Optional[Literal["main", "component"]] = None,
) -> dict[str, Any]:
    """Return historical pricing trends for a specific BOM part number."""
    return await warehouse_client.get(
        f"/api/bom-analytics/trends/{part_number}",
        params={"item_type": item_type},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get BOM Aggregate Price Trends",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_bom_aggregate_trends(
    main_part: str,
    secondary_parts: list[str],
) -> dict[str, Any]:
    """Cross-order price aggregation combining a main part with secondary component parts."""
    return await warehouse_client.post(
        "/api/bom-analytics/aggregate-trends",
        json={"main_part": main_part, "secondary_parts": secondary_parts},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get BOM Vendor Discounts",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_bom_vendor_discounts(months: int = 12) -> dict[str, Any]:
    """Calculate average discount percentages granted by each vendor over the last N months."""
    return await warehouse_client.get(
        "/api/bom-analytics/vendor-discounts",
        params={"months": months},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get BOM Vendor Spending",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_bom_vendor_spending(
    resolution: Literal["daily", "monthly", "yearly"] = "monthly",
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> dict[str, Any]:
    """Return total spending per vendor per time bucket (YYYY-MM-DD optional start_date/end_date)."""
    return await warehouse_client.get(
        "/api/bom-analytics/vendor-spending",
        params={
            "resolution": resolution,
            "start_date": start_date,
            "end_date": end_date,
        },
    )
