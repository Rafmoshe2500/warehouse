from typing import Any, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp


@mcp.tool(
    annotations=ToolAnnotations(
        title="List Inventory Items",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def list_items(
    search: Optional[str] = None,
    catalog_number: Optional[str] = None,
    serial: Optional[str] = None,
    manufacturer: Optional[str] = None,
    description: Optional[str] = None,
    location: Optional[str] = None,
    current_stock: Optional[str] = None,
    warranty_expiry: Optional[str] = None,
    purpose: Optional[str] = None,
    target_site: Optional[str] = None,
    project_allocations: Optional[str] = None,
    notes: Optional[str] = None,
    sort_by: Optional[str] = None,
    sort_order: str = "asc",
    page: int = 1,
    limit: int = 30,
) -> dict[str, Any]:
    """Search, filter, sort, and paginate warehouse inventory items.

    Args:
        search: Free-text search across item fields.
        catalog_number: Filter by catalog number (מק"ט).
        serial: Filter by serial number (סריאלי).
        manufacturer: Filter by manufacturer (מספר יצרן | שם יצרן).
        description: Filter by item description (תאור פריט).
        location: Filter by warehouse location (מיקום).
        current_stock: Filter by current stock value (מלאי קיים).
        warranty_expiry: Filter by warranty expiry (תוקף אחריות).
        purpose: Filter by purpose (יעוד).
        target_site: Filter by target site (אתר יעד).
        project_allocations: Filter by project allocation (שריון עבור).
        notes: Filter by notes (הערות).
        sort_by: Field name to sort by.
        sort_order: Sort direction ("asc" or "desc").
        page: Page number (1-indexed).
        limit: Number of items per page (default 30).
    """
    return await warehouse_client.get(
        "/api/items",
        params={
            "search": search,
            "catalog_number": catalog_number,
            "serial": serial,
            "manufacturer": manufacturer,
            "description": description,
            "location": location,
            "current_stock": current_stock,
            "warranty_expiry": warranty_expiry,
            "purpose": purpose,
            "target_site": target_site,
            "project_allocations": project_allocations,
            "notes": notes,
            "sort_by": sort_by,
            "sort_order": sort_order,
            "page": page,
            "limit": limit,
        },
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Stale Inventory Items",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_stale_items(
    days: int = 30,
    page: int = 1,
    limit: int = 30,
) -> dict[str, Any]:
    """List inventory items that have not been updated for at least the given number of days.

    Args:
        days: Minimum days since last update (default 30, >= 1).
        page: Page number (default 1).
        limit: Items per page (1..1000, default 30).
    """
    return await warehouse_client.get(
        "/api/items/stale",
        params={"days": days, "page": page, "limit": limit},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Create Inventory Item",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def create_item(
    catalog_number: Optional[str] = None,
    description: Optional[str] = None,
    manufacturer: Optional[str] = None,
    location: Optional[str] = None,
    serial: Optional[str] = None,
    current_stock: Optional[str] = None,
    warranty_expiry: Optional[str] = None,
    reserved_stock: Optional[str] = None,
    project_allocations: Optional[dict[str, Any]] = None,
    purpose: Optional[str] = None,
    target_site: Optional[str] = None,
    notes: Optional[str] = None,
    undo_log_id: Optional[str] = None,
    is_undo: bool = False,
) -> dict[str, Any]:
    """Create a new inventory item in the warehouse.

    Args:
        catalog_number: Catalog number (מק"ט).
        description: Item description (תאור פריט).
        manufacturer: Manufacturer name/number (מספר יצרן | שם יצרן).
        location: Storage location (מיקום).
        serial: Serial number (סריאלי).
        current_stock: Current stock quantity as string (מלאי קיים).
        warranty_expiry: Warranty expiration date/text (תוקף אחריות).
        reserved_stock: Reserved stock display string (מלאי משורין).
        project_allocations: Structured map of project name -> allocated quantity (שריון עבור).
        purpose: Intended purpose (יעוד).
        target_site: Destination/target site (אתר יעד).
        notes: Additional notes (הערות).
        undo_log_id: Optional audit log ID when recreating as part of an undo operation.
        is_undo: Set True if this creation is an undo action.
    """
    payload = {
        "catalog_number": catalog_number,
        "description": description,
        "manufacturer": manufacturer,
        "location": location,
        "serial": serial,
        "current_stock": current_stock,
        "warranty_expiry": warranty_expiry,
        "reserved_stock": reserved_stock,
        "project_allocations": project_allocations or {},
        "purpose": purpose,
        "target_site": target_site,
        "notes": notes,
    }
    return await warehouse_client.post(
        "/api/items",
        params={"undo_log_id": undo_log_id, "is_undo": is_undo},
        json=payload,
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Update Inventory Item Field",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def update_item_field(
    item_id: str,
    field: str,
    value: str,
    undo_log_id: Optional[str] = None,
    is_undo: bool = False,
) -> dict[str, Any]:
    """Update a single field on an existing inventory item.

    Args:
        item_id: MongoDB ObjectId of the inventory item.
        field: Field name to update (e.g. 'מיקום', 'מלאי קיים', 'הערות', 'יעוד', 'אתר יעד', or English field name).
        value: New value for the field as a string.
        undo_log_id: Optional audit log ID when updating as part of an undo.
        is_undo: Set True if this update is an undo action.
    """
    return await warehouse_client.patch(
        f"/api/items/{item_id}",
        params={"undo_log_id": undo_log_id, "is_undo": is_undo},
        json={"field": field, "value": value},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Bulk Update Inventory Items",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def bulk_update_items(
    ids: list[str],
    notes: Optional[str] = None,
    purpose: Optional[str] = None,
    target_site: Optional[str] = None,
    field: Optional[str] = None,
    value: Optional[str] = None,
) -> dict[str, Any]:
    """Update multiple inventory items at once.

    Args:
        ids: List of item IDs to update.
        notes: Optional notes value to apply to all specified items.
        purpose: Optional purpose value to apply to all specified items.
        target_site: Optional target site value to apply to all specified items.
        field: Optional generic field name (legacy mode).
        value: Optional generic field value (used with field).
    """
    payload: dict[str, Any] = {"ids": ids}
    if notes is not None:
        payload["notes"] = notes
    if purpose is not None:
        payload["purpose"] = purpose
    if target_site is not None:
        payload["target_site"] = target_site
    if field is not None:
        payload["field"] = field
    if value is not None:
        payload["value"] = value

    return await warehouse_client.post("/api/items/bulk-update", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Delete Inventory Item",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def delete_item(item_id: str, reason: str) -> dict[str, Any]:
    """Delete a single inventory item (requires a reason of at least 3 characters).

    Args:
        item_id: MongoDB ObjectId of the item to delete.
        reason: Mandatory explanation for deletion (min 3 characters), recorded in the audit log.
    """
    return await warehouse_client.delete(
        f"/api/items/{item_id}",
        json={"reason": reason},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Bulk Delete Inventory Items",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def bulk_delete_items(ids: list[str], reason: str) -> dict[str, Any]:
    """Delete multiple inventory items at once.

    Args:
        ids: Non-empty list of item IDs to delete.
        reason: Mandatory explanation for deletion (min 3 characters).
    """
    return await warehouse_client.post(
        "/api/items/bulk-delete",
        json={"ids": ids, "reason": reason},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Delete All Inventory Items (Admin)",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def delete_all_items(reason: str, confirm: bool = False) -> dict[str, Any]:
    """Permanently delete ALL inventory items from the database (Admin/SuperAdmin only).

    Args:
        reason: Mandatory explanation for wiping inventory (min 3 characters).
        confirm: Must be explicitly set to True to execute this destructive action.
    """
    if not confirm:
        return {
            "error": "Confirmation required",
            "message": "Set confirm=True to confirm deleting ALL inventory items.",
        }
    return await warehouse_client.post(
        "/api/items/delete-all",
        json={"reason": reason, "delete_all": True},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Fix Reserved Stock (Admin Migration)",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def fix_reserved_stock() -> dict[str, Any]:
    """Run the admin migration tool to recalculate/fix the reserved_stock string for all items."""
    return await warehouse_client.post("/api/items/fix-reserved-stock")
