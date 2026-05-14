"""Configuration: paths and defaults driven by env vars with XDG-ish fallbacks."""
import os
from pathlib import Path

ENV_CREDENTIALS = "GMAIL_MCP_CREDENTIALS"
ENV_TOKEN = "GMAIL_MCP_TOKEN"
ENV_DEFAULT_DEST = "GMAIL_MCP_DEFAULT_DEST_DIR"
ENV_SCOPES = "GMAIL_MCP_SCOPES"  # comma-separated; default is gmail.readonly

DEFAULT_SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def _xdg_config_home() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")


def config_dir() -> Path:
    """The directory where credentials and token live by default."""
    return _xdg_config_home() / "gmail-attachments-mcp"


def credentials_path() -> Path:
    """Path to the Google OAuth client secret JSON. Override via $GMAIL_MCP_CREDENTIALS."""
    override = os.environ.get(ENV_CREDENTIALS)
    if override:
        return Path(override).expanduser()
    return config_dir() / "credentials.json"


def token_path() -> Path:
    """Path to the cached refresh token. Override via $GMAIL_MCP_TOKEN."""
    override = os.environ.get(ENV_TOKEN)
    if override:
        return Path(override).expanduser()
    return config_dir() / "token.json"


def default_dest_dir() -> Path:
    """Default destination for downloaded attachments. Override via $GMAIL_MCP_DEFAULT_DEST_DIR."""
    override = os.environ.get(ENV_DEFAULT_DEST)
    if override:
        return Path(override).expanduser()
    return Path.home() / "Downloads"


def scopes() -> list[str]:
    """OAuth scopes. Override via $GMAIL_MCP_SCOPES (comma-separated)."""
    override = os.environ.get(ENV_SCOPES)
    if override:
        return [s.strip() for s in override.split(",") if s.strip()]
    return list(DEFAULT_SCOPES)


def ensure_config_dir() -> Path:
    """Create the config directory if missing and return it."""
    d = config_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d
