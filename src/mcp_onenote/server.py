from __future__ import annotations

from typing import Any, Literal

from mcp.server.fastmcp import FastMCP

from .auth import OneNoteAuthenticator
from .config import load_settings
from .graph import OneNoteGraphClient


settings = load_settings()
authenticator = OneNoteAuthenticator(settings)
graph = OneNoteGraphClient(settings, authenticator)
mcp = FastMCP("OneNote Work MCP")


@mcp.tool()
def auth_status() -> dict[str, Any]:
    """Show whether this MCP server process has an active Microsoft Graph session."""
    return authenticator.status()


@mcp.tool()
def start_authentication() -> dict[str, Any]:
    """Start interactive device-code sign-in for the configured work account."""
    return authenticator.start_device_flow()


@mcp.tool()
def complete_authentication(timeout_seconds: int | None = None) -> dict[str, Any]:
    """Complete device-code sign-in after the browser MFA challenge has been approved."""
    return authenticator.complete_device_flow(timeout_seconds=timeout_seconds)


@mcp.tool()
def sign_out() -> dict[str, bool]:
    """Clear this process's in-memory token and account state."""
    authenticator.clear()
    return {"signed_out": True}


@mcp.tool()
def list_notebooks(top: int = 50) -> list[dict[str, Any]]:
    """List OneNote notebooks visible to the signed-in work account."""
    return graph.list_notebooks(top=top)


@mcp.tool()
def list_sections(notebook_id: str | None = None, top: int = 50) -> list[dict[str, Any]]:
    """List OneNote sections, optionally limited to a notebook ID."""
    return graph.list_sections(notebook_id=notebook_id, top=top)


@mcp.tool()
def list_pages(
    section_id: str | None = None,
    search: str | None = None,
    top: int = 25,
) -> list[dict[str, Any]]:
    """List or search OneNote pages, optionally limited to a section ID."""
    return graph.list_pages(section_id=section_id, search=search, top=top)


@mcp.tool()
def get_page_content(
    page_id: str,
    content_format: Literal["text", "html"] = "text",
    max_chars: int | None = None,
) -> dict[str, Any]:
    """Read a OneNote page by ID as text or HTML."""
    return graph.get_page_content(
        page_id=page_id,
        content_format=content_format,
        max_chars=max_chars,
    )


def main() -> None:
    try:
        mcp.run()
    finally:
        graph.close()


if __name__ == "__main__":
    main()

