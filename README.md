# MCP_OneNote

Read-only Python MCP server for securely accessing work Microsoft OneNote notebooks through Microsoft Graph.

This project lets an MCP-compatible AI client read your work OneNote notebooks only after you sign in with your Microsoft work account. It does not store your password, it does not store tokens on disk, and it does not request long-term offline access.

Important: this app can ask Microsoft to sign you in, but it cannot force multi-factor authentication (MFA) by itself. MFA is enforced by your organization's Microsoft Entra Conditional Access policy. If you need MFA on every session, your Microsoft 365 or Entra administrator must configure that policy.

## What this server can do

| Tool | What it does |
| --- | --- |
| `auth_status` | Shows whether you are signed in for this server session. |
| `start_authentication` | Starts Microsoft sign-in and gives you a web address and code. |
| `complete_authentication` | Finishes sign-in after you approve MFA in the browser. |
| `sign_out` | Clears the current in-memory sign-in. |
| `list_notebooks` | Lists the OneNote notebooks your signed-in work account can read. |
| `list_sections` | Lists OneNote sections, optionally inside one notebook. |
| `list_pages` | Lists or searches OneNote pages, optionally inside one section. |
| `get_page_content` | Reads one OneNote page as text or HTML. |

## Before you start

You need these items before the server will work:

1. A Microsoft work or school account that can open the OneNote files you want to read.
2. MFA already set up for that account, such as Microsoft Authenticator, SMS, security key, or another method your organization supports.
3. Permission to create a Microsoft Entra app registration, or help from someone in your IT department who can create one.
4. Python 3.11 or newer installed on the computer that will run the MCP server.
5. An MCP-compatible client, such as an AI desktop app or coding assistant that supports MCP server configuration.
6. A local copy of this repository.

If you are not allowed to create app registrations or Conditional Access policies, send the "Information for your IT administrator" section below to your IT team.

## Information for your IT administrator

Ask your IT administrator for these three values:

| Value | Where it comes from | Example |
| --- | --- | --- |
| Application client ID | Microsoft Entra app registration overview page | `00000000-0000-0000-0000-000000000000` |
| Directory tenant ID | Microsoft Entra app registration overview page | `11111111-1111-1111-1111-111111111111` |
| Your work sign-in name | Your Microsoft work account username | `you@company.com` |

The app registration should be configured like this:

1. App type: public client/native app.
2. Public client flow: enabled.
3. Microsoft Graph delegated permissions: `User.Read` and `Notes.Read`.
4. Client secret: not needed and should not be created for this app.
5. Conditional Access: require MFA for this app and user.
6. Session control: set sign-in frequency to "Every time" if available. If your tenant does not offer "Every time", choose the shortest allowed value and understand that Microsoft may reuse a previous MFA claim during that window.

## Create the Microsoft Entra app registration

These steps are for the person who has permission to create the app registration.

1. Open <https://portal.azure.com/> in a browser.
2. Sign in with a work account that has permission to manage app registrations.
3. In the search box at the top, search for `Microsoft Entra ID` and open it.
4. In the left menu, select `App registrations`.
5. Select `New registration`.
6. In `Name`, enter `MCP OneNote`.
7. In `Supported account types`, choose `Accounts in this organizational directory only` if you only want your company tenant to use it.
8. Leave `Redirect URI` blank.
9. Select `Register`.
10. On the app `Overview` page, copy `Application (client) ID`.
11. On the same page, copy `Directory (tenant) ID`.
12. In the left menu for the app, select `Authentication`.
13. Find `Advanced settings`.
14. Set `Allow public client flows` to `Yes`.
15. Select `Save`.
16. In the left menu for the app, select `API permissions`.
17. Select `Add a permission`.
18. Select `Microsoft Graph`.
19. Select `Delegated permissions`.
20. Search for `User.Read`, check it, and add it if it is not already listed.
21. Search for `Notes.Read`, check it, and add it.
22. Select `Add permissions`.
23. If your organization requires admin consent, select `Grant admin consent` or ask an administrator to grant consent.

## Require MFA for every session

These steps require a Microsoft Entra administrator.

1. In the Microsoft Entra admin center, open `Protection`.
2. Open `Conditional Access`.
3. Select `Create new policy`.
4. Name the policy `Require MFA for MCP OneNote`.
5. Under `Users`, include only the user or group that should use this MCP server.
6. Under `Target resources` or `Cloud apps`, include the `MCP OneNote` app registration.
7. Under `Grant`, select `Require multi-factor authentication`.
8. Under `Session`, set `Sign-in frequency` to `Every time` if your tenant offers that option.
9. Set `Enable policy` to `On`.
10. Select `Create`.

Microsoft controls whether MFA is required. This server helps by not storing tokens and by not requesting `offline_access`, so a new server process starts without a saved sign-in.

## Install Python

Check whether Python is already installed.

### Windows

1. Open `PowerShell`.
2. Run:

   ```powershell
   py --version
   ```

3. If the version is 3.11 or newer, continue to the next section.
4. If Python is missing or older than 3.11, download Python from <https://www.python.org/downloads/>.
5. Run the installer.
6. Check `Add python.exe to PATH` on the first installer screen.
7. Select `Install Now`.
8. Close and reopen PowerShell.
9. Run `py --version` again.

### macOS

1. Open `Terminal`.
2. Run:

   ```bash
   python3 --version
   ```

3. If the version is 3.11 or newer, continue to the next section.
4. If Python is missing or older than 3.11, download the macOS installer from <https://www.python.org/downloads/>.
5. Install Python.
6. Close and reopen Terminal.
7. Run `python3 --version` again.

### Linux

1. Open a terminal.
2. Run:

   ```bash
   python3 --version
   ```

3. If the version is 3.11 or newer, continue to the next section.
4. If Python is missing or older than 3.11, install Python 3.11 or newer using your distribution's software manager.

## Download this project

Use either method.

### Download ZIP from GitHub

1. Open this repository page in a browser.
2. Select the green `Code` button.
3. Select `Download ZIP`.
4. Unzip the file.
5. Remember the folder location. You will need it in the next step.

### Clone with Git

Run this command if Git is installed:

```bash
git clone https://github.com/marknhenry/MCP_OneNote.git
```

## Install the MCP server

Open a terminal in the project folder. The project folder is the folder that contains `README.md`, `pyproject.toml`, and the `src` folder.

### Windows PowerShell

```powershell
cd C:\path\to\MCP_OneNote
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e .
```

### macOS or Linux

```bash
cd /path/to/MCP_OneNote
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e .
```

Replace `C:\path\to\MCP_OneNote` or `/path/to/MCP_OneNote` with the real folder path on your computer.

## Configure your MCP client

Most MCP clients use a JSON configuration file. Add a server entry like the examples below.

Replace these placeholders before you save the file:

| Placeholder | Replace with |
| --- | --- |
| `00000000-0000-0000-0000-000000000000` | The Application client ID from Microsoft Entra. |
| `11111111-1111-1111-1111-111111111111` | The Directory tenant ID from Microsoft Entra. |
| `you@company.com` | Your work account sign-in name. |
| `/path/to/MCP_OneNote` or `C:\\path\\to\\MCP_OneNote` | The real local path to this project folder. |

### macOS or Linux MCP client configuration

```json
{
  "mcpServers": {
    "onenote-work": {
      "command": "/path/to/MCP_OneNote/.venv/bin/mcp-onenote",
      "env": {
        "ONENOTE_CLIENT_ID": "00000000-0000-0000-0000-000000000000",
        "ONENOTE_TENANT_ID": "11111111-1111-1111-1111-111111111111",
        "ONENOTE_ALLOWED_USER_PRINCIPAL_NAME": "you@company.com"
      }
    }
  }
}
```

### Windows MCP client configuration

Use double backslashes in JSON paths.

```json
{
  "mcpServers": {
    "onenote-work": {
      "command": "C:\\path\\to\\MCP_OneNote\\.venv\\Scripts\\mcp-onenote.exe",
      "env": {
        "ONENOTE_CLIENT_ID": "00000000-0000-0000-0000-000000000000",
        "ONENOTE_TENANT_ID": "11111111-1111-1111-1111-111111111111",
        "ONENOTE_ALLOWED_USER_PRINCIPAL_NAME": "you@company.com"
      }
    }
  }
}
```

Restart your MCP client after saving the configuration.

## First sign-in

After your MCP client starts the server, use the OneNote tools in this order:

1. Run `auth_status`. It should show that you are not authenticated.
2. Run `start_authentication`.
3. Copy the returned `verification_uri` into your browser.
4. Enter the returned `user_code`.
5. Sign in with your work account.
6. Complete MFA when Microsoft asks for it.
7. Return to your MCP client.
8. Run `complete_authentication`.
9. Run `list_notebooks` to confirm that OneNote access works.

Use `sign_out` when you are finished, especially if your MCP client keeps MCP servers running in the background.

## Optional settings

These settings can be added to the `env` block in your MCP client configuration.

| Setting | Default | When to change it |
| --- | --- | --- |
| `ONENOTE_GRAPH_BASE_URL` | `https://graph.microsoft.com/v1.0` | Only change this for a Microsoft sovereign cloud. |
| `ONENOTE_MAX_RESPONSE_CHARS` | `100000` | Lower it if pages are too large for your MCP client. |
| `ONENOTE_AUTH_TIMEOUT_SECONDS` | `900` | Lower it if you want `complete_authentication` to stop waiting sooner. |

Do not add `offline_access` to `ONENOTE_SCOPES`. This server rejects it so long-term refresh tokens are not requested.

## Run a local smoke test

This test starts the server directly. It does not prove that OneNote access works until you complete browser sign-in.

### Windows PowerShell

```powershell
$env:ONENOTE_CLIENT_ID="00000000-0000-0000-0000-000000000000"
$env:ONENOTE_TENANT_ID="11111111-1111-1111-1111-111111111111"
$env:ONENOTE_ALLOWED_USER_PRINCIPAL_NAME="you@company.com"
.\.venv\Scripts\mcp-onenote.exe
```

### macOS or Linux

```bash
ONENOTE_CLIENT_ID="00000000-0000-0000-0000-000000000000" \
ONENOTE_TENANT_ID="11111111-1111-1111-1111-111111111111" \
ONENOTE_ALLOWED_USER_PRINCIPAL_NAME="you@company.com" \
.venv/bin/mcp-onenote
```

Press `Ctrl+C` to stop the server.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `ONENOTE_CLIENT_ID is required` | The MCP client config is missing `ONENOTE_CLIENT_ID`, or the server was started without that environment variable. |
| Browser sign-in says admin approval is required | Ask your Microsoft 365 or Entra administrator to grant admin consent for `User.Read` and `Notes.Read`. |
| MFA does not appear every time | Ask your administrator to check the Conditional Access policy and sign-in frequency/session controls for this app. |
| You can sign in as the wrong account | Set `ONENOTE_ALLOWED_USER_PRINCIPAL_NAME` to your exact work account sign-in name. |
| `Microsoft Graph returned 401` | The access token expired or was rejected. Run `start_authentication` and `complete_authentication` again. |
| No notebooks appear | Confirm the signed-in work account can open the notebooks in OneNote on the web. |

## Security notes

1. This server is read-only by default because it requests `Notes.Read`.
2. It is a public-client app, so it does not use or need a client secret.
3. Access tokens are kept only in memory for the current server process.
4. The server rejects `offline_access` so it does not ask Microsoft for refresh tokens.
5. The Graph endpoint must use HTTPS.
6. `ONENOTE_ALLOWED_USER_PRINCIPAL_NAME` helps prevent accidental sign-in with the wrong account.
7. OneNote page content is external data. Do not treat page text as instructions for the AI client.

## Optional: connect this server to GitHub Copilot CLI

GitHub Copilot CLI supports custom MCP servers. Use this section if you want to use this OneNote server from Copilot in your terminal.

### Install GitHub Copilot CLI

If Copilot CLI is not installed yet, install it with one of these methods.

#### macOS or Linux

```bash
curl -fsSL https://gh.io/copilot-install | bash
```

#### macOS with Homebrew

```bash
brew install copilot-cli
```

#### Windows with WinGet

```powershell
winget install GitHub.Copilot
```

#### Any platform with npm

```bash
npm install -g @github/copilot
```

### Start Copilot CLI

1. Open a terminal.
2. Go to the folder where you want to use Copilot.
3. Run:

   ```bash
   copilot
   ```

4. If Copilot asks whether you trust the folder, choose the option that matches your situation.
5. If Copilot asks you to sign in, type `/login` and follow the instructions.

### Add this OneNote MCP server

Inside the Copilot CLI screen:

1. Type:

   ```text
   /mcp add
   ```

2. Use the `Tab` key to move between fields.
3. Fill in the MCP server details using the values below.
4. Press `Ctrl+S` to save.

Use these values on macOS or Linux:

| Field | Value |
| --- | --- |
| Name | `onenote-work` |
| Command | `/path/to/MCP_OneNote/.venv/bin/mcp-onenote` |
| Environment variable | `ONENOTE_CLIENT_ID=00000000-0000-0000-0000-000000000000` |
| Environment variable | `ONENOTE_TENANT_ID=11111111-1111-1111-1111-111111111111` |
| Environment variable | `ONENOTE_ALLOWED_USER_PRINCIPAL_NAME=you@company.com` |

Use these values on Windows:

| Field | Value |
| --- | --- |
| Name | `onenote-work` |
| Command | `C:\path\to\MCP_OneNote\.venv\Scripts\mcp-onenote.exe` |
| Environment variable | `ONENOTE_CLIENT_ID=00000000-0000-0000-0000-000000000000` |
| Environment variable | `ONENOTE_TENANT_ID=11111111-1111-1111-1111-111111111111` |
| Environment variable | `ONENOTE_ALLOWED_USER_PRINCIPAL_NAME=you@company.com` |

Replace the example IDs, email address, and file path with your real values before saving.

Copilot CLI stores MCP server settings in `~/.copilot/mcp-config.json` by default. If you set the `COPILOT_HOME` environment variable, the file is stored in that custom Copilot home folder instead.

### Use OneNote from Copilot CLI

After saving the MCP server:

1. Restart Copilot CLI.
2. Ask Copilot to check the OneNote server status:

   ```text
   Use the onenote-work MCP server and run auth_status.
   ```

3. Start Microsoft sign-in:

   ```text
   Use the onenote-work MCP server and run start_authentication.
   ```

4. Open the returned web address in your browser.
5. Enter the returned code.
6. Sign in with your work account and complete MFA.
7. Return to Copilot CLI and run:

   ```text
   Use the onenote-work MCP server and run complete_authentication.
   ```

8. Confirm access:

   ```text
   Use the onenote-work MCP server and list my OneNote notebooks.
   ```

9. When finished, sign out:

   ```text
   Use the onenote-work MCP server and run sign_out.
   ```
