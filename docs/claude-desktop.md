# Claude Desktop integration

After installing the package and running `gmail-attachments-mcp setup`, edit Claude Desktop's MCP config:

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

Add (or merge into) an `mcpServers` block:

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

If `gmail-attachments-mcp` isn't on your `$PATH` when Claude Desktop launches (e.g. installed via `pip --user` without modifying PATH), use the absolute path:

```json
{
  "mcpServers": {
    "gmail-attachments": {
      "command": "/Users/you/.local/bin/gmail-attachments-mcp",
      "args": ["serve"]
    }
  }
}
```

Find your absolute path with:
```bash
which gmail-attachments-mcp
```

Restart Claude Desktop. The MCP should appear under Connectors → Custom servers and its tools become available in conversations.

## Newer Claude Desktop versions (with Cowork)

Newer builds may not honor `claude_desktop_config.json` and instead read MCP configuration from `~/.claude.json` (shared with Claude Code) or via the in-app Settings → Connectors UI. If editing the JSON file has no effect after a full quit-and-relaunch, add the server via:

```bash
claude mcp add --scope user gmail-attachments gmail-attachments-mcp -- serve
```

Then relaunch Claude Desktop; the entry should appear automatically.

## Verification

In a Cowork chat:
> List the 3 most recent emails from my inbox that have attachments — use the gmail-attachments MCP.

If the tool isn't found, double-check:
1. `gmail-attachments-mcp status` from a terminal still works.
2. Claude Desktop was fully quit (Cmd-Q on macOS) and relaunched after config changes.
3. The `command` field in the config file is on `$PATH` for the user account that Claude Desktop runs as.
