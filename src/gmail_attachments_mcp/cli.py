"""Command-line interface: setup wizard, fetch helpers, server runner."""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from . import __version__, client, config
from .auth import GmailAuthError, authenticate, token_status

SETUP_GUIDE = """\
=== gmail-attachments-mcp setup ===

This wizard finishes a one-time setup. Before continuing you need an OAuth client
JSON from Google Cloud Console. If you already have one, skip to step 4.

  1. Open https://console.cloud.google.com/ and sign in with the Gmail account
     whose attachments you want to download.
  2. Create a new project (or reuse one). Enable the Gmail API at
     https://console.cloud.google.com/apis/library/gmail.googleapis.com
  3. Configure the OAuth consent screen:
       - If on Google Workspace: User type = Internal (no app verification needed).
       - If personal Gmail: User type = External, add your own Gmail address as a
         test user.
     Fill in App name, support email, developer contact. Save.
  4. APIs & Services -> Credentials -> Create credentials -> OAuth client ID:
       - Application type: Desktop app
       - Download the JSON file.
  5. Move the downloaded JSON to:
       {dest}
     (Or set $GMAIL_MCP_CREDENTIALS to its path.)

When the file is in place, re-run `gmail-attachments-mcp setup` and a browser
will open to complete OAuth. The resulting refresh token is cached at:
       {token}
"""


def cmd_setup(args: argparse.Namespace) -> int:
    config.ensure_config_dir()
    cred = config.credentials_path()
    token = config.token_path()

    if args.import_credentials:
        src = Path(args.import_credentials).expanduser()
        if not src.exists():
            print(f"error: {src} does not exist", file=sys.stderr)
            return 1
        shutil.copy(src, cred)
        try:
            cred.chmod(0o600)
        except OSError:
            pass
        print(f"copied {src} -> {cred}")

    if not cred.exists():
        print(SETUP_GUIDE.format(dest=cred, token=token))
        return 0

    if args.reauth and token.exists():
        token.unlink()
        print(f"removed {token}, will re-authorize")

    print(f"using credentials: {cred}")
    print("opening browser for OAuth consent…")
    try:
        authenticate(allow_browser=True)
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"success. token cached at {token}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    print(json.dumps({
        "version": __version__,
        "config_dir": str(config.config_dir()),
        "credentials_path": str(config.credentials_path()),
        "credentials_present": config.credentials_path().exists(),
        "token": token_status(),
        "scopes": config.scopes(),
        "default_dest_dir": str(config.default_dest_dir()),
    }, indent=2))
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    try:
        print(json.dumps(client.search(args.query, max_results=args.max), indent=2))
        return 0
    except GmailAuthError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


def cmd_thread(args: argparse.Namespace) -> int:
    exts = [e.strip() for e in args.ext.split(",")] if args.ext else None
    try:
        print(json.dumps(
            client.download_thread_attachments(args.thread_id, args.dest, exts), indent=2
        ))
        return 0
    except GmailAuthError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


def cmd_latest(args: argparse.Namespace) -> int:
    exts = [e.strip() for e in args.ext.split(",")] if args.ext else None
    try:
        print(json.dumps(
            client.download_latest_matching(args.query, args.dest, exts), indent=2
        ))
        return 0
    except GmailAuthError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


def cmd_serve(args: argparse.Namespace) -> int:
    from .server import main as run_server
    run_server()
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="gmail-attachments-mcp",
        description="MCP server + CLI for downloading Gmail attachments to disk.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("setup", help="one-time OAuth setup")
    s.add_argument("--import-credentials", metavar="PATH",
                   help="copy this OAuth client JSON into the config dir before auth")
    s.add_argument("--reauth", action="store_true",
                   help="discard cached token and re-authorize")
    s.set_defaults(func=cmd_setup)

    st = sub.add_parser("status", help="show config + token status")
    st.set_defaults(func=cmd_status)

    se = sub.add_parser("search", help="search Gmail threads")
    se.add_argument("query")
    se.add_argument("--max", type=int, default=10)
    se.set_defaults(func=cmd_search)

    th = sub.add_parser("thread", help="download all attachments from a thread")
    th.add_argument("thread_id")
    th.add_argument("--dest", default=None)
    th.add_argument("--ext", default=None,
                    help="comma-separated extensions, e.g. .pdf,.docx")
    th.set_defaults(func=cmd_thread)

    la = sub.add_parser("latest", help="download attachments from the latest matching thread")
    la.add_argument("query")
    la.add_argument("--dest", default=None)
    la.add_argument("--ext", default=None)
    la.set_defaults(func=cmd_latest)

    sv = sub.add_parser("serve", help="run the MCP server (stdio)")
    sv.set_defaults(func=cmd_serve)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
