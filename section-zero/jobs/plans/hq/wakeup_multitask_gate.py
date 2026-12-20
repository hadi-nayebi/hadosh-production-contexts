#!/usr/bin/env python3
"""wakeup_multitask_gate.py -- C443 gate (Hadi 2026-12-17 16:34).

Every wakeup job reports/acts on all seven streams (mint, approve,
pickup/run, side-chat review, cross-review, stars, landing); each report
carries one number per stream. This gate refuses (exit 2) any recurring
wakeup cron body that lacks the MULTITASKING block or the streams report
line, so a body edited or re-enabled without them cannot silently regress.

Usage:
  python3 wakeup_multitask_gate.py [--crons-dir DIR]   # census + gate
  python3 wakeup_multitask_gate.py --selftest          # planted cases

Scope: recurring bodies only (hourly/ + minutely/ under the goal crons
dir). runonce/ bodies are past one-offs, not wakeup jobs. Disabled
recurring bodies are checked too: re-enabling must not revive a body
without the block.
"""
import glob
import os
import sys
import tempfile

DEFAULT_CRONS = os.path.expanduser(
    "~/workspace/goals/section-zero-polish-through-language-space/crons")

STREAM_WORDS = ("mint", "approve", "pickup", "review", "xrev", "stars", "landing")
# Deliverable streams (Hadi 2026-12-20 00:42-00:44: graduation paused,
# capacity on the deliverables): PDF, assets, JSON beats, review, live,
# in-video A/B, landing. Either stream set satisfies the gate, so disabled
# graduation-era bodies and rewritten deliverable bodies both pass.
DELIVERABLE_WORDS = ("pdf", "assets", "beats", "review", "live", "a/b", "landing")


def check_body(text):
    """Return list of missing pieces ([] = compliant)."""
    low = text.lower()
    missing = []
    if "multitasking (hadi 2026-12-17 16:34" not in low:
        missing.append("MULTITASKING block")
    # streams report line: a line containing 'streams:' and the stream names
    ok = any("streams:" in line.lower()
             and (sum(w in line.lower() for w in STREAM_WORDS) >= 5
                  or sum(w in line.lower() for w in DELIVERABLE_WORDS) >= 5)
             for line in text.splitlines())
    if not ok:
        missing.append("streams: report line")
    return missing


def census(crons_dir):
    files = sorted(glob.glob(os.path.join(crons_dir, "hourly", "*.md"))
                   + glob.glob(os.path.join(crons_dir, "minutely", "*.md")))
    rows = []
    for f in files:
        with open(f, errors="ignore") as fh:
            missing = check_body(fh.read())
        rows.append((os.path.relpath(f, crons_dir), missing))
    return rows


def main(argv):
    if "--selftest" in argv:
        return selftest()
    crons_dir = DEFAULT_CRONS
    if "--crons-dir" in argv:
        crons_dir = argv[argv.index("--crons-dir") + 1]
    rows = census(crons_dir)
    bad = [(f, m) for f, m in rows if m]
    for f, m in rows:
        print(f"{'OK  ' if not m else 'FAIL'} {f}"
              + (f" missing: {', '.join(m)}" if m else ""))
    print(f"wakeup multitask gate: {len(rows) - len(bad)}/{len(rows)} "
          f"recurring bodies compliant")
    if bad:
        print("REFUSED: wakeup cron bodies lacking the multitasking "
              "block/streams line (C443)", file=sys.stderr)
        return 2
    return 0


GOOD = ("MULTITASKING (Hadi 2026-12-17 16:34: ...). Seven streams...\n"
        "`streams: 1 mint N · 2 approve N · 3 pickup/run N · 4 review N · "
        "5 xrev N · 6 stars N · 7 landing N`, ⛔ on stalled.\n")


def selftest():
    cases = [
        ("compliant body passes", GOOD, []),
        ("no block refused",
         "`streams: 1 mint · 2 approve · 3 pickup/run · 4 review · 5 xrev"
         " · 6 stars · 7 landing`", ["MULTITASKING block"]),
        ("no streams line refused",
         "MULTITASKING (Hadi 2026-12-17 16:34: x). Seven streams.",
         ["streams: report line"]),
        ("streams word without stream names refused",
         "MULTITASKING (Hadi 2026-12-17 16:34: x)\nstreams: see above",
         ["streams: report line"]),
        ("deliverable streams line passes",
         "MULTITASKING (Hadi 2026-12-17 16:34: x)\n`streams: 1 pdf N · 2 assets N/N"
         " · 3 beats N/N · 4 review N · 5 live B021 · 6 a/b N · 7 landing N`", []),
        ("deliverable line with too few streams refused",
         "MULTITASKING (Hadi 2026-12-17 16:34: x)\nstreams: pdf and live only", ["streams: report line"]),
        ("empty body refused", "",
         ["MULTITASKING block", "streams: report line"]),
    ]
    failed = 0
    for name, body, want in cases:
        got = check_body(body)
        status = "PASS" if got == want else "FAIL"
        failed += got != want
        print(f"{status} planted: {name} -> {got}")
    # census-level: planted bad file in a temp crons dir must refuse (exit 2)
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "minutely"))
        with open(os.path.join(d, "minutely", "bad__interval@5m.md"), "w") as fh:
            fh.write("---\nid: bad\nenabled: true\n---\nno block here\n")
        with open(os.path.join(d, "minutely", "good__interval@5m.md"), "w") as fh:
            fh.write("---\nid: good\nenabled: true\n---\n" + GOOD)
        rc = main(["--crons-dir", d])
        print(f"{'PASS' if rc == 2 else 'FAIL'} planted census refuses bad body (rc={rc})")
        failed += rc != 2
    print("selftest " + ("PASS" if not failed else f"FAIL ({failed})"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
