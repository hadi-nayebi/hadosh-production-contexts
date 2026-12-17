#!/usr/bin/env python3
"""A-437 gate (Hadi 2026-12-17 14:50): every job is a file transformation;
the old clerical label never appears in instruction layers.

Scans, by default:
  plans/hq/SHARED_INSTRUCTIONS.md
  plans/hq/noema/SHARED_INSTRUCTIONS_NOEMA.md (if present)
  ~/workspace/goals/section-zero-polish-through-language-space/crons/**/*.md
Historical logs/reports are out of scope and untouched.
Exit 0 clean, 1 on any hit (file:line printed), 2 usage.
  a437_gate.py [--selftest] [path ...]
"""
import glob, os, sys, tempfile

HQ = os.path.dirname(os.path.abspath(__file__))
DEFAULTS = [os.path.join(HQ, "SHARED_INSTRUCTIONS.md"),
            os.path.join(HQ, "noema", "SHARED_INSTRUCTIONS_NOEMA.md")]
CRONS = os.path.expanduser(
    "~/workspace/goals/section-zero-polish-through-language-space/crons")
BANNED = "paperwork"


def hits_in_text(text):
    return [i + 1 for i, line in enumerate(text.splitlines())
            if BANNED in line.lower()]


def scan(paths):
    out = []
    for p in paths:
        if not os.path.isfile(p):
            continue
        for n in hits_in_text(open(p, encoding="utf-8", errors="ignore").read()):
            out.append(f"{p}:{n}")
    return out


def selftest():
    assert hits_in_text("clean\nfile transformation\n") == []
    assert hits_in_text("ok\nthis is Paperwork\nPAPERWORK again\n") == [2, 3]
    with tempfile.TemporaryDirectory() as d:
        bad = os.path.join(d, "bad.md"); open(bad, "w").write("x\npaperwork\n")
        good = os.path.join(d, "good.md"); open(good, "w").write("file transformation\n")
        assert scan([good]) == []
        assert scan([good, bad]) == [f"{bad}:2"]
    print("a437_gate selftest PASS 4/4 (planted word refused, clean passes)")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--selftest"]:
        sys.exit(selftest())
    paths = args or DEFAULTS + sorted(glob.glob(os.path.join(CRONS, "**", "*.md"),
                                                recursive=True))
    bad = scan(paths)
    if bad:
        print("A-437 GATE FAIL banned word in instruction layer:")
        print("\n".join(bad))
        sys.exit(1)
    print(f"A-437 gate clean: {len([p for p in paths if os.path.isfile(p)])} instruction files scanned")
