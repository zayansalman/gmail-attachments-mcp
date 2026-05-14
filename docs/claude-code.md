# Claude Code integration

After installing the package and running `gmail-attachments-mcp setup`:

```bash
claude mcp add --scope user gmail-attachments gmail-attachments-mcp -- serve
```

`--scope user` makes it available across every Claude Code project (saved in `~/.claude.json`). Drop `--scope user` for a project-local registration only.

Verify:
```bash
claude mcp list | grep gmail
```

You should see `gmail-attachments: gmail-attachments-mcp serve - ✓ Connected`.

In a Claude Code session:

> Search Gmail for emails from `careers@example.com` with attachments newer than 7 days and download the latest PDF resume to `~/CVs`.

## Removing

```bash
claude mcp remove gmail-attachments
```

## Per-project scope only

```bash
cd path/to/project
claude mcp add gmail-attachments gmail-attachments-mcp -- serve
```

This adds a `.claude.json` entry at the project level. Useful when you want this tool available only inside one specific project.
