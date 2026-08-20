from typing import Any, Optional


class LicenseManagerException(Exception):
    def __init__(
        self,
        message: str,
        code: str = "sdk_error",
        api_message: Optional[str] = None,
        response_data: Any = None,
        status_code: Optional[int] = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.api_message = api_message
        self.response_data = response_data
        self.status_code = status_code
