from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .exceptions import LicenseManagerException


class HttpClient:
    def __init__(
        self,
        store_url: str,
        consumer_key: str,
        consumer_secret: str,
        api_namespace: str = "lmfwc/v2",
        timeout: int = 30,
    ) -> None:
        self.store_url = store_url.rstrip("/")
        self.consumer_key = consumer_key
        self.consumer_secret = consumer_secret
        self.api_namespace = api_namespace.strip("/")
        self.timeout = timeout

    def build_url(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> str:
        endpoint_path = endpoint.lstrip("/")
        url = f"{self.store_url}/wp-json/{self.api_namespace}/{endpoint_path}"

        query: Dict[str, Any] = {
            "consumer_key": self.consumer_key,
            "consumer_secret": self.consumer_secret,
        }
        if params:
            for key, value in params.items():
                if value is None:
                    continue
                query[key] = value

        return f"{url}?{urlencode(query)}"

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._request("GET", endpoint, params=params)

    def post(self, endpoint: str, body: Optional[Dict[str, Any]] = None) -> Any:
        return self._request("POST", endpoint, body=body or {})

    def put(self, endpoint: str, body: Optional[Dict[str, Any]] = None) -> Any:
        return self._request("PUT", endpoint, body=body or {})

    def delete(self, endpoint: str) -> Any:
        return self._request("DELETE", endpoint)

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        body: Optional[Dict[str, Any]] = None,
    ) -> Any:
        url = self.build_url(endpoint, params)
        try:
            response = requests.request(
                method=method,
                url=url,
                json=body,
                timeout=self.timeout,
                headers={"Accept": "application/json", "Content-Type": "application/json"},
            )
        except requests.RequestException as exc:
            raise LicenseManagerException(str(exc), code="request_error") from exc

        return self._handle_response(response)

    def _handle_response(self, response: requests.Response) -> Any:
        status_code = response.status_code
        try:
            decoded = response.json()
        except ValueError as exc:
            preview = response.text[:100]
            raise LicenseManagerException(
                f"Invalid response from API (Status {status_code}). Expected JSON, received: {preview}",
                code="invalid_json",
                status_code=status_code,
            ) from exc

        if status_code < 200 or status_code >= 300:
            code = decoded.get("code", "http_error") if isinstance(decoded, dict) else "http_error"
            message = decoded.get("message", "Unknown HTTP error.") if isinstance(decoded, dict) else "Unknown HTTP error."
            raise LicenseManagerException(
                f"API request failed with HTTP {status_code}.",
                code=code,
                api_message=message,
                response_data=decoded,
                status_code=status_code,
            )

        if isinstance(decoded, dict) and decoded.get("success") is False:
            data = decoded.get("data", {})
            code = data.get("code", "api_error") if isinstance(data, dict) else "api_error"
            message = data.get("message", "Unknown API error.") if isinstance(data, dict) else "Unknown API error."
            raise LicenseManagerException(
                "API returned success=false.",
                code=code,
                api_message=message,
                response_data=decoded,
                status_code=status_code,
            )

        if isinstance(decoded, dict) and "data" in decoded:
            return decoded["data"]
        return decoded
