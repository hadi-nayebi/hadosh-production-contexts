#!/usr/bin/env python3
"""Mint a shared ctx row with exclusive create: refuses to overwrite an
existing row file (2026-12-12 14:47 Learning overwrote a just-minted 7082
by writing with > after a stale max-row read). Usage:
  mint_row.py <row> < content   # exit 2 if row exists, never truncates
Prints the path on success."""
import os, sys
def mint(row, content, base=None):
    base = base or os.path.expanduser("~/workspace/section-zero/polish/plans/jobs/ctx")
    path = os.path.join(base, f"{int(row)}.md")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    with os.fdopen(fd, "w") as f: f.write(content)
    return path
if __name__ == "__main__":
    if len(sys.argv)!=2 or sys.argv[1] in ("-h","--help"):
        print(__doc__); sys.exit(0 if len(sys.argv)==2 else 2)
    try:
        print(mint(sys.argv[1], sys.stdin.read()))
    except FileExistsError:
        print(f"REFUSED: row {sys.argv[1]} already exists; re-read max row and mint higher", file=sys.stderr); sys.exit(2)
