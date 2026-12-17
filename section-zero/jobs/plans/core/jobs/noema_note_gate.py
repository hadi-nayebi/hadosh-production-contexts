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
The note is a bare inbox filename (no directory, traversal or absolute
path): the stamp records the one note this wake may land, so a note
value naming somewhere else reserves nothing checkable. CLI flags are
each allowed once; unknown/positional/duplicate flags refuse exit 2
instead of last-wins. A stamp path that exists but cannot be read
(directory, dangling symlink) still refuses exit 3, never crashes --
exists means this wake already reserved (objquest127).
"""
import os, re, sys, tempfile

def stamp_dir(arg=None):
    return arg or os.environ.get("NOEMA_NOTE_STAMPS") or os.path.expanduser("~/.cache/noema-note-stamps")

def reserve(wake, note, sdir=None):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", wake or ""):
        print(f"REFUSED bad wake id {wake!r}"); return 2
    if not note or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*\.md", note):
        print(f"REFUSED note must be a bare .md filename: {note!r}"); return 2
    d = stamp_dir(sdir)
    try:
        os.makedirs(d, exist_ok=True)
    except OSError as e:
        print(f"REFUSED stamp dir unusable: {d!r} ({e.strerror or e})"); return 2
    if not os.path.isdir(d):
        print(f"REFUSED stamp dir is not a directory: {d!r}"); return 2
    p = os.path.join(d, wake + ".stamp")
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        try:
            prior = open(p).read().strip()
        except OSError:
            prior = "(unreadable stamp)"
        print(f"REFUSED wake {wake} already reserved {prior}; fold into that one note")
        return 3
    except OSError as e:
        print(f"REFUSED stamp unusable: {p!r} ({e.strerror or e})"); return 2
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
            ("traversal note refused exit 2", reserve("wake1511", "../../evil.md", d) == 2),
            ("absolute note refused exit 2", reserve("wake1512", "/tmp/evil.md", d) == 2),
            ("subdir note refused exit 2", reserve("wake1513", "sub/n-1.md", d) == 2),
            ("empty-stem note refused exit 2", reserve("wake1514", ".md", d) == 2),
            ("space note refused exit 2", reserve("wake1515", "n 1.md", d) == 2),
            ("duplicate flag refused exit 2", main(["reserve", "--wake", "w1", "--wake", "w2", "--note", "n-1.md", "--stamp-dir", d]) == 2),
            ("unknown flag refused exit 2", main(["reserve", "--wake", "w3", "--note", "n-1.md", "--bogus", "x", "--stamp-dir", d]) == 2),
            ("missing value refused exit 2", main(["reserve", "--wake", "w4", "--note"]) == 2),
            ("positional refused exit 2", main(["reserve", "junk", "--wake", "w5", "--note", "n-1.md", "--stamp-dir", d]) == 2),
        ]
        f = os.path.join(d, "afile"); open(f, "w").write("x")
        cases.append(("stamp-dir file refused exit 2", reserve("wake1516", "n-1.md", f) == 2))
        os.makedirs(os.path.join(d, "wake1517.stamp"))
        cases.append(("stamp directory refused exit 3", reserve("wake1517", "n-1.md", d) == 3))
    for label, ok in cases: print(("OK  " if ok else "FAIL"), label)
    n = sum(ok for _, ok in cases); print(f"selftest: {n}/{len(cases)}")
    return 0 if n == len(cases) else 1

def main(argv):
    if argv == ["--selftest"]: return selftest()
    if argv[:1] == ["reserve"]:
        opts, rest = {}, argv[1:]
        while rest:
            flag = rest.pop(0)
            if flag not in ("--wake", "--note", "--stamp-dir") or flag in opts or not rest or rest[0].startswith("--"):
                print(__doc__); return 2
            opts[flag] = rest.pop(0)
        return reserve(opts.get("--wake"), opts.get("--note"), opts.get("--stamp-dir"))
    print(__doc__); return 2

if __name__ == "__main__": raise SystemExit(main(sys.argv[1:]))
