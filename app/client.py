from typing import Any

import httpx


class ItemsClient:
    def __init__(self, base_url: str, timeout: float = 5.0) -> None:
        self._client = httpx.Client(base_url=base_url, timeout=timeout)

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        try:
            response = self._client.request(method, path, **kwargs)
            response.raise_for_status()
            if response.status_code == 204:
                return None
            return response.json()
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(f"HTTP error: {exc.response.status_code}") from exc
        except httpx.RequestError as exc:
            raise RuntimeError("Network error: service is unavailable") from exc

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/items", json=payload)

    def get(self, item_id: int) -> dict[str, Any]:
        return self._request("GET", f"/items/{item_id}")

    def list(self, limit: int = 10, offset: int = 0) -> list[dict[str, Any]]:
        return self._request("GET", "/items", params={"limit": limit, "offset": offset})

    def search(self, query: str) -> list[dict[str, Any]]:
        return self._request("GET", "/items/search", params={"q": query})

    def update(self, item_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/items/{item_id}", json=payload)

    def delete(self, item_id: int) -> None:
        self._request("DELETE", f"/items/{item_id}")

    def close(self) -> None:
        self._client.close()
