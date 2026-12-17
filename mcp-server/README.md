# Warehouse MCP Server

Model Context Protocol (MCP) server for the Warehouse Inventory & Procurement Management System.
Built with the official Python MCP SDK (`FastMCP`), designed for OpenShift deployments using **Streamable HTTP** (`/mcp`) with full RBAC forwarding, health probes, and Restricted SCC compliance.

## Features
- **82 MCP Tools** covering all backend endpoints:
  - Health & Authentication (`health_check`, `get_current_user`, `login`, `domain_login`, `change_password`)
  - Inventory Items (`list_items`, `get_stale_items`, `create_item`, `update_item_field`, `bulk_update_items`, `delete_item`, `bulk_delete_items`, `delete_all_items`, `fix_reserved_stock`)
  - Excel Import / Export (`import_items_excel`, `import_project_allocations_excel`, `export_items_excel`)
  - Cart / Equipment Requisition (`get_cart`, `add_item_to_cart`, `remove_item_from_cart`, `checkout_cart`, `clear_cart`)
  - Catalog (`get_catalog`)
  - Collections (`list_collections`, `get_collection`, `create_collection`, `update_collection`, `delete_collection`, `list_collection_items`, `export_collection_excel`, `add_item_to_collection`, `bulk_add_items_to_collection`, `update_collection_item`, `remove_item_from_collection`, `bulk_remove_items_from_collection`, `update_collection_permissions`, `remove_collection_permission`)
  - Procurement Orders & Files (`list_procurement_orders`, `get_procurement_summary`, `get_procurement_order`, `create_procurement_order`, `update_procurement_order`, `delete_procurement_order`, `upload_procurement_file`, `download_procurement_file`, `delete_procurement_file`)
  - BOM & BOM Templates (`scan_bom`, `save_bom_part`, `list_bom_parts`, `edit_bom_scan_items`, `list_bom_templates`, `get_bom_template`, `create_bom_template`, `update_bom_template`, `delete_bom_template`, `preview_bom_excel`, `validate_bom_template`)
  - BOM Analytics (`seed_bom_analytics`, `search_bom_parts`, `get_bom_part_trends`, `get_bom_aggregate_trends`, `get_bom_vendor_discounts`, `get_bom_vendor_spending`)
  - Global Search, User/Group Search & AI Retrain (`global_search`, `search_users`, `search_groups`, `retrain_ai_classifier`)
  - Analytics (`get_dashboard_stats`, `get_activity_stats`, `get_item_project_stats`)
  - Admin Users (`list_users`, `get_user`, `create_user`, `update_user`, `delete_user`, `get_user_stats`)
  - Admin Groups (`list_groups`, `get_group`, `create_group`, `update_group`, `delete_group`)
  - Audit Logs (`list_audit_logs`, `create_audit_log`, `get_user_audit_activity`)
- **6 MCP Resources**: `warehouse://dashboard`, `warehouse://items/stale`, `warehouse://procurement/open`, `warehouse://cart`, `warehouse://collections`, `warehouse://schema/fields`
- **3 MCP Prompts**: `inventory_audit_report`, `procurement_status_summary`, `catalog_deep_dive`
- **OpenShift Probes**: `/healthz` (liveness) and `/readyz` (readiness, checks backend `/health`)

## Build & Push Image

```bash
cd mcp-server
docker build -t registry.gitlab.com/username/project/warehouse-mcp:latest .
docker push registry.gitlab.com/username/project/warehouse-mcp:latest
```

*(With Podman: replace `docker` with `podman`.)*

## Deploy on OpenShift

### Option A: Standalone YAML / Kustomize (`openshift/mcp-server/`)
1. Update the image in `openshift/mcp-server/deployment.yaml`, the Route host in `openshift/mcp-server/route.yaml`, the backend Service URL in `openshift/mcp-server/configmap.yaml`, and credentials/API key in `openshift/mcp-server/secret.yaml`.
2. Apply to your OpenShift project:
   ```bash
   oc apply -k openshift/mcp-server/
   oc rollout status deployment/warehouse-mcp
   oc get route warehouse-mcp
   ```

### Option B: Existing Helm Chart (`helm/`)
Configure the `mcp:` section in `helm/values.yaml` and run:
```bash
helm upgrade --install warehouse ./helm
```

## Client Configuration Example (Streamable HTTP)

```json
{
  "mcpServers": {
    "warehouse": {
      "url": "https://warehouse-mcp.example.com/mcp",
      "headers": {
        "X-API-Key": "<MCP_API_KEY>",
        "X-Warehouse-Token": "<OPTIONAL_USER_JWT>"
      }
    }
  }
}
```
