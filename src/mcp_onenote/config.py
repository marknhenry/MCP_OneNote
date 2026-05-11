from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import urlparse


class ConfigError(ValueError):
    """Raised when server configuration is invalid."""


DEFAULT_SCOPES = ("User.Read", "Notes.Read")


@dataclass(frozen=True)
class Settings:
    client_id: str
    tenant_id: str = "organizations"
    graph_base_url: str = "https://graph.microsoft.com/v1.0"
    scopes: tuple[str, ...] = DEFAULT_SCOPES
    allowed_user_principal_name: str | None = None
    max_response_chars: int = 100_000
    auth_timeout_seconds: int = 900

    @property
    def authority(self) -> str:
        return f"https://login.microsoftonline.com/{self.tenant_id}"


def load_settings() -> Settings:
    client_id = _required_env("ONENOTE_CLIENT_ID")
    tenant_id = os.environ.get("ONENOTE_TENANT_ID", "organizations").strip()
    graph_base_url = os.environ.get(
        "ONENOTE_GRAPH_BASE_URL", "https://graph.microsoft.com/v1.0"
    ).strip()
    scopes = _parse_scopes(os.environ.get("ONENOTE_SCOPES"))
    allowed_upn = _optional_env("ONENOTE_ALLOWED_USER_PRINCIPAL_NAME")
    max_response_chars = _positive_int_env("ONENOTE_MAX_RESPONSE_CHARS", 100_000)
    auth_timeout_seconds = _positive_int_env("ONENOTE_AUTH_TIMEOUT_SECONDS", 900)

    _validate_tenant_id(tenant_id)
    _validate_graph_base_url(graph_base_url)
    _validate_scopes(scopes)

    return Settings(
        client_id=client_id,
        tenant_id=tenant_id,
        graph_base_url=graph_base_url.rstrip("/"),
        scopes=scopes,
        allowed_user_principal_name=allowed_upn.lower() if allowed_upn else None,
        max_response_chars=max_response_chars,
        auth_timeout_seconds=auth_timeout_seconds,
    )


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ConfigError(f"{name} is required.")
    return value


def _optional_env(name: str) -> str | None:
    value = os.environ.get(name, "").strip()
    return value or None


def _positive_int_env(name: str, default: int) -> int:
    raw_value = os.environ.get(name)
    if raw_value is None or raw_value.strip() == "":
        return default

    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer.") from exc

    if value <= 0:
        raise ConfigError(f"{name} must be greater than zero.")
    return value


def _parse_scopes(raw_value: str | None) -> tuple[str, ...]:
    if raw_value is None or raw_value.strip() == "":
        return DEFAULT_SCOPES

    normalized = raw_value.replace(",", " ")
    scopes = tuple(scope.strip() for scope in normalized.split() if scope.strip())
    if not scopes:
        raise ConfigError("ONENOTE_SCOPES must include at least one scope.")
    return scopes


def _validate_tenant_id(tenant_id: str) -> None:
    if not tenant_id:
        raise ConfigError("ONENOTE_TENANT_ID cannot be empty.")
    if "/" in tenant_id or "\\" in tenant_id:
        raise ConfigError("ONENOTE_TENANT_ID must be a tenant ID, domain, or organizations.")


def _validate_graph_base_url(graph_base_url: str) -> None:
    parsed = urlparse(graph_base_url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ConfigError("ONENOTE_GRAPH_BASE_URL must be an HTTPS URL.")


def _validate_scopes(scopes: tuple[str, ...]) -> None:
    lowered = {scope.lower() for scope in scopes}
    if "offline_access" in lowered:
        raise ConfigError(
            "offline_access is intentionally blocked so refresh tokens are not requested."
        )

