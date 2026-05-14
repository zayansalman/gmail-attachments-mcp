"""Unit tests for config.py — env var resolution and defaults."""
from pathlib import Path

import pytest

from gmail_attachments_mcp import config


@pytest.fixture(autouse=True)
def clear_env(monkeypatch):
    for var in (config.ENV_CREDENTIALS, config.ENV_TOKEN, config.ENV_DEFAULT_DEST, config.ENV_SCOPES):
        monkeypatch.delenv(var, raising=False)


def test_credentials_default():
    assert config.credentials_path() == config.config_dir() / "credentials.json"


def test_credentials_override(monkeypatch, tmp_path):
    custom = tmp_path / "my-creds.json"
    monkeypatch.setenv(config.ENV_CREDENTIALS, str(custom))
    assert config.credentials_path() == custom


def test_token_default():
    assert config.token_path() == config.config_dir() / "token.json"


def test_token_override(monkeypatch, tmp_path):
    custom = tmp_path / "my-token.json"
    monkeypatch.setenv(config.ENV_TOKEN, str(custom))
    assert config.token_path() == custom


def test_default_dest_default():
    assert config.default_dest_dir() == Path.home() / "Downloads"


def test_default_dest_override(monkeypatch, tmp_path):
    monkeypatch.setenv(config.ENV_DEFAULT_DEST, str(tmp_path))
    assert config.default_dest_dir() == tmp_path


def test_scopes_default():
    assert config.scopes() == ["https://www.googleapis.com/auth/gmail.readonly"]


def test_scopes_override(monkeypatch):
    monkeypatch.setenv(config.ENV_SCOPES, "scope1, scope2,scope3")
    assert config.scopes() == ["scope1", "scope2", "scope3"]


def test_tilde_expansion(monkeypatch):
    monkeypatch.setenv(config.ENV_CREDENTIALS, "~/foo.json")
    assert config.credentials_path() == Path.home() / "foo.json"


def test_xdg_config_home(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    assert config.config_dir() == tmp_path / "gmail-attachments-mcp"
