from typing import Any, Dict, Optional, Union
from urllib.parse import quote

from ..http_client import HttpClient


class Applications:
    def __init__(self, http: HttpClient) -> None:
        self.http = http

    def get(
        self,
        application_id: Union[str, int],
        params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        application_int = int(application_id)
        return self.http.get(f"application/{application_int}", params or {})

    def download_url(self, application_id: Union[str, int], access_token: str) -> str:
        token = quote(str(access_token), safe="")
        return self.http.build_url(f"application/download/{token}")
