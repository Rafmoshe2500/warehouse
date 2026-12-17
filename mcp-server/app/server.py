import logging
import secrets
from typing import Any, Callable

import uvicorn
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.client import WarehouseAPIError, warehouse_client
from app.config import settings
from app.context import request_bearer_token
from app.mcp_instance import mcp

# Import modules so all tools, resources, and prompts register on `mcp`
import app.prompts  # noqa: F401
import app.resources  # noqa: F401
import app.tools  # noqa: F401

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

PUBLIC_HEALTH_PATHS = {"/healthz", "/readyz"}


@mcp.custom_route("/healthz", methods=["GET"])
async def healthz(request: Request) -> JSONResponse:
    """Liveness probe endpoint for OpenShift / Kubernetes."""
    return JSONResponse(
        status_code=200,
        content={
            "status": "ok",
            "service": settings.MCP_SERVER_NAME,
            "transport": settings.MCP_TRANSPORT,
        },
    )


@mcp.custom_route("/readyz", methods=["GET"])
async def readyz(request: Request) -> JSONResponse:
    """Readiness probe endpoint verifying connectivity to the Warehouse backend."""
    try:
        backend_health = await warehouse_client.health_check()
        is_healthy = backend_health.get("status") == "healthy"
        return JSONResponse(
            status_code=200 if is_healthy else 503,
            content={
                "status": "ready" if is_healthy else "degraded",
                "backend": backend_health,
            },
        )
    except WarehouseAPIError as exc:
        return JSONResponse(
            status_code=503,
            content={
                "status": "not_ready",
                "error": exc.detail,
            },
        )


class AuthForwardingMiddleware:
    """Pure ASGI middleware that enforces optional MCP_API_KEY and forwards JWT tokens."""

    def __init__(self, app: Callable[..., Any]):
        self.app = app

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        if path in PUBLIC_HEALTH_PATHS:
            await self.app(scope, receive, send)
            return

        headers = {
            k.decode("latin-1").lower(): v.decode("latin-1")
            for k, v in scope.get("headers", [])
        }

        auth_header = headers.get("authorization", "")
        bearer_value = (
            auth_header[7:].strip() if auth_header.lower().startswith("bearer ") else None
        )
        api_key_header = headers.get("x-api-key")
        warehouse_token_header = headers.get("x-warehouse-token")

        if settings.MCP_API_KEY:
            expected = settings.MCP_API_KEY
            provided_key = api_key_header or bearer_value
            if not provided_key or not secrets.compare_digest(provided_key, expected):
                response = JSONResponse(
                    status_code=401,
                    content={"detail": "Invalid or missing MCP API key"},
                )
                await response(scope, receive, send)
                return

        # Determine which JWT (if any) to forward to the Warehouse backend
        forwarded_jwt = warehouse_token_header
        if not forwarded_jwt and bearer_value:
            if not settings.MCP_API_KEY or not secrets.compare_digest(
                bearer_value, settings.MCP_API_KEY
            ):
                forwarded_jwt = bearer_value

        token_ctx = request_bearer_token.set(forwarded_jwt)
        try:
            await self.app(scope, receive, send)
        finally:
            request_bearer_token.reset(token_ctx)


def create_http_app():
    """Build the Starlette ASGI app wrapped with auth forwarding middleware."""
    if settings.MCP_TRANSPORT == "sse":
        base_app = mcp.sse_app(host=settings.MCP_HOST)
    else:
        base_app = mcp.streamable_http_app(
            stateless_http=settings.MCP_STATELESS_HTTP,
            host=settings.MCP_HOST,
        )
    return AuthForwardingMiddleware(base_app)


def main() -> None:
    """Run the Warehouse MCP server using the configured transport."""
    if settings.MCP_TRANSPORT == "stdio":
        logger.info("Starting %s in stdio mode", settings.MCP_SERVER_NAME)
        mcp.run(transport="stdio")
        return

    logger.info(
        "Starting %s on %s:%s (transport=%s, backend=%s)",
        settings.MCP_SERVER_NAME,
        settings.MCP_HOST,
        settings.MCP_PORT,
        settings.MCP_TRANSPORT,
        settings.WAREHOUSE_API_URL,
    )
    app = create_http_app()
    uvicorn.run(
        app,
        host=settings.MCP_HOST,
        port=settings.MCP_PORT,
        log_level=settings.LOG_LEVEL.lower(),
        proxy_headers=True,
        forwarded_allow_ips="*",
    )


if __name__ == "__main__":
    main()
