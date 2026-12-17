#!/usr/bin/env python3
"""rulings_gen.py — structured RULINGS source for OPS-CONDENSE (objquest14).

objquest13's condense-inputs preflight proved the first condense cannot
mint: no structured rulings source exists, DESIGN_LOG.md is a D-row table
and its first line is not a 'ruling: <id> <text>' row. This generator is
the projection, never a hand-kept list: plan/RULINGS.md is generated from
DESIGN_LOG D-rows (id + ruling column + status word), and --check refuses
a stale projection (regen diff), same stale-truth class as ledger quoting.

Usage:
  rulings_gen.py DESIGN_LOG.md OUT.md     generate
  rulings_gen.py --check DESIGN_LOG.md RULINGS.md
  rulings_gen.py --selftest
Exit 0 ok, 1 refusal (duplicate/malformed row, stale projection), 2 usage.
"""
import os, re, sys

ROW = re.compile(r"^\|\s*(D\d+)\s*\|(.*)\|\s*$")

def parse(text):
    rows, seen = [], set()
    for ln in text.splitlines():
        m = ROW.match(ln.strip())
        if not m:
            if re.match(r"^\|\s*d\d+\s*\|", ln.strip()):
                raise ValueError(f"lowercase ruling id row refuses, never "
                                 f"silently dropped: {ln.strip()[:60]}")
            continue
        rid, rest = m.group(1), m.group(2)
        cells = [c.strip() for c in rest.split("|")]
        # cells: time, ruling, built, shared, view, status (view may hold |)
        if len(cells) < 3 or not cells[1]:
            raise ValueError(f"{rid}: ruling column missing/empty")
        if rid in seen:
            raise ValueError(f"duplicate ruling row {rid} in DESIGN_LOG")
        seen.add(rid)
        ruling = re.sub(r"\s+", " ", cells[1]).strip()
        if len(set(re.findall(r"[A-Za-z]+", ruling.lower()))) < 3:
            # merged time+ruling layout (D19): ruling text sits in cells[0]
            ruling = re.sub(r"\s+", " ", cells[0] + " " + cells[1]).strip()
        status = re.sub(r"\s+", " ", cells[-1]).strip()[:60]
        if len(set(re.findall(r"[A-Za-z]+", ruling.lower()))) < 3:
            raise ValueError(f"{rid}: ruling text under 3 distinct words")
        rows.append(f"ruling: {rid} {ruling} [status: {status}]")
    if not rows:
        raise ValueError("no D-rows found; empty rulings source refuses")
    return "\n".join(rows) + "\n"

def _read(path):
    try:
        with open(path) as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise ValueError(f"unreadable {path}: {e}")

def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if any(a.startswith("--") for a in argv) and not (
            len(argv) == 3 and argv[0] == "--check"
            and not any(a.startswith("--") for a in argv[1:])):
        print(__doc__); return 2
    if len(argv) == 3 and argv[0] == "--check":
        try:
            want = parse(_read(argv[1])); have = _read(argv[2])
        except ValueError as e:
            print(f"REFUSED: {e}"); return 1
        if have != want:
            print("REFUSED: RULINGS.md stale vs DESIGN_LOG; regenerate, "
                  "never hand-edit the projection"); return 1
        print(f"OK rulings fresh ({want.count(chr(10))} rows)"); return 0
    if len(argv) == 2:
        if os.path.realpath(argv[0]) == os.path.realpath(argv[1]):
            print("REFUSED: output is the DESIGN_LOG source itself; "
                  "generating onto it would destroy the log"); return 1
        try:
            out = parse(_read(argv[0]))
            with open(argv[1], "w") as f:
                f.write(out)
        except ValueError as e:
            print(f"REFUSED: {e}"); return 1
        except OSError as e:
            print(f"REFUSED: unwritable {argv[1]}: {e}"); return 1
        print(f"OK wrote {out.count(chr(10))} ruling rows to {argv[1]}")
        return 0
    print(__doc__); return 2

def selftest():
    ok = ("| # | t | Ruling | b | s | v | Status |\n"
          "| D1 | 12-15 | five stars varied rounds both sides | x | r | v | SETTLED |\n"
          "| D2 | 12-15 | review whole worker session not output | x | r | v | OPEN |\n")
    cases = []
    out = parse(ok); cases.append(("honest rows", out.startswith("ruling: D1 ") and "ruling: D2 " in out))
    for name, bad in [("duplicate id", ok + "| D1 | t | another ruling text here | x | r | v | OPEN |\n"),
                      ("empty ruling", "| D3 | t |  | x | r | v | OPEN |\n"),
                      ("no rows", "# prose only\n"),
                      ("thin ruling", "| D4 | do | it | x | r | v | OPEN |\n")]:
        try:
            parse(bad); cases.append((name, False))
        except ValueError:
            cases.append((name, True))
    import tempfile, os
    with tempfile.TemporaryDirectory() as d:
        log, rul = os.path.join(d, "log.md"), os.path.join(d, "RULINGS.md")
        open(log, "w").write(ok)
        cases.append(("generate", main([log, rul]) == 0))
        cases.append(("check fresh", main(["--check", log, rul]) == 0))
        open(rul, "a").write("ruling: D9 hand edited stale row here\n")
        cases.append(("check stale refuses", main(["--check", log, rul]) == 1))
        cases.append(("same-file refuses intact",
                      main([log, log]) == 1 and open(log).read() == ok))
        link = os.path.join(d, "link.md"); os.symlink(log, link)
        cases.append(("symlink-to-source refuses intact",
                      main([log, link]) == 1 and open(log).read() == ok))
        cases.append(("missing source refuses",
                      main([os.path.join(d, "nope.md"), rul]) == 1))
        cases.append(("missing projection refuses",
                      main(["--check", log, os.path.join(d, "nope.md")]) == 1))
        cases.append(("unknown flag usage", main(["--bogus", rul]) == 2))
        try:
            parse(ok + "| d9 | t | lowercase ruling row vanishes | x | r | v | OPEN |\n")
            cases.append(("lowercase id refuses", False))
        except ValueError:
            cases.append(("lowercase id refuses", True))
    bad = [n for n, p in cases if not p]
    print(f"rulings_gen selftest {len(cases)-len(bad)}/{len(cases)}"
          + (f" FAIL {bad}" if bad else ""))
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
