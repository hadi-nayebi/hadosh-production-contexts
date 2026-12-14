#!/usr/bin/env python3
"""Save one db-tool result for jobflow.py.

Usage (TLDR chart step): run the db tool with tldr/dash/jobflow_runs.sql (or jobflow_spawns.sql),
then pass the db tool's JSON output UNCHANGED on stdin:
    python3 tldr/dash/jobflow_save_db.py runs    < db-output     -> hidden_files/tldr/jobflow_db_runs.json
    python3 tldr/dash/jobflow_save_db.py spawns  < db-output     -> hidden_files/tldr/jobflow_db_spawns.json
Accepts the full db envelope ({"ok":..,"result":{"rows":[..]}}), {"rows":[..]} or a bare list.
Refuses (exit 1) empty or malformed input, so a stale file is never overwritten with nothing.
"""
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

HID = os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space/hidden_files/tldr")
kind = sys.argv[1] if len(sys.argv) > 1 else ""
if kind not in ("runs", "spawns"):
    sys.exit("usage: jobflow_save_db.py runs|spawns < db-output")
raw = sys.stdin.read()
s = raw.find("{") if raw.lstrip().startswith("{") or "[" not in raw[:5] else raw.find("[")
try:
    d = json.loads(raw[s:raw.rfind("}" if raw[s] == "{" else "]") + 1])
except Exception as e:
    sys.exit(f"REFUSED: not JSON ({e})")
rows = d if isinstance(d, list) else (d.get("result", d) or {}).get("rows")
if not rows or not all(isinstance(r, dict) and "h" in r for r in rows):
    sys.exit("REFUSED: no rows with an 'h' column")
out = f"{HID}/jobflow_db_{kind}.json"
json.dump({"saved_at": dt.datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M EST"), "rows": rows},
          open(out, "w"))
print(f"saved {len(rows)} hourly rows -> {out}")
