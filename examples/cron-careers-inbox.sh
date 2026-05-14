#!/usr/bin/env bash
# Pull CV attachments from a careers inbox into ~/CVs every hour.
#
# Add to crontab via `crontab -e`:
#   0 * * * * /path/to/cron-careers-inbox.sh >> ~/.cache/gmail-careers.log 2>&1
#
# Assumes:
#   - gmail-attachments-mcp is installed and on PATH (or use the absolute path)
#   - You've run `gmail-attachments-mcp setup` once already

set -euo pipefail

DEST="${HOME}/CVs"
QUERY='to:careers@example.com has:attachment newer_than:2d'

mkdir -p "${DEST}"

gmail-attachments-mcp latest \
    "${QUERY}" \
    --dest "${DEST}" \
    --ext .pdf,.docx,.doc

echo "$(date '+%Y-%m-%dT%H:%M:%S')  pulled latest matching"
