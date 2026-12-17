from mcp.server.mcpserver import MCPServer

from app.config import settings

mcp = MCPServer(
    name=settings.MCP_SERVER_NAME,
    title="Warehouse Management MCP Server",
    version="1.0.0",
    instructions=(
        "Warehouse Inventory & Procurement Management MCP Server. "
        "Provides tools, resources, and prompts for managing warehouse inventory items, "
        "Excel imports/exports, procurement orders and attachments, analytics, "
        "users, groups, and audit logs. "
        "Always confirm destructive actions and provide a clear reason where required."
    ),
)
