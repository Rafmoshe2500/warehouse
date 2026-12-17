from typing import Literal, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration for the Warehouse MCP Server."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Warehouse FastAPI backend connection
    WAREHOUSE_API_URL: str = "http://warehouse-backend:8000"
    WAREHOUSE_USERNAME: Optional[str] = None
    WAREHOUSE_PASSWORD: Optional[str] = None

    # Optional API key to protect the MCP endpoint itself
    MCP_API_KEY: Optional[str] = None

    # MCP Server transport & network settings
    MCP_SERVER_NAME: str = "warehouse-mcp"
    MCP_TRANSPORT: Literal["streamable-http", "sse", "stdio"] = "streamable-http"
    MCP_HOST: str = "0.0.0.0"
    MCP_PORT: int = 8080
    MCP_STATELESS_HTTP: bool = True

    # HTTP Client settings
    HTTP_TIMEOUT: float = 30.0
    HTTP_VERIFY_SSL: bool = True

    # Logging
    LOG_LEVEL: str = "INFO"


settings = Settings()
