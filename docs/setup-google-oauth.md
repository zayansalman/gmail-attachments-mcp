# Google OAuth setup (~10 minutes)

You need a Google Cloud OAuth client. The server runs entirely on your machine; this is just so Google knows which app to grant access to.

## Step 1 — Project

1. Open [Google Cloud Console](https://console.cloud.google.com/) and sign in with the Gmail account whose attachments you want to read.
2. Top-bar project dropdown → **New Project**.
3. Pick a name (e.g. `gmail-mcp`). Click **Create**, wait ~10 seconds, then switch to it via the project dropdown.

## Step 2 — Enable the Gmail API

[console.cloud.google.com/apis/library/gmail.googleapis.com](https://console.cloud.google.com/apis/library/gmail.googleapis.com) (the URL switches automatically based on the project selected in the top bar). Click **Enable**.

## Step 3 — OAuth consent screen

Left nav → **APIs & Services** → **OAuth consent screen**.

**Choose User type carefully:**

| You have | Pick | Why |
|---|---|---|
| Google Workspace account (custom domain) | **Internal** | No app verification required, no test-user list to maintain |
| Personal Gmail (`@gmail.com`) | **External** | "Internal" is greyed out for non-Workspace accounts |

Fill in:
- **App name**: anything sensible (e.g. `gmail-attachments-mcp`)
- **User support email**: your email
- **Developer contact information**: your email
- **Scopes** page: leave empty. The runtime declares the scopes it needs.
- **Test users** (External only): add your own Gmail address — otherwise OAuth will refuse with "Access blocked".

Save through to the dashboard.

## Step 4 — Create the OAuth client

Left nav → **APIs & Services** → **Credentials**.

- **+ Create Credentials** → **OAuth client ID**
- Application type: **Desktop app**
- Name: anything (e.g. `gmail-attachments-mcp-desktop`)
- Click **Create**, then **Download JSON** from the popup (or use the download button next to the client in the list).

## Step 5 — Hand the JSON to the CLI

```bash
gmail-attachments-mcp setup --import-credentials ~/Downloads/client_secret_*.json
```

A browser tab opens. Sign in with the Gmail account whose attachments you want to read, grant the `gmail.readonly` permission. The CLI prints `success. token cached at …`.

## Verification

```bash
gmail-attachments-mcp status
gmail-attachments-mcp search "has:attachment newer_than:7d" --max 3
```

## Common errors

### "Access blocked: This app's request is invalid"
You're on Personal Gmail (External consent screen) and your address isn't in the **Test users** list. Add it on the OAuth consent screen and try again.

### "This app isn't verified"
Click **Advanced** → **Go to <app name> (unsafe)**. The "unsafe" warning is because you haven't gone through Google's verification process, which is only relevant if you plan to distribute the app to others. For personal use, ignore it.

### Browser opened but never returned
The CLI is listening on a random localhost port. If your firewall is blocking it, OAuth can't complete. Disable the firewall temporarily, or run `gmail-attachments-mcp setup` again — it picks a new port each time.

### Multiple Google accounts in the chooser
Pick the account whose mail you want to read. The credentials JSON itself doesn't matter — it just identifies *the app*. The account on the consent screen is what determines whose mailbox the token unlocks.

## What if I want write access?

Default scope is `gmail.readonly` (read-only). To also mark messages as read, modify labels, or delete:

```bash
export GMAIL_MCP_SCOPES="https://www.googleapis.com/auth/gmail.modify"
gmail-attachments-mcp setup --reauth
```

The wider the scope, the more damage a leaked token can do. Stick with read-only unless you have a concrete need.
