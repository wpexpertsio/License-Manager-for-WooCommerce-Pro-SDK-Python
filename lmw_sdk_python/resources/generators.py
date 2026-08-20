from typing import Any, Dict, Optional, Union

from ..http_client import HttpClient


class Generators:
    def __init__(self, http: HttpClient) -> None:
        self.http = http

    def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self.http.get("generators", params or {})

    def get(self, generator_id: Union[str, int]) -> Any:
        return self.http.get(f"generators/{generator_id}")

    def create(self, data: Dict[str, Any]) -> Any:
        return self.http.post("generators", data)

    def update(self, generator_id: Union[str, int], data: Dict[str, Any]) -> Any:
        return self.http.put(f"generators/{generator_id}", data)

    def delete(self, generator_id: Union[str, int]) -> Any:
        return self.http.delete(f"generators/{generator_id}")

    def generate(self, generator_id: Union[str, int], data: Dict[str, Any]) -> Any:
        return self.http.post(f"generators/{generator_id}/generate", data)
