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

Also wired here (C464+C466, Hadi 2026-12-18 22:34/22:41): every run
checks hq/pdf_shown_gate.py against landed PDFs on origin/muse/sz-jobs
-- unshown landed version, or a shown-hash reshow not labelled
unchanged, refuses (exit 2) -- so the gate fires on the enabled
sz-tldr-5min / sz-dashboard-30min wakes that invoke this file, not
only when someone remembers to run it. --skip-pdf-shown is for the
planted census selftest only; no cron body passes it.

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


def pdf_shown_failures(pdfs, rows):
    """C464 unshown landed + C466 unlabelled unchanged reshow -> failures."""
    sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    import pdf_shown_gate as psg
    fails = ["C464 UNSHOWN %s · %s -- attach to Hadi with its label, "
             "then pdf_shown_gate.py record" % (u["path"], u["score"])
             for u in psg.unshown(pdfs, rows)]
    seen = set()
    for r in rows:
        if r.get("kind") in ("shown", "reshow-unchanged") and r.get("sha256"):
            if (r["kind"] == "shown" and r["sha256"] in seen
                    and r.get("label") != "unchanged"):
                fails.append("C466 RESHOW %s sha256 %s already shown, "
                             "not labelled unchanged"
                             % (r.get("path"), r["sha256"][:12]))
            seen.add(r["sha256"])
    return fails


def pdf_shown_live():
    sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    import pdf_shown_gate as psg
    rows = psg.load_ledger()
    pdfs = psg.git_pdfs(rows=rows)
    return pdf_shown_failures(pdfs, rows), len(pdfs)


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
    pdf_fails = []
    if "--skip-pdf-shown" not in argv:
        pdf_fails, n_landed = pdf_shown_live()
        for f in pdf_fails:
            print("FAIL " + f)
        print(f"pdf-shown gate (C464/C466): {n_landed} landed PDFs, "
              f"{len(pdf_fails)} failure(s)"
              + ("" if pdf_fails else " (clean)"))
    if pdf_fails:
        print("REFUSED: PDF version(s) landed but not shown to Hadi, or "
              "unchanged reshow (C464/C466)", file=sys.stderr)
        return 2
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
        rc = main(["--crons-dir", d, "--skip-pdf-shown"])
        print(f"{'PASS' if rc == 2 else 'FAIL'} planted census refuses bad body (rc={rc})")
        failed += rc != 2
    # C464/C466 planted: unshown landed + unlabelled reshow fail, clean passes
    pdf = {"path": "context/units/unit-08/unit-08-ravi-v99.pdf",
           "file": "/nonexistent.pdf", "sha256": "a" * 64, "git_blob": "b1"}
    f = pdf_shown_failures([pdf], [])
    ok = len(f) == 1 and f[0].startswith("C464 UNSHOWN")
    print(f"{'PASS' if ok else 'FAIL'} planted: unshown landed PDF fails wired check -> {f}")
    failed += not ok
    shown = [{"kind": "shown", "path": pdf["path"], "sha256": "a" * 64,
              "git_blob": "b1", "label": "new version"}]
    f = pdf_shown_failures([pdf], shown)
    print(f"{'PASS' if f == [] else 'FAIL'} planted: clean tree passes wired check -> {f}")
    failed += f != []
    reshow = shown + [{"kind": "shown", "path": pdf["path"],
                       "sha256": "a" * 64, "label": "new version"}]
    f = pdf_shown_failures([pdf], reshow)
    ok = len(f) == 1 and f[0].startswith("C466 RESHOW")
    print(f"{'PASS' if ok else 'FAIL'} planted: unchanged reshow fails wired check -> {f}")
    failed += not ok
    labelled = shown + [{"kind": "reshow-unchanged", "path": pdf["path"],
                         "sha256": "a" * 64, "label": "unchanged"}]
    f = pdf_shown_failures([pdf], labelled)
    print(f"{'PASS' if f == [] else 'FAIL'} planted: labelled unchanged reshow passes -> {f}")
    failed += f != []
    print("selftest " + ("PASS" if not failed else f"FAIL ({failed})"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
