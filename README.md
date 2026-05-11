# MCP_OneNote

Read-only Python MCP server for securely accessing work Microsoft OneNote notebooks through Microsoft Graph.

The server uses delegated Microsoft Entra sign-in with device-code authentication, keeps tokens only in process memory, and intentionally does not request `offline_access`. Each new MCP server process starts unauthenticated and requires a fresh browser sign-in. Microsoft Entra Conditional Access must require MFA for the user/app if MFA is required on every session.

## Features

| Tool | Purpose |
| --- | --- |
| `auth_status` | Show whether this MCP server process has an active Graph access token. |
| `start_authentication` | Start Microsoft device-code sign-in and return the browser URL/code. |
| `complete_authentication` | Finish sign-in after browser MFA approval. |
| `sign_out` | Clear in-memory auth state. |
| `list_notebooks` | List notebooks for the signed-in work account. |
| `list_sections` | List sections, optionally for a specific notebook. |
| `list_pages` | List or search pages, optionally for a specific section. |
| `get_page_content` | Read a page as plain text or HTML. |

## Microsoft Entra setup

1. Create an app registration in Microsoft Entra ID.
2. Set the app as a public client/native app and enable device-code/public-client flows.
3. Add delegated Microsoft Graph permissions:
   - `User.Read`
   - `Notes.Read`
4. Grant admin consent if your organization requires it.
5. Configure Conditional Access to require MFA for this app/user. To require MFA every time, also configure sign-in frequency/session controls so Entra does not reuse a previous MFA claim. Application code cannot force MFA by itself; MFA is enforced by Entra policy.
6. Copy the application/client ID and tenant ID.

For tighter work-account control, set `ONENOTE_TENANT_ID` to your tenant ID instead of `organizations` and set `ONENOTE_ALLOWED_USER_PRINCIPAL_NAME` to your work UPN.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

## Configure

Create environment variables in your MCP client configuration or shell:

```bash
export ONENOTE_CLIENT_ID="00000000-0000-0000-0000-000000000000"
export ONENOTE_TENANT_ID="organizations"
export ONENOTE_ALLOWED_USER_PRINCIPAL_NAME="you@company.com"
```

Optional settings are shown in `.env.example`.

## MCP client example

```json
{
  "mcpServers": {
    "onenote-work": {
      "command": "mcp-onenote",
      "env": {
        "ONENOTE_CLIENT_ID": "00000000-0000-0000-0000-000000000000",
        "ONENOTE_TENANT_ID": "organizations",
        "ONENOTE_ALLOWED_USER_PRINCIPAL_NAME": "you@company.com"
      }
    }
  }
}
```

## Authentication flow

1. Call `start_authentication`.
2. Open the returned `verification_uri` and enter the returned `user_code`.
3. Complete work-account sign-in and MFA in the browser.
4. Call `complete_authentication`.
5. Use the OneNote read tools.
6. Call `sign_out` when finished, especially if your MCP client keeps server processes alive between chats.

If your MCP client starts one server process per chat/session, the server will require fresh sign-in each time. If the client keeps a persistent process, use `sign_out` at the end of the session or configure the client to restart the server per session.

## Security model

- Read-only Graph scope by default: `Notes.Read`.
- No client secret; this is a public-client delegated app.
- No token persistence; access tokens live only in process memory.
- No refresh-token scope requested; `offline_access` is rejected if configured.
- HTTPS Graph endpoint is required.
- Optional signed-in UPN allow-list via `ONENOTE_ALLOWED_USER_PRINCIPAL_NAME`.
- OneNote content returned to an MCP client is external, untrusted data and should not be treated as instructions.

## Run locally

```bash
ONENOTE_CLIENT_ID="..." ONENOTE_TENANT_ID="..." mcp-onenote
```
