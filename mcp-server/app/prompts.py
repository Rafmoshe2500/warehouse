from app.mcp_instance import mcp


@mcp.prompt()
def inventory_audit_report(days: int = 30) -> str:
    """Generate a structured inventory health and audit summary."""
    return (
        f"Prepare a concise warehouse health report covering the last {days} days:\n"
        "1. Call `get_dashboard_stats` for overall stock KPIs.\n"
        f"2. Call `get_stale_items` with days={days} to identify items that haven't been updated.\n"
        f"3. Call `get_activity_stats` with days={min(days, 30)} for recent movement trends.\n"
        "4. If you have admin access, call `list_audit_logs` (page_size=20) to highlight notable recent changes.\n"
        "Summarize key risks, stale stock, and recommended follow-up actions."
    )


@mcp.prompt()
def procurement_status_summary() -> str:
    """Summarize all open procurement orders grouped by status."""
    return (
        "Produce an executive summary of open procurement orders:\n"
        "1. Call `list_procurement_orders` with `status_ne='received'`.\n"
        "2. Group orders by status (`waiting_emf`, `waiting_bom`, `ordered`).\n"
        "3. Highlight missing EMF/BOM flags, total financial amount per status, and oldest open orders."
    )


@mcp.prompt()
def catalog_deep_dive(catalog_number: str) -> str:
    """Inspect all inventory, project allocations, and procurement orders for a catalog number."""
    return (
        f"Perform a complete lookup for catalog number (מק\"ט) `{catalog_number}`:\n"
        f"1. Call `list_items` with `catalog_number='{catalog_number}'`.\n"
        f"2. Call `get_item_project_stats` with `catalog_number='{catalog_number}'`.\n"
        f"3. Call `list_procurement_orders` with `catalog_number='{catalog_number}'`.\n"
        "Present current stock by location, reserved project allocations, warranty expiry, and any open/past procurement orders."
    )
