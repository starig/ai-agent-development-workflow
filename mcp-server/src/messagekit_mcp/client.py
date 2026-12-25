"""The adapter deliberately has no persistence layer or write retries."""

from typing import Self

import httpx
from pydantic import AnyHttpUrl, BaseModel, Field, TypeAdapter, ValidationError, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(hide_input_in_errors=True)
    api_url: AnyHttpUrl = AnyHttpUrl("http://127.0.0.1:8000")
    mcp_timeout_seconds: float = Field(default=10, gt=0, allow_inf_nan=False)

    @model_validator(mode="after")
    def check_origin(self) -> Self:
        origin = self.api_url
        if origin.username or origin.password or origin.query or origin.fragment:
            raise ValueError("API_URL cannot contain credentials, a query or a fragment.")
        return self


class PublicError(Exception):
    """A message safe to show to the tool caller."""


class ErrorDetail(BaseModel):
    code: str


class ErrorEnvelope(BaseModel):
    error: ErrorDetail


_MESSAGES = {
    "validation_error": "Check field formats, placeholder syntax and exact sample keys.",
    "not_found": "The requested template does not exist.",
    "duplicate_name": "This name already exists for the language.",
    "invalid_transition": "This action is unavailable in the current state. Read the template.",
    "version_conflict": "Fetch the current version and reconcile changes before retrying.",
}


def public_failure(response: httpx.Response) -> PublicError:
    if 400 <= response.status_code < 500:
        try:
            code = ErrorEnvelope.model_validate_json(response.content).error.code
        except ValidationError:
            return PublicError("MessageKit rejected the request.")
        if code in _MESSAGES:
            return PublicError(f"{code}: {_MESSAGES[code]}")
    return PublicError(f"MessageKit returned HTTP {response.status_code}. Check API health.")


class TemplateClient:
    def __init__(
        self, settings: Settings, transport: httpx.AsyncBaseTransport | None = None
    ) -> None:
        self.origin = str(settings.api_url).rstrip("/") + "/api/v1/templates"
        self.timeout = settings.mcp_timeout_seconds
        self.transport = transport

    async def request[Result](
        self,
        method: str,
        suffix: str,
        result: type[Result],
        *,
        params: dict[str, str | int] | None = None,
        payload: dict[str, object] | None = None,
    ) -> Result:
        try:
            async with httpx.AsyncClient(
                transport=self.transport, timeout=self.timeout, trust_env=False
            ) as client:
                response = await client.request(
                    method, self.origin + suffix, params=params, json=payload
                )
        except httpx.TimeoutException:
            raise PublicError(
                "MessageKit timed out. Verify write status before retrying."
            ) from None
        except httpx.HTTPError:
            raise PublicError("MessageKit is unreachable. Check API_URL and readiness.") from None

        if not response.is_success:
            raise public_failure(response)
        try:
            return TypeAdapter(result).validate_json(response.content)
        except ValidationError:
            raise PublicError(
                "MessageKit returned an invalid response. Check API version."
            ) from None
