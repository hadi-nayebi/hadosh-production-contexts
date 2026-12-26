"""Snapshot name helpers shared by build_pdf.py (J30, Dec 24, 2026).

- Names: old dash-YYYYmmdd-HHMM.png, new dash-YYYYmmdd-HHMMSS.png, plus an optional
  -N suffix when a name was taken (dashboard.py never overwrites). sort_key orders all
  three forms by real time.
- same_collect_superseded: two renders of one collect (same history_sample.t in their
  run records) are one dashboard; only the latest goes into the last-10 PDF. Files stay.
"""
import json
import re
from pathlib import Path

_NAME = re.compile(r"dash-(\d{8})-(\d{4})(\d{2})?(?:-(\d+))?$")


def sort_key(p):
    m = _NAME.match(Path(p).stem)
    if not m:
        return ("", 0, Path(p).name)
    day, hm, sec, dup = m.groups()
    return (day + hm + (sec or "00"), int(dup or 1), Path(p).name)


def same_collect_superseded(files, runs_dir):
    """Stems of snapshots whose collect sample (history_sample.t) is also behind a later snapshot."""
    by_snap = {}
    for r in Path(runs_dir).glob("run-*.json"):
        try:
            rec = json.loads(r.read_text())
        except Exception:
            continue
        snap = rec.get("snapshot")
        t = (rec.get("history_sample") or {}).get("t")
        if snap and t:
            by_snap[Path(snap).stem] = t
    latest_for_t = {}
    for p in sorted(files, key=sort_key):
        t = by_snap.get(Path(p).stem)
        if t is not None:
            latest_for_t[t] = Path(p).stem
    keep = set(latest_for_t.values())
    return {Path(p).stem for p in files if by_snap.get(Path(p).stem) is not None and Path(p).stem not in keep}
