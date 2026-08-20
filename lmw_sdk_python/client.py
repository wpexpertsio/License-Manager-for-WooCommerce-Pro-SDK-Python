from .http_client import HttpClient
from .resources.applications import Applications
from .resources.customers import Customers
from .resources.generators import Generators
from .resources.licenses import Licenses
from .resources.products import Products


class LicenseManagerClient:
    VERSION = "1.0.0"
    API_NAMESPACE = "lmfwc/v2"

    def __init__(
        self,
        store_url: str,
        consumer_key: str,
        consumer_secret: str,
        api_namespace: str = API_NAMESPACE,
        timeout: int = 30,
    ) -> None:
        if not store_url or not consumer_key or not consumer_secret:
            raise ValueError("LicenseManagerClient: Missing required configuration parameters.")

        self.http = HttpClient(
            store_url=store_url,
            consumer_key=consumer_key,
            consumer_secret=consumer_secret,
            api_namespace=api_namespace,
            timeout=timeout,
        )

        self._licenses = None
        self._generators = None
        self._products = None
        self._customers = None
        self._applications = None

    @property
    def licenses(self) -> Licenses:
        if self._licenses is None:
            self._licenses = Licenses(self.http)
        return self._licenses

    @property
    def generators(self) -> Generators:
        if self._generators is None:
            self._generators = Generators(self.http)
        return self._generators

    @property
    def products(self) -> Products:
        if self._products is None:
            self._products = Products(self.http)
        return self._products

    @property
    def customers(self) -> Customers:
        if self._customers is None:
            self._customers = Customers(self.http)
        return self._customers

    @property
    def applications(self) -> Applications:
        if self._applications is None:
            self._applications = Applications(self.http)
        return self._applications
