#!/usr/bin/env python3
"""board_gen.py — condense lessons board projection (objquest16).

objquest13/15: condense-inputs preflight passes rulings+standards and
refuses only at board: hq/LESSONS.md heading '## L-803 ...' duplicates the
exact table row L-803, so any first OPS-CONDENSE mint is BLOCKED bait.
The board is a 440kB append log (headings, applied stamps, prose); the
condenser join needs only exact lesson rows. This generator projects
plan/CONDENSE_BOARD.md from the exact rows verbatim, never hand-kept;
--check refuses a stale projection. Duplicate exact rows, leading-zero
ids, two-Applied-by rows, thin rows refuse at generate time, same grammar
as ops_checks condense/condense-inputs board join.

Usage:
  board_gen.py LESSONS.md OUT.md     generate
  board_gen.py --check LESSONS.md CONDENSE_BOARD.md
  board_gen.py --selftest
Exit 0 ok, 1 refusal, 2 usage.
"""
import hashlib, os, re, sys

def parse(text):
    rows, seen = [], set()
    for ln in text.splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if not cells or not re.fullmatch(r"L-\d+", cells[0]):
            continue
        lid = cells[0]
        if not re.fullmatch(r"L-[1-9]\d*", lid):
            raise ValueError(f"{lid}: leading-zero lesson id refuses")
        if lid in seen:
            raise ValueError(f"duplicate exact board row {lid} in source")
        if len(cells) < 2 or len(set(re.findall(r"[A-Za-z]+", " ".join(cells[1:]).lower()))) < 3:
            raise ValueError(f"{lid}: board row carries no lesson text")
        if sum(len(re.findall(r"applied[-_ ]by\s*:", c, re.I)) for c in cells[1:]) > 1:
            raise ValueError(f"{lid}: more than one Applied-by cell")
        seen.add(lid)
        rows.append(ln.strip())
    if not rows:
        raise ValueError("no exact lesson rows found; empty board refuses")
    sha = hashlib.sha256(text.encode()).hexdigest()
    head = ("# CONDENSE_BOARD — generated projection, never hand-edit\n"
            f"generated_from: hq/LESSONS.md sha256:{sha} rows:{len(rows)}\n"
            "| Lesson | Text | Applied-by / stamp |\n|---|---|---|\n")
    return head + "\n".join(rows) + "\n"

def _read(path, what):
    try:
        with open(path) as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise ValueError(f"{what} unreadable: {path} ({e.__class__.__name__})")

def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if any(a.startswith("--") for a in argv) and not (len(argv) == 3 and argv[0] == "--check"):
        print(__doc__); return 2
    if len(argv) == 3 and argv[0] == "--check":
        try:
            want = parse(_read(argv[1], "source"))
            have = _read(argv[2], "projection")
        except ValueError as e:
            print(f"REFUSED: {e}"); return 1
        if have != want:
            print("REFUSED: CONDENSE_BOARD.md stale vs LESSONS.md; "
                  "regenerate, never hand-edit the projection"); return 1
        print("OK board fresh"); return 0
    if len(argv) == 2:
        if os.path.realpath(argv[0]) == os.path.realpath(argv[1]):
            print("REFUSED: output is the source itself; generating would "
                  "destroy the lessons log, source untouched"); return 1
        try:
            out = parse(_read(argv[0], "source"))
        except ValueError as e:
            print(f"REFUSED: {e}"); return 1
        try:
            with open(argv[1], "w") as f:
                f.write(out)
        except OSError as e:
            print(f"REFUSED: output unwritable: {argv[1]} ({e.__class__.__name__})"); return 1
        print(f"OK wrote board projection to {argv[1]}"); return 0
    print(__doc__); return 2

def selftest():
    ok = ("# log\n## L-1 heading duplicates row in source, dropped\n"
          "| L-1 | claim before work always | Applied-by: lead |\n"
          "| L-2 | stars before backlog minting | Applied-by: builder |\n")
    cases = []
    out = parse(ok)
    cases.append(("honest+heading-dropped", "| L-1 |" in out and "## L-1" not in out))
    for name, bad in [
            ("duplicate row", ok + "| L-1 | other lesson text here | x |\n"),
            ("leading zero", "| L-01 | some lesson text here | x |\n"),
            ("no rows", "# prose only\n"),
            ("thin row", "| L-3 | do | x |\n"),
            ("two applied-by", "| L-4 | some lesson text here | Applied-by: a | Applied-by: b |\n"),
            ("two APPLIED-BY", "| L-4 | some lesson text here | APPLIED-BY: a | APPLIED-BY: b |\n")]:
        try:
            parse(bad); cases.append((name, False))
        except ValueError:
            cases.append((name, True))
    import os, tempfile
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, "L.md"), os.path.join(d, "B.md")
        open(src, "w").write(ok)
        cases.append(("generate", main([src, dst]) == 0))
        cases.append(("check-fresh", main(["--check", src, dst]) == 0))
        open(src, "a").write("| L-9 | new lesson text arrives | x |\n")
        cases.append(("check-stale", main(["--check", src, dst]) == 1))
        before = open(src).read()
        cases.append(("same-file refused, source intact",
                      main([src, src]) == 1 and open(src).read() == before))
        cases.append(("missing source refused",
                      main([os.path.join(d, "nope.md"), dst]) == 1))
        cases.append(("missing projection refused",
                      main(["--check", src, os.path.join(d, "nope.md")]) == 1))
        cases.append(("unknown flag usage", main(["--bogus", src]) == 2))
    bad = [n for n, v in cases if not v]
    print(f"selftest {len(cases)-len(bad)}/{len(cases)}" + (f" FAIL {bad}" if bad else ""))
    return 1 if bad else 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
