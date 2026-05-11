from __future__ import annotations

import time
from typing import Any

import msal

from .config import Settings


class AuthenticationError(RuntimeError):
    """Raised when Microsoft identity authentication fails."""


class OneNoteAuthenticator:
    """Interactive delegated auth with no token cache persisted to disk."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._cache = msal.SerializableTokenCache()
        self._app = self._build_app()
        self._device_flow: dict[str, Any] | None = None
        self._access_token: str | None = None
        self._expires_at = 0.0
        self._account: dict[str, Any] | None = None

    def status(self) -> dict[str, Any]:
        return {
            "authenticated": self.is_authenticated,
            "account": self._public_account(),
            "expires_at_epoch": int(self._expires_at) if self._expires_at else None,
            "scopes": list(self._settings.scopes),
            "token_persistence": "disabled",
        }

    @property
    def is_authenticated(self) -> bool:
        return bool(self._access_token and time.time() < self._expires_at)

    def start_device_flow(self) -> dict[str, Any]:
        flow = self._app.initiate_device_flow(scopes=list(self._settings.scopes))
        if "user_code" not in flow:
            raise AuthenticationError(_identity_error_message(flow))

        if "expires_at" not in flow:
            flow["expires_at"] = int(time.time()) + int(flow.get("expires_in", 900))

        self._device_flow = flow
        return {
            "verification_uri": flow.get("verification_uri"),
            "user_code": flow["user_code"],
            "expires_at_epoch": flow.get("expires_at"),
            "message": flow.get("message"),
            "next_step": "After completing sign-in and MFA in the browser, call complete_authentication.",
        }

    def complete_device_flow(self, timeout_seconds: int | None = None) -> dict[str, Any]:
        if self._device_flow is None:
            raise AuthenticationError("Call start_authentication before complete_authentication.")

        timeout = timeout_seconds or self._settings.auth_timeout_seconds
        if timeout <= 0 or timeout > self._settings.auth_timeout_seconds:
            raise AuthenticationError(
                f"timeout_seconds must be between 1 and {self._settings.auth_timeout_seconds}."
            )

        result = self._app.acquire_token_by_device_flow(
            self._device_flow,
            timeout=timeout,
        )
        if "access_token" not in result:
            raise AuthenticationError(_identity_error_message(result))

        claims = result.get("id_token_claims") or {}
        self._enforce_allowed_user(claims)

        self._access_token = result["access_token"]
        self._expires_at = time.time() + int(result.get("expires_in", 3600)) - 60
        self._account = {
            "name": claims.get("name"),
            "preferred_username": claims.get("preferred_username"),
            "tenant_id": claims.get("tid"),
            "object_id": claims.get("oid"),
        }
        self._device_flow = None

        return {
            "authenticated": True,
            "account": self._public_account(),
            "expires_at_epoch": int(self._expires_at),
            "mfa_note": (
                "MFA is enforced by Microsoft Entra Conditional Access. "
                "This server does not persist tokens, so each new MCP process requires fresh sign-in."
            ),
        }

    def access_token(self) -> str:
        if not self.is_authenticated:
            self.clear()
            raise AuthenticationError(
                "Not authenticated. Call start_authentication, complete MFA in the browser, "
                "then call complete_authentication."
            )
        return self._access_token

    def clear(self) -> None:
        self._cache = msal.SerializableTokenCache()
        self._app = self._build_app()
        self._device_flow = None
        self._access_token = None
        self._expires_at = 0.0
        self._account = None

    def _build_app(self) -> msal.PublicClientApplication:
        return msal.PublicClientApplication(
            client_id=self._settings.client_id,
            authority=self._settings.authority,
            token_cache=self._cache,
        )

    def _enforce_allowed_user(self, claims: dict[str, Any]) -> None:
        allowed = self._settings.allowed_user_principal_name
        if allowed is None:
            return

        signed_in_upn = str(claims.get("preferred_username") or "").lower()
        if signed_in_upn != allowed:
            self.clear()
            raise AuthenticationError(
                f"Signed-in account {signed_in_upn or '<unknown>'} is not allowed."
            )

    def _public_account(self) -> dict[str, Any] | None:
        if self._account is None:
            return None
        return dict(self._account)


def _identity_error_message(result: dict[str, Any]) -> str:
    error = result.get("error") or "authentication_failed"
    description = result.get("error_description") or result.get("suberror") or "No details returned."
    return f"{error}: {description}"

