import base64
from typing import Any, Literal, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp

ProcurementStatus = Literal[
    "waiting_bom_emf",
    "waiting_shipment",
    "shipped",
    "received",
    "waiting_bom",
    "waiting_emf",
    "waiting_order",
    "ordered",
]


@mcp.tool(
    annotations=ToolAnnotations(
        title="List Procurement Orders",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def list_procurement_orders(
    page: int = 1,
    page_size: int = 50,
    search: Optional[str] = None,
    catalog_number: Optional[str] = None,
    manufacturer: Optional[str] = None,
    emf_number: Optional[str] = None,
    status_in: Optional[list[ProcurementStatus]] = None,
    status_ne: Optional[ProcurementStatus] = None,
) -> dict[str, Any]:
    """List procurement orders with pagination and optional filters.

    Args:
        page: Page number (>= 1).
        page_size: Orders per page (1..100, default 50).
        search: Free-text search across procurement orders.
        catalog_number: Filter by catalog number (מק"ט).
        manufacturer: Filter by manufacturer.
        emf_number: Filter by EMF number.
        status_in: Include only orders with status in this list.
        status_ne: Exclude orders with this status (e.g., 'received' to get open orders).
    """
    return await warehouse_client.get(
        "/api/procurement/orders",
        params={
            "page": page,
            "page_size": page_size,
            "search": search,
            "catalog_number": catalog_number,
            "manufacturer": manufacturer,
            "emf_number": emf_number,
            "status_in": status_in,
            "status_ne": status_ne,
        },
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Procurement Monthly Summary",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_procurement_summary() -> dict[str, Any]:
    """Get procurement monthly summary statistics for the analytics strip."""
    return await warehouse_client.get("/api/procurement/summary")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Procurement Order",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_procurement_order(order_id: str) -> dict[str, Any]:
    """Retrieve a single procurement order by ID, including attached file metadata and BOM data."""
    return await warehouse_client.get(f"/api/procurement/orders/{order_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Create Procurement Order",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def create_procurement_order(
    order_date: str,
    bom_items: list[dict[str, Any]],
    total_amount: float = 0.0,
    status: ProcurementStatus = "waiting_bom_emf",
    emf_number: Optional[str] = None,
    received_bom: bool = False,
    bom_vendor: Optional[str] = None,
    bom_data: Optional[dict[str, Any]] = None,
    bom_file_s3_key: Optional[str] = None,
    bom_filename: Optional[str] = None,
) -> dict[str, Any]:
    """Create a new procurement order (requires procurement write permission).

    Args:
        order_date: Order date in ISO-8601 format (e.g. '2026-12-17T00:00:00Z').
        bom_items: Non-empty list of BOM items ({item_id, catalog_number, manufacturer, description?, quantity, bom_vendor?, part_alias?}).
        total_amount: Total monetary amount (>= 0).
        status: Order status (default 'waiting_bom_emf').
        emf_number: Optional EMF number.
        received_bom: Whether BOM was received.
        bom_vendor: Optional BOM vendor name (e.g. 'DELL', 'NETAPP', 'HPE').
        bom_data: Optional scanned BOM data structure.
        bom_file_s3_key: Optional S3 key from scan_bom.
        bom_filename: Optional original filename from scan_bom.
    """
    payload: dict[str, Any] = {
        "order_date": order_date,
        "bom_items": bom_items,
        "total_amount": total_amount,
        "status": status,
        "received_bom": received_bom,
    }
    if emf_number is not None:
        payload["emf_number"] = emf_number
    if bom_vendor is not None:
        payload["bom_vendor"] = bom_vendor
    if bom_data is not None:
        payload["bom_data"] = bom_data
    if bom_file_s3_key is not None:
        payload["bom_file_s3_key"] = bom_file_s3_key
    if bom_filename is not None:
        payload["bom_filename"] = bom_filename
    return await warehouse_client.post("/api/procurement/orders", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Update Procurement Order",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def update_procurement_order(
    order_id: str,
    order_date: Optional[str] = None,
    bom_items: Optional[list[dict[str, Any]]] = None,
    total_amount: Optional[float] = None,
    status: Optional[ProcurementStatus] = None,
    emf_number: Optional[str] = None,
    received_bom: Optional[bool] = None,
    bom_vendor: Optional[str] = None,
    bom_data: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Update fields of an existing procurement order (requires procurement write permission)."""
    payload = {
        k: v
        for k, v in {
            "order_date": order_date,
            "bom_items": bom_items,
            "total_amount": total_amount,
            "status": status,
            "emf_number": emf_number,
            "received_bom": received_bom,
            "bom_vendor": bom_vendor,
            "bom_data": bom_data,
        }.items()
        if v is not None
    }
    return await warehouse_client.put(f"/api/procurement/orders/{order_id}", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Delete Procurement Order",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def delete_procurement_order(
    order_id: str,
    reason: Optional[str] = None,
) -> dict[str, Any]:
    """Delete a procurement order and its associated files (requires procurement write permission)."""
    return await warehouse_client.delete(
        f"/api/procurement/orders/{order_id}",
        params={"reason": reason},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Upload Procurement File",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def upload_procurement_file(
    order_id: str,
    file_base64: str,
    filename: str,
    content_type: str = "application/octet-stream",
) -> dict[str, Any]:
    """Upload a base64-encoded attachment (e.g. PDF, EMF, BOM, Excel) to a procurement order."""
    content = base64.b64decode(file_base64)
    return await warehouse_client.post(
        f"/api/procurement/orders/{order_id}/files",
        files={"file": (filename, content, content_type)},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Download Procurement File",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def download_procurement_file(order_id: str, file_id: str) -> dict[str, Any]:
    """Download a file attached to a procurement order, returned as base64 with metadata."""
    content, headers = await warehouse_client.get_bytes(
        f"/api/procurement/orders/{order_id}/files/{file_id}"
    )
    content_disposition = headers.get("content-disposition", "")
    filename = file_id
    if 'filename="' in content_disposition:
        filename = content_disposition.split('filename="', 1)[1].split('"', 1)[0]

    return {
        "file_id": file_id,
        "filename": filename,
        "content_type": headers.get("content-type", "application/octet-stream"),
        "size_bytes": len(content),
        "file_base64": base64.b64encode(content).decode("ascii"),
    }


@mcp.tool(
    annotations=ToolAnnotations(
        title="Delete Procurement File",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def delete_procurement_file(order_id: str, file_id: str) -> dict[str, Any]:
    """Delete an attachment from a procurement order."""
    return await warehouse_client.delete(
        f"/api/procurement/orders/{order_id}/files/{file_id}"
    )
