from typing import Any, Dict, Optional

import requests

from .exceptions import LicenseManagerException


class LicenseManagerPublicClient:
    """Client for lmfwc/v1/public/* (no WooCommerce consumer credentials)."""

    V1_NAMESPACE = "lmfwc/v1"

    def __init__(self, store_url: str, timeout: int = 30) -> None:
        if not store_url:
            raise ValueError("LicenseManagerPublicClient: store_url is required.")
        self.store_url = store_url.rstrip("/")
        self.timeout = timeout

    def activate(self, body: Dict[str, Any]) -> Any:
        return self._post("public/activate", body)

    def reactivate(self, body: Dict[str, Any]) -> Any:
        return self._post("public/reactivate", body)

    def deactivate(self, body: Dict[str, Any]) -> Any:
        return self._post("public/deactivate", body)

    def validate(self, body: Dict[str, Any]) -> Any:
        return self._post("public/validate", body)

    def installed(self, body: Dict[str, Any]) -> Any:
        return self._post("public/installed", body)

    def build_url(self, path: str) -> str:
        path = path.lstrip("/")
        return f"{self.store_url}/wp-json/{self.V1_NAMESPACE}/{path}"

    def _post(self, path: str, body: Dict[str, Any]) -> Any:
        url = self.build_url(path)
        try:
            response = requests.post(
                url,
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
