from contextvars import ContextVar
from typing import Optional

# Holds the per-request JWT token forwarded from an incoming HTTP MCP request.
request_bearer_token: ContextVar[Optional[str]] = ContextVar(
    "request_bearer_token", default=None
)
