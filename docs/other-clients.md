# Other MCP clients

Any client supporting stdio-transport MCP servers can use `gmail-attachments-mcp`.

## Cursor

`~/.cursor/mcp.json`:
```json
{
  "mcpServers": {
    "gmail-attachments": {
      "command": "gmail-attachments-mcp",
      "args": ["serve"]
    }
  }
}
```

## Cline (VS Code extension)

Cline's MCP settings UI → **Add MCP server** → stdio. Command: `gmail-attachments-mcp`. Args: `serve`.

Or edit `~/.cline/mcp.json` directly with the same JSON shape as above.

## Continue.dev

`~/.continue/config.yaml`:
```yaml
mcpServers:
  - name: gmail-attachments
    command: gmail-attachments-mcp
    args:
      - serve
```

## Generic stdio MCP clients

The pattern is universal:
- **Transport**: stdio
- **Command**: `gmail-attachments-mcp` (or the absolute path)
- **Args**: `["serve"]`
- **Env**: optionally set `GMAIL_MCP_CREDENTIALS`, `GMAIL_MCP_TOKEN`, `GMAIL_MCP_DEFAULT_DEST_DIR`, `GMAIL_MCP_SCOPES`.

## OAuth setup is one-time per machine

Once you've run `gmail-attachments-mcp setup` and the cached refresh token sits at `~/.config/gmail-attachments-mcp/token.json`, every MCP client on that machine and that user account uses the same token — no per-client re-authentication.
