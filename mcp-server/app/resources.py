import json

from app.client import warehouse_client
from app.mcp_instance import mcp

SCHEMA_REFERENCE = {
    "inventory_fields": {
        "catalog_number": 'מק"ט',
        "description": "תאור פריט",
        "manufacturer": "מספר יצרן | שם יצרן",
        "location": "מיקום",
        "serial": "סריאלי",
        "current_stock": "מלאי קיים",
        "warranty_expiry": "תוקף אחריות",
        "reserved_stock": "מלאי משורין",
        "project_allocations": "שריון עבור",
        "purpose": "יעוד",
        "target_site": "אתר יעד",
        "notes": "הערות",
    },
    "procurement_statuses": {
        "waiting_bom_emf": "ממתין לקבלת BOM ו-EMF",
        "waiting_shipment": "ממתין לשילוח",
        "shipped": "נשלח",
        "received": "התקבל",
        "waiting_bom": "[legacy] מחכה ל-BOM",
        "waiting_emf": "[legacy] מחכה ל-EMF",
        "waiting_order": "[legacy] מחכה להזמנה",
        "ordered": "[legacy] רכש יצא",
    },
    "user_roles": ["user", "admin", "superadmin"],
    "user_types": ["local", "ad"],
}


@mcp.resource("warehouse://dashboard", mime_type="application/json")
async def dashboard_resource() -> str:
    """Live warehouse dashboard KPIs and summary statistics."""
    data = await warehouse_client.get("/api/analytics/dashboard")
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.resource("warehouse://items/stale", mime_type="application/json")
async def stale_items_resource() -> str:
    """Inventory items that have not been updated in the last 30 days."""
    data = await warehouse_client.get(
        "/api/items/stale", params={"days": 30, "page": 1, "limit": 50}
    )
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.resource("warehouse://procurement/open", mime_type="application/json")
async def open_procurement_orders_resource() -> str:
    """All currently open (non-received) procurement orders."""
    data = await warehouse_client.get(
        "/api/procurement/orders",
        params={"page": 1, "page_size": 50, "status_ne": "received"},
    )
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.resource("warehouse://cart", mime_type="application/json")
async def cart_resource() -> str:
    """Current user's equipment requisition cart."""
    data = await warehouse_client.get("/api/cart")
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.resource("warehouse://collections", mime_type="application/json")
async def collections_resource() -> str:
    """All custom collections visible to the current user."""
    data = await warehouse_client.get("/api/collections/")
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.resource("warehouse://schema/fields", mime_type="application/json")
async def schema_fields_resource() -> str:
    """Reference mapping of Warehouse inventory fields (English <-> Hebrew), procurement statuses, and roles."""
    return json.dumps(SCHEMA_REFERENCE, ensure_ascii=False, indent=2)
