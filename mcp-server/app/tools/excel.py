import base64
from typing import Any, Literal, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp

EXCEL_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@mcp.tool(
    annotations=ToolAnnotations(
        title="Import Inventory Excel",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def import_items_excel(
    file_base64: str,
    filename: str = "inventory_import.xlsx",
) -> dict[str, Any]:
    """Import inventory items from a base64-encoded Excel (.xlsx/.xls) file.

    Args:
        file_base64: Base64-encoded binary contents of the Excel file.
        filename: Original filename (should end with .xlsx or .xls).
    """
    content = base64.b64decode(file_base64)
    return await warehouse_client.post(
        "/api/items/import-excel",
        files={"file": (filename, content, EXCEL_MIME)},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Import Project Allocations Excel",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def import_project_allocations_excel(
    file_base64: str,
    filename: str = "project_allocations.xlsx",
) -> dict[str, Any]:
    """Import project allocations Excel file to update reserved-for-project fields ('שריון עבור').

    Args:
        file_base64: Base64-encoded binary contents of the Excel file.
        filename: Original filename (should end with .xlsx or .xls).
    """
    content = base64.b64decode(file_base64)
    return await warehouse_client.post(
        "/api/items/import-projects",
        files={"file": (filename, content, EXCEL_MIME)},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Export Inventory to Excel",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def export_items_excel(
    search: Optional[str] = None,
    catalog_number: Optional[str] = None,
    serial: Optional[str] = None,
    manufacturer: Optional[str] = None,
    description: Optional[str] = None,
    location: Optional[str] = None,
    current_stock: Optional[str] = None,
    purpose: Optional[str] = None,
    notes: Optional[str] = None,
    export_mode: Literal["all", "current"] = "all",
    page: int = 1,
    limit: int = 30,
) -> dict[str, Any]:
    """Export filtered inventory items to an Excel (.xlsx) file returned as base64.

    Args:
        search: Free-text search filter.
        catalog_number: Filter by catalog number.
        serial: Filter by serial number.
        manufacturer: Filter by manufacturer.
        description: Filter by description.
        location: Filter by warehouse location.
        current_stock: Filter by current stock.
        purpose: Filter by purpose.
        notes: Filter by notes.
        export_mode: 'all' to export all matching rows, or 'current' for a single page.
        page: Page number (when export_mode='current').
        limit: Items per page (when export_mode='current').
    """
    content, headers = await warehouse_client.get_bytes(
        "/api/items/export-excel",
        params={
            "search": search,
            "catalog_number": catalog_number,
            "serial": serial,
            "manufacturer": manufacturer,
            "description": description,
            "location": location,
            "current_stock": current_stock,
            "purpose": purpose,
            "notes": notes,
            "export_mode": export_mode,
            "page": page,
            "limit": limit,
        },
    )
    return {
        "filename": "inventory_export.xlsx",
        "content_type": headers.get("content-type", EXCEL_MIME),
        "size_bytes": len(content),
        "file_base64": base64.b64encode(content).decode("ascii"),
    }
