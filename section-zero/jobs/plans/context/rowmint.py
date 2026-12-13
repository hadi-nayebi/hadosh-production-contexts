#!/usr/bin/env python3
"""Mint a numeric ctx row past the collision runway (L-287, CTXREV-1443).
Local max is stale: Noema/Teamwork mints land minutes later and overwrite
rows minted at max+1 (7074-7077 overwritten 14:48). Mint at max+BUFFER,
O_EXCL, readback-verify own id. Usage:
  rowmint.py <ID> <FAMILY> <BEAT> <OWNER> [STATUS] [--dir DIR] [--buffer N]
Prints the row number. Exit 6 if readback id != requested (overwrite race)."""
import os, sys, glob, re, datetime
from zoneinfo import ZoneInfo
OWNER_OFFSET = {"ravi": 0, "noema": 13}  # TLDR-1607 + CTXREV-0743-1213: max+10/15 runway overwritten at current mint rate (row 13292 minted 07:45, TEAMWORK-AUDIT63 by 07:47); runway 40 + spread offsets
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def mint(id_, fam, beat, owner, status="claimed", d=None, buffer=40):
    # L-441: point-beat dot in job id (STD-B068.1) refused by jobcommit ID gate
    # after work done; refuse at mint, hyphenate point, beat id stays in source.
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9-]*", id_):
        print(f"REFUSED id {id_} malformed: [A-Z0-9-]+ only, hyphenate point beats (STD-B068-1)", file=sys.stderr); sys.exit(8)
    try:  # BEAT-IDS-2308: new work never writes an old letter alias (B094j -> B094.10)
        import beatids
        nb = beatids.canon(beat)
        if nb != beat:
            print(f'rowmint: beat {beat} is an old alias -> {nb} (plans/context/BEAT_IDS.md)', file=sys.stderr); beat = nb
    except ImportError:
        pass
    buffer = buffer + OWNER_OFFSET.get(owner, 7)
    d = d or os.path.expanduser("~/workspace/section-zero/polish/plans/jobs/ctx")
    # Duplicate-id gate (CTXREV-1944-1212): HHMM ids repeat daily; row 2660
    # (2026-12-11) already held CTXREV-1944, jobcommit refused at commit time.
    # Refuse at mint time instead, naming the holder. Exit 7.
    for p in glob.glob(d + "/*.md"):
        try:
            head = open(p).read(400)
        except OSError:
            continue
        if re.search(rf"^id: {re.escape(id_)}$", head, re.M):
            print(f"REFUSED id {id_} already held by {os.path.basename(p)}", file=sys.stderr); sys.exit(7)
    nums = [int(m.group(1)) for p in glob.glob(d + "/*.md")
            for m in [re.match(r"(\d+)\.md$", os.path.basename(p))] if m]
    n = (max(nums) if nums else 0) + buffer
    now = datetime.datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M")
    while True:
        p = f"{d}/{n}.md"
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY); break
        except FileExistsError:
            n += 1
    body = (f"---\nid: {id_}\nrow: {n}\nfamily: {fam}\nbeat: {beat}\n"
            f"owner: {owner}\nstatus: {status}\nupdated: \"{now}\"\n---\n# {id_}\n")
    os.write(fd, body.encode()); os.close(fd)
    if f"id: {id_}" not in open(p).read():
        print(f"REFUSED row {n} overwritten during mint", file=sys.stderr); sys.exit(6)
    return n
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("--help", "-h") or len(a) < 4:
        print(__doc__); sys.exit(0 if a and a[0] in ("--help", "-h") else 2)
    d = None; buffer = 40
    if "--dir" in a: i = a.index("--dir"); d = a[i+1]; del a[i:i+2]
    if "--buffer" in a: i = a.index("--buffer"); buffer = int(a[i+1]); del a[i:i+2]
    print(mint(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else "claimed", d, buffer))
