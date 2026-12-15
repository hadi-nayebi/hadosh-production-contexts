#!/usr/bin/env python3
"""One consolidated inbox note per wake (r-823 structural fix, Hadi 14:39).

  noema_note_gate.py reserve --wake <wake_id> --note <path> [--stamp-dir DIR]
      Atomically reserve this wake's single inbox note (O_EXCL stamp).
      Exit 0 = reserved; exit 3 = this wake already reserved a note
      (second note refused: fold it into the reserved one);
      exit 2 = usage. Per-item claim/ack notes are replaced by
      claim.py locks; streams report into the wake note.
  noema_note_gate.py --selftest   planted: first ok, second refused,
      other wake ok, bad wake id refused.
Stamp dir default: $NOEMA_NOTE_STAMPS or ~/.cache/noema-note-stamps.
"""
import os, re, sys, tempfile

def stamp_dir(arg=None):
    return arg or os.environ.get("NOEMA_NOTE_STAMPS") or os.path.expanduser("~/.cache/noema-note-stamps")

def reserve(wake, note, sdir=None):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", wake or ""):
        print(f"REFUSED bad wake id {wake!r}"); return 2
    if not note or not note.endswith(".md"):
        print(f"REFUSED note must be a .md path: {note!r}"); return 2
    d = stamp_dir(sdir); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, wake + ".stamp")
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print(f"REFUSED wake {wake} already reserved {open(p).read().strip()}; fold into that one note")
        return 3
    with os.fdopen(fd, "w") as f: f.write(note + "\n")
    print(f"OK wake {wake} note reserved: {note}"); return 0

def selftest():
    with tempfile.TemporaryDirectory() as d:
        cases = [
            ("first note reserved", reserve("wake1500", "n-1-a.md", d) == 0),
            ("second note same wake refused exit 3", reserve("wake1500", "n-2-b.md", d) == 3),
            ("other wake reserved", reserve("wake1505", "n-2-b.md", d) == 0),
            ("bad wake id refused exit 2", reserve("../evil", "n-3.md", d) == 2),
            ("non-md note refused exit 2", reserve("wake1510", "note.txt", d) == 2),
        ]
    for label, ok in cases: print(("OK  " if ok else "FAIL"), label)
    n = sum(ok for _, ok in cases); print(f"selftest: {n}/{len(cases)}")
    return 0 if n == len(cases) else 1

def main(argv):
    if argv == ["--selftest"]: return selftest()
    if argv[:1] == ["reserve"]:
        opts = dict(zip(argv[1::2], argv[2::2]))
        return reserve(opts.get("--wake"), opts.get("--note"), opts.get("--stamp-dir"))
    print(__doc__); return 2

if __name__ == "__main__": raise SystemExit(main(sys.argv[1:]))
