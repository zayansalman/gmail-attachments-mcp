"""OAuth flow + token management."""
from __future__ import annotations

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import Resource, build

from . import config


class GmailAuthError(RuntimeError):
    """Raised when authentication can't proceed without user intervention."""


def _load_token() -> Credentials | None:
    path = config.token_path()
    if not path.exists():
        return None
    return Credentials.from_authorized_user_file(str(path), config.scopes())


def _save_token(creds: Credentials) -> None:
    path = config.token_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(creds.to_json())
    try:
        path.chmod(0o600)
    except OSError:
        pass


def authenticate(allow_browser: bool = False) -> Credentials:
    """Return valid Credentials. Refresh if expired. Open browser only if allow_browser=True.

    Raises GmailAuthError if no valid token and allow_browser=False (typical for MCP server).
    """
    creds = _load_token()
    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError as e:
            raise GmailAuthError(
                f"Gmail refresh token at {config.token_path()} was rejected "
                f"(expired or revoked): {e}. Delete the token file and run "
                "`gmail-attachments-mcp setup` again to re-authorize."
            ) from e
        _save_token(creds)
        return creds

    if not allow_browser:
        raise GmailAuthError(
            f"No valid Gmail token at {config.token_path()}. "
            "Run `gmail-attachments-mcp setup` from a terminal to authorize."
        )

    cred_path = config.credentials_path()
    if not cred_path.exists():
        raise GmailAuthError(
            f"OAuth client secret not found at {cred_path}. "
            "Either set $GMAIL_MCP_CREDENTIALS, or run `gmail-attachments-mcp setup --help` "
            "for instructions on creating one in Google Cloud Console."
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(cred_path), config.scopes())
    creds = flow.run_local_server(port=0, open_browser=False)
    _save_token(creds)
    return creds


def service() -> Resource:
    """Build an authenticated Gmail API service client. Will not open a browser."""
    return build("gmail", "v1", credentials=authenticate(allow_browser=False))


def token_status() -> dict:
    """Diagnostic info about the current token."""
    creds = _load_token()
    if creds is None:
        return {"present": False, "path": str(config.token_path())}
    return {
        "present": True,
        "path": str(config.token_path()),
        "valid": creds.valid,
        "expired": creds.expired,
        "has_refresh_token": bool(creds.refresh_token),
        "scopes": list(creds.scopes or []),
    }
