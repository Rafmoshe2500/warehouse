import pytest
from starlette.testclient import TestClient

from app.mcp_instance import mcp
from app.server import create_http_app
from app.tools.items import delete_all_items


@pytest.mark.asyncio
async def test_all_expected_tools_are_registered():
    tools = await mcp.list_tools()
    tool_names = {t.name for t in tools}

    expected_tools = {
        # Auth & health
        "health_check",
        "get_current_user",
        "login",
        "domain_login",
        "change_password",
        # Items
        "list_items",
        "get_stale_items",
        "create_item",
        "update_item_field",
        "bulk_update_items",
        "delete_item",
        "bulk_delete_items",
        "delete_all_items",
        "fix_reserved_stock",
        # Excel
        "import_items_excel",
        "import_project_allocations_excel",
        "export_items_excel",
        # Cart
        "get_cart",
        "add_item_to_cart",
        "remove_item_from_cart",
        "checkout_cart",
        "clear_cart",
        # Catalog
        "get_catalog",
        # Collections
        "list_collections",
        "get_collection",
        "create_collection",
        "update_collection",
        "delete_collection",
        "list_collection_items",
        "export_collection_excel",
        "add_item_to_collection",
        "bulk_add_items_to_collection",
        "update_collection_item",
        "remove_item_from_collection",
        "bulk_remove_items_from_collection",
        "update_collection_permissions",
        "remove_collection_permission",
        # Procurement
        "list_procurement_orders",
        "get_procurement_summary",
        "get_procurement_order",
        "create_procurement_order",
        "update_procurement_order",
        "delete_procurement_order",
        "upload_procurement_file",
        "download_procurement_file",
        "delete_procurement_file",
        # BOM & BOM Templates
        "scan_bom",
        "save_bom_part",
        "list_bom_parts",
        "edit_bom_scan_items",
        "list_bom_templates",
        "get_bom_template",
        "create_bom_template",
        "update_bom_template",
        "delete_bom_template",
        "preview_bom_excel",
        "validate_bom_template",
        # BOM Analytics
        "seed_bom_analytics",
        "search_bom_parts",
        "get_bom_part_trends",
        "get_bom_aggregate_trends",
        "get_bom_vendor_discounts",
        "get_bom_vendor_spending",
        # Search & AI
        "global_search",
        "search_users",
        "search_groups",
        "retrain_ai_classifier",
        # Analytics
        "get_dashboard_stats",
        "get_activity_stats",
        "get_item_project_stats",
        # Admin users
        "list_users",
        "get_user",
        "create_user",
        "update_user",
        "delete_user",
        "get_user_stats",
        # Admin groups
        "list_groups",
        "get_group",
        "create_group",
        "update_group",
        "delete_group",
        # Audit
        "list_audit_logs",
        "create_audit_log",
        "get_user_audit_activity",
    }

    missing = expected_tools - tool_names
    assert not missing, f"Missing MCP tools: {missing}"


@pytest.mark.asyncio
async def test_resources_and_prompts_registered():
    resources = await mcp.list_resources()
    resource_uris = {str(r.uri) for r in resources}
    assert {
        "warehouse://dashboard",
        "warehouse://items/stale",
        "warehouse://procurement/open",
        "warehouse://cart",
        "warehouse://collections",
        "warehouse://schema/fields",
    } <= resource_uris

    prompts = await mcp.list_prompts()
    prompt_names = {p.name for p in prompts}
    assert {"inventory_audit_report", "procurement_status_summary", "catalog_deep_dive"} <= prompt_names


@pytest.mark.asyncio
async def test_delete_all_items_requires_explicit_confirmation():
    result = await delete_all_items(reason="cleanup test", confirm=False)
    assert result["error"] == "Confirmation required"


def test_healthz_endpoint_returns_ok():
    app = create_http_app()
    with TestClient(app) as client:
        response = client.get("/healthz")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
