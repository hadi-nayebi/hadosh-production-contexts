#!/usr/bin/env python3
"""cite_noema.py -- A-442 helper: create the Noema note FIRST, then cite it.

Main kept citing r-notes older than the report it was answering (8x in one
window; the note predated the decision, so the citation was false). The fix
is ordering made mechanical: run this, it allocates the note through
new_note.py (create-only, _alloc lock stamped now) and prints the exact
citation line to paste into the response:

  python3 hq/cite_noema.py --body-file note.md [--wake <run-id>] [--inbox DIR]
  -> stdout: noema: r-<N>          (exactly this line, nothing else)
     stderr: note path + the jobcommit --files pair to queue

A note created by this helper is always newer than the report being
answered, so report_log.py's citation check passes it; a hand-copied older
r-number is flagged there and surfaced by repeat_warn.py.
--selftest runs planted cases in a temp inbox.
"""
import argparse, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import new_note  # noqa: E402


def cite(body, inbox=None, wake=None):
    """Create the note, return (citation_line, note_path)."""
    inbox = inbox or os.path.join(HERE, "inbox_ravi")
    os.makedirs(inbox, exist_ok=True)
    if wake:
        path = new_note.wake_create(inbox, "r", body, wake)
    else:
        path = new_note.create(inbox, "r", body)
    n = re.match(r"r-(\d+)\.md$", os.path.basename(path)).group(1)
    return f"noema: r-{n}", path


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--body-file", required=True)
    ap.add_argument("--wake")
    ap.add_argument("--inbox")
    a = ap.parse_args(argv)
    body = open(os.path.expanduser(a.body_file)).read()
    if not body.strip():
        print("cite_noema: empty note body refused", file=sys.stderr)
        return 2
    line, path = cite(body, a.inbox, a.wake)
    lock = os.path.join(os.path.dirname(path), "_alloc",
                        os.path.basename(path)[:-3] + ".lock")
    print(f"cite_noema: created {path}; queue both files: "
          f"--files hq/inbox_ravi/{os.path.basename(path)} "
          f"hq/inbox_ravi/_alloc/{os.path.basename(lock)}", file=sys.stderr)
    print(line)
    return 0


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        inbox = os.path.join(td, "inbox_ravi"); os.makedirs(inbox)
        open(os.path.join(inbox, "r-41.md"), "w").write("# r-41 old\n")
        line, path = cite("# r-NEXT — SPRINT answer\n", inbox)
        assert line == "noema: r-42" and path.endswith("r-42.md"), (line, path)
        assert open(path).read().startswith("# r-42")
        assert os.path.exists(os.path.join(inbox, "_alloc", "r-42.lock"))
        # wake retry is idempotent: same citation, no second note
        l1, p1 = cite("# r-NEXT — wake\n", inbox, wake="W1")
        l2, p2 = cite("# r-NEXT — wake\n", inbox, wake="W1")
        assert l1 == l2 and p1 == p2
        # CLI prints exactly the citation line on stdout
        import subprocess
        bf = os.path.join(td, "b.md"); open(bf, "w").write("# r-NEXT — cli\n")
        r = subprocess.run([sys.executable, os.path.abspath(__file__),
                            "--body-file", bf, "--inbox", inbox],
                           capture_output=True, text=True)
        assert r.returncode == 0 and re.fullmatch(r"noema: r-\d+\n", r.stdout), r
    print("cite_noema selftest 4/4 OK")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if sys.argv[1:] == ["--selftest"] else main())
