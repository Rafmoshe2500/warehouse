import base64
from typing import Any, Literal, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp

EXCEL_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@mcp.tool(
    annotations=ToolAnnotations(
        title="List Collections",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def list_collections() -> list[dict[str, Any]]:
    """List all custom collections visible to the current user."""
    return await warehouse_client.get("/api/collections/")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Collection",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_collection(collection_id: str) -> dict[str, Any]:
    """Get metadata, permissions, and custom field definitions for a collection."""
    return await warehouse_client.get(f"/api/collections/{collection_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Create Collection",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def create_collection(
    name: str,
    description: Optional[str] = None,
    group_ids: Optional[list[str]] = None,
    custom_fields: Optional[list[dict[str, Any]]] = None,
) -> dict[str, Any]:
    """Create a new custom inventory collection.

    Args:
        name: Collection name.
        description: Optional description.
        group_ids: Optional list of group IDs.
        custom_fields: Optional list of custom field definitions ({key, label, type, options?, required?, default?}).
    """
    return await warehouse_client.post(
        "/api/collections/",
        json={
            "name": name,
            "description": description,
            "group_ids": group_ids or [],
            "custom_fields": custom_fields or [],
        },
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Update Collection",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def update_collection(
    collection_id: str,
    name: Optional[str] = None,
    description: Optional[str] = None,
    group_ids: Optional[list[str]] = None,
    custom_fields: Optional[list[dict[str, Any]]] = None,
) -> dict[str, Any]:
    """Update a collection's name, description, groups, or custom fields (Owner/RW)."""
    payload = {
        k: v
        for k, v in {
            "name": name,
            "description": description,
            "group_ids": group_ids,
            "custom_fields": custom_fields,
        }.items()
        if v is not None
    }
    return await warehouse_client.put(f"/api/collections/{collection_id}", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Delete Collection",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def delete_collection(collection_id: str) -> dict[str, Any]:
    """Delete a collection permanently (Owner/Admin only)."""
    return await warehouse_client.delete(f"/api/collections/{collection_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        title="List Collection Items",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def list_collection_items(collection_id: str) -> list[dict[str, Any]]:
    """List all inventory items assigned to a collection along with their custom field values."""
    return await warehouse_client.get(f"/api/collections/{collection_id}/items")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Export Collection to Excel",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def export_collection_excel(collection_id: str) -> dict[str, Any]:
    """Export all items in a collection to an Excel (.xlsx) file returned as base64."""
    content, headers = await warehouse_client.get_bytes(f"/api/collections/{collection_id}/export")
    return {
        "filename": f"collection_{collection_id}_export.xlsx",
        "content_type": headers.get("content-type", EXCEL_MIME),
        "size_bytes": len(content),
        "file_base64": base64.b64encode(content).decode("ascii"),
    }


@mcp.tool(
    annotations=ToolAnnotations(
        title="Add Item to Collection",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def add_item_to_collection(
    collection_id: str,
    item_id: str,
    custom_values: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Assign a single inventory item to a collection with optional custom field values."""
    return await warehouse_client.post(
        f"/api/collections/{collection_id}/items",
        json={"item_id": item_id, "custom_values": custom_values or {}},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Bulk Add Items to Collection",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def bulk_add_items_to_collection(
    collection_id: str,
    item_ids: list[str],
    custom_values: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Assign multiple inventory items to a collection at once."""
    return await warehouse_client.post(
        f"/api/collections/{collection_id}/items/bulk",
        json={"item_ids": item_ids, "custom_values": custom_values or {}},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Update Collection Item Custom Values",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def update_collection_item(
    collection_id: str,
    item_id: str,
    custom_values: dict[str, Any],
) -> dict[str, Any]:
    """Update custom field values for an item within a collection."""
    return await warehouse_client.put(
        f"/api/collections/{collection_id}/items/{item_id}",
        json={"custom_values": custom_values},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Remove Item from Collection",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def remove_item_from_collection(collection_id: str, item_id: str) -> dict[str, Any]:
    """Remove a single item from a collection."""
    return await warehouse_client.delete(f"/api/collections/{collection_id}/items/{item_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Bulk Remove Items from Collection",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def bulk_remove_items_from_collection(
    collection_id: str,
    item_ids: list[str],
) -> dict[str, Any]:
    """Remove multiple items from a collection at once."""
    return await warehouse_client.post(
        f"/api/collections/{collection_id}/items/bulk-delete",
        json={"item_ids": item_ids},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Update Collection Permissions",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def update_collection_permissions(
    collection_id: str,
    target_type: Literal["user", "group"],
    target_id: str,
    level: Literal["owner", "rw", "ro"],
) -> dict[str, Any]:
    """Grant or update a user/group permission on a collection."""
    return await warehouse_client.post(
        f"/api/collections/{collection_id}/permissions",
        json={"type": target_type, "id": target_id, "level": level},
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Remove Collection Permission",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def remove_collection_permission(collection_id: str, target_id: str) -> dict[str, Any]:
    """Revoke a user or group's permission on a collection."""
    return await warehouse_client.delete(
        f"/api/collections/{collection_id}/permissions/{target_id}"
    )
