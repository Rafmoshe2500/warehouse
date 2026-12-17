from typing import Any, Optional

from mcp.types import ToolAnnotations

from app.client import warehouse_client
from app.mcp_instance import mcp


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Current User Cart",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def get_cart() -> dict[str, Any]:
    """Return the current authenticated user's equipment requisition cart (עגלת משיכה)."""
    return await warehouse_client.get("/api/cart")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Add Item to Cart",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def add_item_to_cart(
    item_id: str,
    quantity: int = 1,
    target_site_override: Optional[str] = None,
) -> dict[str, Any]:
    """Add an inventory item to the current user's cart.

    For serial items, quantity is forced to 1 by the backend.

    Args:
        item_id: MongoDB ObjectId of the inventory item.
        quantity: Quantity to draw (>= 1, default 1).
        target_site_override: Optional override for the item's target site.
    """
    payload: dict[str, Any] = {"item_id": item_id, "quantity": quantity}
    if target_site_override is not None:
        payload["target_site_override"] = target_site_override
    return await warehouse_client.post("/api/cart/items", json=payload)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Remove Item from Cart",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def remove_item_from_cart(item_id: str) -> dict[str, Any]:
    """Remove a single inventory item (by item_id) from the current user's cart."""
    return await warehouse_client.delete(f"/api/cart/items/{item_id}")


@mcp.tool(
    annotations=ToolAnnotations(
        title="Checkout Cart (Equipment Requisition)",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
async def checkout_cart(target_site: str) -> dict[str, Any]:
    """Finalize the cart for equipment draw (משיכת ציוד).

    Generates the requisition email text, stamps serial items in inventory, and clears the cart.

    Args:
        target_site: Destination site name (min 1 character).
    """
    return await warehouse_client.post("/api/cart/checkout", json={"target_site": target_site})


@mcp.tool(
    annotations=ToolAnnotations(
        title="Clear Cart",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def clear_cart() -> dict[str, Any]:
    """Empty the current user's cart without checking out or generating email text."""
    return await warehouse_client.delete("/api/cart")
