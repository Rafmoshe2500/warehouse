import base64
import json
from typing import Any, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp

EXCEL_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@mcp.tool(
    annotations=ToolAnnotations(
        title="Scan BOM Excel File",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def scan_bom(
    file_base64: str,
    filename: str = "bom.xlsx",
    format: str = "netapp_pricing_template",
) -> dict[str, Any]:
    """Scan a vendor BOM Excel file (.xlsx/.xls), classify components with AI, and upload to storage.

    Args:
        file_base64: Base64-encoded contents of the BOM Excel file.
        filename: Filename ending in .xlsx or .xls.
        format: BOM format strategy ID (e.g. 'netapp_pricing_template', 'dell_quote', 'hpe_quote', 'cisco_quote', or custom template format_id).
    """
    content = base64.b64decode(file_base64)
    return await warehouse_client.post(
        "/api/bom/scan",
        params={"format": format},
        files={"file": (filename, content, EXCEL_MIME)},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Save BOM Part to Catalog",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def save_bom_part(
    part_number: str,
    description_he: str,
    category: str,
    important: bool,
    excel_description: str = "",
) -> dict[str, Any]:
    """Save or update a part number classification in the BOM catalog."""
    return await warehouse_client.post(
        f"/api/bom/parts/{part_number}",
        json={
            "description_he": description_he,
            "category": category,
            "important": important,
            "excel_description": excel_description,
        },
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="List BOM Catalog Parts",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def list_bom_parts() -> dict[str, Any]:
    """Retrieve all saved parts from the BOM classification catalog."""
    return await warehouse_client.get("/api/bom/parts")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Edit Scanned BOM Items",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def edit_bom_scan_items(
    vendor: str,
    items: list[dict[str, Any]],
    order_id: Optional[str] = None,
) -> dict[str, Any]:
    """Edit scanned BOM items after AI classification (updates catalog and optionally the procurement order).

    Args:
        vendor: Vendor name (e.g. 'DELL', 'NETAPP', 'HPE').
        items: Non-empty list of edits ({part_number, description_he?, category?, part_alias?, excel_description?}).
        order_id: Optional procurement order ID to patch bom_data directly.
    """
    payload: dict[str, Any] = {"vendor": vendor, "items": items}
    if order_id is not None:
        payload["order_id"] = order_id
    return await warehouse_client.patch("/api/bom/scan/items", json=payload)


# ── BOM Templates ────────────────────────────────────────────────────────────


@mcp.tool(
    annotations=ToolAnnotations(
        title="List BOM Templates",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def list_bom_templates() -> dict[str, Any]:
    """Return all active vendor BOM parsing templates."""
    return await warehouse_client.get("/api/bom/templates/")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get BOM Template",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_bom_template(template_id: str) -> dict[str, Any]:
    """Get a single BOM parsing template by ID."""
    return await warehouse_client.get(f"/api/bom/templates/{template_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Create BOM Template (Admin)",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def create_bom_template(
    vendor_name: str,
    column_map: dict[str, str],
    header_detection: dict[str, Any],
    group_detection: dict[str, Any],
    description: Optional[str] = None,
    data_row_filter: Optional[dict[str, Any]] = None,
    color: Optional[str] = None,
    logo: Optional[str] = None,
) -> dict[str, Any]:
    """Create a new vendor BOM parsing template (Admin only).

    Args:
        vendor_name: Vendor display name.
        column_map: Mapping of Excel column headers to internal field keys (must include 'part_number').
        header_detection: Header detection config ({keyword, max_scan_rows?}).
        group_detection: Group detection config ({mode, config?}).
        description: Optional description.
        data_row_filter: Optional regex row filter ({column, pattern}).
        color: Optional hex accent color.
        logo: Optional emoji/label.
    """
    payload: dict[str, Any] = {
        "vendor_name": vendor_name,
        "column_map": column_map,
        "header_detection": header_detection,
        "group_detection": group_detection,
    }
    if description is not None:
        payload["description"] = description
    if data_row_filter is not None:
        payload["data_row_filter"] = data_row_filter
    if color is not None:
        payload["color"] = color
    if logo is not None:
        payload["logo"] = logo
    return await warehouse_client.post("/api/bom/templates/", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Update BOM Template (Admin)",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def update_bom_template(
    template_id: str,
    vendor_name: Optional[str] = None,
    description: Optional[str] = None,
    column_map: Optional[dict[str, str]] = None,
    header_detection: Optional[dict[str, Any]] = None,
    group_detection: Optional[dict[str, Any]] = None,
    data_row_filter: Optional[dict[str, Any]] = None,
    is_active: Optional[bool] = None,
    color: Optional[str] = None,
    logo: Optional[str] = None,
) -> dict[str, Any]:
    """Update an existing BOM parsing template (Admin only)."""
    payload = {
        k: v
        for k, v in {
            "vendor_name": vendor_name,
            "description": description,
            "column_map": column_map,
            "header_detection": header_detection,
            "group_detection": group_detection,
            "data_row_filter": data_row_filter,
            "is_active": is_active,
            "color": color,
            "logo": logo,
        }.items()
        if v is not None
    }
    return await warehouse_client.put(f"/api/bom/templates/{template_id}", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Delete BOM Template (Admin)",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def delete_bom_template(template_id: str) -> dict[str, Any]:
    """Deactivate/delete a BOM parsing template (Admin only)."""
    return await warehouse_client.delete(f"/api/bom/templates/{template_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Preview BOM Excel Rows (Admin)",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def preview_bom_excel(
    file_base64: str,
    filename: str = "sample_bom.xlsx",
) -> dict[str, Any]:
    """Upload a base64 Excel file and return the first rows as JSON for the BOM template wizard (Admin only)."""
    content = base64.b64decode(file_base64)
    return await warehouse_client.post(
        "/api/bom/templates/preview-excel",
        files={"file": (filename, content, EXCEL_MIME)},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Validate BOM Template Config (Admin)",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def validate_bom_template(
    file_base64: str,
    config: dict[str, Any],
    filename: str = "sample_bom.xlsx",
) -> dict[str, Any]:
    """Validate a BOM template configuration dict against a sample base64 Excel file (Admin only)."""
    content = base64.b64decode(file_base64)
    return await warehouse_client.post(
        "/api/bom/templates/validate",
        files={"file": (filename, content, EXCEL_MIME)},
        data={"config": json.dumps(config)},
    )
