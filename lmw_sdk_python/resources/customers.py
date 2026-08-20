from typing import Any, Union

from ..http_client import HttpClient


class Customers:
    def __init__(self, http: HttpClient) -> None:
        self.http = http

    def get_licenses(self, customer_id: Union[str, int]) -> Any:
        customer_int = int(customer_id)
        return self.http.get(f"customers/{customer_int}/licenses")
