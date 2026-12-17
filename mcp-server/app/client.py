import asyncio
import logging
from typing import Any, Optional, Tuple

import httpx

from app.config import settings
from app.context import request_bearer_token

logger = logging.getLogger(__name__)


class WarehouseAPIError(Exception):
    """Raised when the Warehouse backend API returns an error or is unreachable."""

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"Warehouse API error ({status_code}): {detail}")


class WarehouseClient:
    """Async HTTP client for the Warehouse FastAPI backend."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        timeout: Optional[float] = None,
        verify_ssl: Optional[bool] = None,
    ):
        self.base_url = (base_url or settings.WAREHOUSE_API_URL).rstrip("/")
        self.username = username if username is not None else settings.WAREHOUSE_USERNAME
        self.password = password if password is not None else settings.WAREHOUSE_PASSWORD
        self.timeout = timeout if timeout is not None else settings.HTTP_TIMEOUT
        self.verify_ssl = verify_ssl if verify_ssl is not None else settings.HTTP_VERIFY_SSL

        self._client: Optional[httpx.AsyncClient] = None
        self._service_token: Optional[str] = None
        self._auth_lock = asyncio.Lock()

    def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=httpx.Timeout(self.timeout),
                verify=self.verify_ssl,
                follow_redirects=True,
            )
        return self._client

    async def close(self) -> None:
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    def set_service_token(self, token: Optional[str]) -> None:
        """Store a fallback JWT token for service-account or stdio sessions."""
        self._service_token = token

    async def _login_service_account(self, force_refresh: bool = False) -> Optional[str]:
        if not self.username or not self.password:
            return self._service_token

        async with self._auth_lock:
            if self._service_token and not force_refresh:
                return self._service_token

            client = self._get_client()
            try:
                response = await client.post(
                    "/api/auth/login",
                    json={"username": self.username, "password": self.password},
                )
            except httpx.RequestError as exc:
                raise WarehouseAPIError(503, f"Unable to reach Warehouse backend: {exc}") from exc

            if response.status_code >= 400:
                detail = self._extract_error_detail(response)
                raise WarehouseAPIError(
                    response.status_code,
                    f"Service account login failed: {detail}",
                )

            data = response.json()
            token = data.get("access_token")
            if not token:
                raise WarehouseAPIError(500, "Backend login response did not include access_token")

            self._service_token = token
            logger.info("Authenticated MCP service account against Warehouse backend")
            return self._service_token

    async def _resolve_token(self) -> Tuple[Optional[str], bool]:
        """Return (token, used_service_account)."""
        forwarded = request_bearer_token.get()
        if forwarded:
            return forwarded, False

        if self._service_token:
            return self._service_token, True

        if self.username and self.password:
            token = await self._login_service_account()
            return token, True

        return None, False

    @staticmethod
    def _clean_params(params: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
        if not params:
            return None
        return {k: v for k, v in params.items() if v is not None}

    @staticmethod
    def _extract_error_detail(response: httpx.Response) -> str:
        try:
            body = response.json()
            if isinstance(body, dict):
                return str(body.get("detail") or body.get("message") or body)
            return str(body)
        except Exception:
            return response.text.strip() or response.reason_phrase or "Unknown error"

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[dict[str, Any]] = None,
        json: Optional[Any] = None,
        data: Optional[Any] = None,
        files: Optional[Any] = None,
        auth_required: bool = True,
        expect_bytes: bool = False,
    ) -> Any:
        client = self._get_client()
        cleaned_params = self._clean_params(params)

        token: Optional[str] = None
        used_service_account = False
        if auth_required:
            token, used_service_account = await self._resolve_token()
            if not token:
                raise WarehouseAPIError(
                    401,
                    "Not authenticated. Provide an Authorization Bearer token, "
                    "configure WAREHOUSE_USERNAME/WAREHOUSE_PASSWORD, or call the login tool.",
                )

        headers: dict[str, str] = {}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        try:
            response = await client.request(
                method=method,
                url=path,
                params=cleaned_params,
                json=json,
                data=data,
                files=files,
                headers=headers,
            )
        except httpx.RequestError as exc:
            raise WarehouseAPIError(503, f"Warehouse backend request failed: {exc}") from exc

        # Retry once if the cached service-account JWT expired
        if (
            response.status_code == 401
            and auth_required
            and used_service_account
            and self.username
            and self.password
        ):
            logger.info("Service-account token rejected with 401; refreshing token and retrying")
            new_token = await self._login_service_account(force_refresh=True)
            headers["Authorization"] = f"Bearer {new_token}"
            try:
                response = await client.request(
                    method=method,
                    url=path,
                    params=cleaned_params,
                    json=json,
                    data=data,
                    files=files,
                    headers=headers,
                )
            except httpx.RequestError as exc:
                raise WarehouseAPIError(503, f"Warehouse backend request failed: {exc}") from exc

        if response.status_code >= 400:
            raise WarehouseAPIError(response.status_code, self._extract_error_detail(response))

        if expect_bytes:
            return response.content, dict(response.headers)

        if response.status_code == 204 or not response.content:
            return {"status": "ok"}

        return response.json()

    async def get(
        self, path: str, *, params: Optional[dict[str, Any]] = None, auth_required: bool = True
    ) -> Any:
        return await self.request("GET", path, params=params, auth_required=auth_required)

    async def get_bytes(
        self, path: str, *, params: Optional[dict[str, Any]] = None, auth_required: bool = True
    ) -> Tuple[bytes, dict[str, str]]:
        return await self.request(
            "GET", path, params=params, auth_required=auth_required, expect_bytes=True
        )

    async def post(
        self,
        path: str,
        *,
        params: Optional[dict[str, Any]] = None,
        json: Optional[Any] = None,
        data: Optional[Any] = None,
        files: Optional[Any] = None,
        auth_required: bool = True,
    ) -> Any:
        return await self.request(
            "POST", path, params=params, json=json, data=data, files=files, auth_required=auth_required
        )

    async def put(
        self,
        path: str,
        *,
        params: Optional[dict[str, Any]] = None,
        json: Optional[Any] = None,
        auth_required: bool = True,
    ) -> Any:
        return await self.request(
            "PUT", path, params=params, json=json, auth_required=auth_required
        )

    async def patch(
        self,
        path: str,
        *,
        params: Optional[dict[str, Any]] = None,
        json: Optional[Any] = None,
        auth_required: bool = True,
    ) -> Any:
        return await self.request(
            "PATCH", path, params=params, json=json, auth_required=auth_required
        )

    async def delete(
        self,
        path: str,
        *,
        params: Optional[dict[str, Any]] = None,
        json: Optional[Any] = None,
        auth_required: bool = True,
    ) -> Any:
        return await self.request(
            "DELETE", path, params=params, json=json, auth_required=auth_required
        )

    async def health_check(self) -> dict[str, Any]:
        return await self.get("/health", auth_required=False)


warehouse_client = WarehouseClient()
