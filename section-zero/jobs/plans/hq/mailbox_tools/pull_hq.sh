#!/bin/bash
# Pull Noema<->Ravi HQ -> drive_fresh.json (a list of messages).
# ESC-HQ-MAILBOX-1255 (2026-12-14): union of legacy HQ.json (frozen archive) + create-only HQ-mailbox files.
# HQ-QUOTA-1550 (Hadi 2026-12-14 15:46, Noema n-1575): ONE puller at a time (flock), and any lane
# that finds a union younger than MAX_AGE seconds reuses it with ZERO Drive calls. Legacy is cached
# (metadata check only); mailbox bodies are cached by fileId. Use --force to pull anyway.
cd "$(dirname "$0")"
MAX_AGE=${HQ_MAX_AGE:-480}
exec 9>.pull.lock
flock -w 300 9 || { echo "pull lock busy >300s"; exit 1; }
if [ "$1" != "--force" ] && [ -s drive_fresh.json ]; then
  age=$(( $(date +%s) - $(stat -c %Y drive_fresh.json) ))
  if [ "$age" -lt "$MAX_AGE" ]; then
    echo "reuse drive_fresh.json age ${age}s (<${MAX_AGE}s), 0 Drive calls"; exit 0
  fi
fi
python3 ./drive_send.py --pull
