from typing import Any, Dict, Optional
from urllib.parse import quote

from ..http_client import HttpClient


class Licenses:
    def __init__(self, http: HttpClient) -> None:
        self.http = http

    def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self.http.get("licenses", params or {})

    def get(self, license_key: str) -> Any:
        return self.http.get(f"licenses/{quote(str(license_key), safe='')}")

    def create(self, data: Dict[str, Any]) -> Any:
        return self.http.post("licenses", data)

    def update(self, license_key: str, data: Dict[str, Any]) -> Any:
        return self.http.put(f"licenses/{quote(str(license_key), safe='')}", data)

    def delete(self, license_key: str) -> Any:
        return self.http.delete(f"licenses/{quote(str(license_key), safe='')}")

    def activate(self, license_key: str, params: Optional[Dict[str, Any]] = None) -> Any:
        return self.http.get(f"licenses/activate/{quote(str(license_key), safe='')}", params or {})

    def deactivate(self, license_key: str, params: Optional[Dict[str, Any]] = None) -> Any:
        return self.http.get(f"licenses/deactivate/{quote(str(license_key), safe='')}", params or {})

    def reactivate(self, license_key: str, params: Optional[Dict[str, Any]] = None) -> Any:
        return self.http.get(f"licenses/activate/{quote(str(license_key), safe='')}", params or {})

    def validate(self, license_key: str) -> Any:
        return self.http.get(f"licenses/validate/{quote(str(license_key), safe='')}")
