#!/usr/bin/env python3
"""Mint a numeric ctx row past the collision runway (L-287, CTXREV-1443).
Local max is stale: Noema/Teamwork mints land minutes later and overwrite
rows minted at max+1 (7074-7077 overwritten 14:48). Mint at max+BUFFER,
O_EXCL, readback-verify own id. Usage:
  rowmint.py <ID> <FAMILY> <BEAT> <OWNER> [STATUS] [--dir DIR] [--buffer N]
             [--row N] [--head-dir DIR] [--target FILE]
  rowmint.py --test
Prints the row number. Exit 6 if readback id != requested (overwrite race),
7 duplicate id, 8 malformed id, 9 explicit --row already exists (locally or
in --head-dir, the fresh-head jobs/ctx copy) under a different id.
Auto-picked numbers repick past any number present locally OR at fresh head,
so a row that landed remotely but is absent from this stale tree is never
re-minted over. ROWMINT_HEAD_DIR sets the fresh-head dir when the flag is
absent."""
import os, sys, glob, re, datetime
from zoneinfo import ZoneInfo
OWNER_OFFSET = {"ravi": 0, "noema": 13}  # TLDR-1607 + CTXREV-0743-1213: max+10/15 runway overwritten at current mint rate (row 13292 minted 07:45, TEAMWORK-AUDIT63 by 07:47); runway 40 + spread offsets
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _row_id(path):
    try:
        m = re.search(r"^id: (\S+)$", open(path).read(400), re.M)
    except OSError:
        return None
    return m.group(1) if m else "?"


def _taken(dirs):
    """{row_number: (id, path)} for every numeric row file in dirs."""
    out = {}
    for d in dirs:
        if not d:
            continue
        for p in glob.glob(os.path.join(d, "*.md")):
            m = re.match(r"(\d+)\.md$", os.path.basename(p))
            if m:
                out.setdefault(int(m.group(1)), (_row_id(p), p))
    return out


def mint(id_, fam, beat, owner, status="claimed", d=None, buffer=40,
         row=None, head_dir=None, target=None):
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
    head_dir = head_dir or os.environ.get("ROWMINT_HEAD_DIR") or None
    dirs = [d] + ([head_dir] if head_dir and os.path.abspath(head_dir) != os.path.abspath(d) else [])
    # Duplicate-id gate (CTXREV-1944-1212): HHMM ids repeat daily; row 2660
    # (2026-12-11) already held CTXREV-1944, jobcommit refused at commit time.
    # Refuse at mint time instead, naming the holder. Exit 7. Fresh head too:
    # an id landed remotely but absent locally is still taken.
    for dd in dirs:
        for p in glob.glob(dd + "/*.md"):
            if _row_id(p) == id_:
                print(f"REFUSED id {id_} already held by {os.path.basename(p)}", file=sys.stderr); sys.exit(7)
    taken = _taken(dirs)
    if row is not None:
        # ESC-ROWMINT-GATE-0610: an explicitly requested number that exists
        # (locally or at fresh head) under a different id is REFUSED, never
        # overwritten and never silently repicked -- the caller named it.
        if row in taken:
            hid, hp = taken[row]
            print(f"REFUSED row {row} already exists as {hid} ({hp}); not minting {id_} over it", file=sys.stderr); sys.exit(9)
        n = row
    else:
        # Auto-pick: max over local AND fresh head, then repick past any
        # taken number (a fresh-head-only row above local max+buffer would
        # otherwise be minted over when the trees merge).
        n = (max(taken) if taken else 0) + buffer
        while n in taken:
            n += 1
    now = datetime.datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M")
    while True:
        p = f"{d}/{n}.md"
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY); break
        except FileExistsError:
            if row is not None:
                print(f"REFUSED row {n} appeared during mint as {_row_id(p)}", file=sys.stderr); sys.exit(9)
            n += 1
            while n in taken:
                n += 1
    # CTXREV-1013-1214: target_file named at mint (CTX_RUN rule), never body-only.
    tgt = f'target_file: "{target}"\n' if target else ""
    body = (f"---\nid: {id_}\nrow: {n}\nfamily: {fam}\nbeat: {beat}\n"
            f"owner: {owner}\nstatus: {status}\n{tgt}updated: \"{now}\"\n---\n# {id_}\n")
    os.write(fd, body.encode()); os.close(fd)
    if f"id: {id_}" not in open(p).read():
        print(f"REFUSED row {n} overwritten during mint", file=sys.stderr); sys.exit(6)
    return n


def _test():
    """Planted cases (ESC-ROWMINT-GATE-0610): collision refused, repick, absent passes."""
    import subprocess, tempfile
    me = os.path.abspath(__file__)
    ok = True
    def check(name, cond, detail=""):
        nonlocal ok
        print(f"{'PASS' if cond else 'FAIL'} {name} {detail}".rstrip())
        ok = ok and cond
    with tempfile.TemporaryDirectory() as td:
        local, head = os.path.join(td, "local"), os.path.join(td, "head")
        os.makedirs(local); os.makedirs(head)
        # Planted fresh-head collision: row 500 exists at head under another
        # id, absent locally (stale tree) -- the exact overwrite class.
        open(os.path.join(head, "500.md"), "w").write("---\nid: OTHER-ROW\nrow: 500\n---\n")
        open(os.path.join(local, "100.md"), "w").write("---\nid: LOCAL-ROW\nrow: 100\n---\n")
        r = subprocess.run([sys.executable, me, "NEW-ROW-1", "ESC", "ALL", "ravi",
                            "--dir", local, "--head-dir", head, "--row", "500"],
                           capture_output=True, text=True)
        check("planted-collision-refused", r.returncode == 9 and "OTHER-ROW" in r.stderr
              and not os.path.exists(os.path.join(local, "500.md")),
              f"exit={r.returncode} {r.stderr.strip()}")
        r = subprocess.run([sys.executable, me, "NEW-ROW-2", "ESC", "ALL", "ravi",
                            "--dir", local, "--head-dir", head, "--row", "501"],
                           capture_output=True, text=True)
        check("absent-number-passes", r.returncode == 0 and r.stdout.strip() == "501"
              and _row_id(os.path.join(local, "501.md")) == "NEW-ROW-2",
              f"exit={r.returncode} out={r.stdout.strip()}")
        # Auto-pick must repick past the fresh-head-only row: local max 501,
        # head max 500, buffer 0 -> candidate 501 taken locally, 502 free;
        # plant 502 at head only so candidate 502 must be skipped to 503.
        open(os.path.join(head, "502.md"), "w").write("---\nid: HEAD-ONLY\nrow: 502\n---\n")
        r = subprocess.run([sys.executable, me, "NEW-ROW-3", "ESC", "ALL", "ravi",
                            "--dir", local, "--head-dir", head, "--buffer", "0"],
                           capture_output=True, text=True)
        check("auto-repicks-past-fresh-head", r.returncode == 0 and r.stdout.strip() == "503",
              f"exit={r.returncode} out={r.stdout.strip()} {r.stderr.strip()}")
        r = subprocess.run([sys.executable, me, "OTHER-ROW", "ESC", "ALL", "ravi",
                            "--dir", local, "--head-dir", head],
                           capture_output=True, text=True)
        check("fresh-head-duplicate-id-refused", r.returncode == 7, f"exit={r.returncode}")
        r = subprocess.run([sys.executable, me, "NEW-ROW-4", "CTXREV", "ALL", "ravi",
                            "--dir", local, "--head-dir", head, "--target", "plans/context/B001.md"],
                           capture_output=True, text=True)
        minted = open(os.path.join(local, r.stdout.strip() + ".md")).read() if r.returncode == 0 else ""
        check("target-file-at-mint", 'target_file: "plans/context/B001.md"' in minted,
              f"exit={r.returncode}")
    print("rowmint --test:", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--test":
        sys.exit(0 if _test() else 1)
    if not a or a[0] in ("--help", "-h") or len(a) < 4:
        print(__doc__); sys.exit(0 if a and a[0] in ("--help", "-h") else 2)
    d = None; buffer = 40; row = None; head_dir = None; target = None
    for flag in ("--dir", "--buffer", "--row", "--head-dir", "--target"):
        if flag in a:
            i = a.index(flag); val = a[i + 1]; del a[i:i + 2]
            if flag == "--dir": d = val
            elif flag == "--buffer": buffer = int(val)
            elif flag == "--row": row = int(val)
            elif flag == "--target": target = val
            else: head_dir = val
    print(mint(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else "claimed", d, buffer,
               row=row, head_dir=head_dir, target=target))
