from typing import Any, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp


@mcp.tool(
    annotations=ToolAnnotations(
        title="Search Unique Catalog",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_catalog(
    search: Optional[str] = None,
    catalog_number: Optional[str] = None,
    description: Optional[str] = None,
    manufacturer: Optional[str] = None,
    sort_by: Optional[str] = None,
    sort_order: str = "asc",
    page: int = 1,
    limit: int = 30,
) -> dict[str, Any]:
    """Search the aggregated unique catalog (מק\"טים ייחודיים) with calculated stock counts."""
    return await warehouse_client.get(
        "/api/catalog",
        params={
            "search": search,
            "catalog_number": catalog_number,
            "description": description,
            "manufacturer": manufacturer,
            "sort_by": sort_by,
            "sort_order": sort_order,
            "page": page,
            "limit": limit,
        },
    )
