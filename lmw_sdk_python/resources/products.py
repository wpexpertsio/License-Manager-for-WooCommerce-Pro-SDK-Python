from typing import Any, Dict
from urllib.parse import quote

from ..http_client import HttpClient


class Products:
    def __init__(self, http: HttpClient) -> None:
        self.http = http

    def ping(self, data: Dict[str, Any]) -> Any:
        return self.http.post("products/ping", data)

    def update(self, license_key: str) -> Any:
        return self.http.get(f"products/update/{quote(str(license_key), safe='')}")

    def download_url(self, license_key: str) -> str:
        return self.http.build_url(f"products/download/latest/{quote(str(license_key), safe='')}")
