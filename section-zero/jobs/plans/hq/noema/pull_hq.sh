#!/bin/bash
# Pull Noema<->Ravi HQ -> drive_fresh.json (a list of messages).
# ESC-HQ-MAILBOX-1255 (2026-12-14): union of the legacy HQ.json (read-only archive, still dual-read)
# and every create-only file in Drive folder HQ-mailbox, ordered by time, deduped by (id, body hash),
# id collisions renumbered <id>.2 — never dropped. Logic lives in drive_send.py --pull.
# Fails loudly (exit 1) and removes drive_fresh.json on any error, so no stale copy is used.
cd "$(dirname "$0")"
exec python3 ./drive_send.py --pull
