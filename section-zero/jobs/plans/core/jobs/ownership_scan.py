#!/usr/bin/env python3
"""ownership_scan.py -- C423 gate: no ownership lines; root-cause fix.

Hadi 2026-12-16 21:46: never write "that's on me / my miss / mine" in
replies or reports; every miss is answered with the root cause found
from evidence and the structural fix landed (code/gate/cron), or the
exact evidence sent to the owner with the change requested. Until now
that rule was prose only (AGENTS.md), so nothing stopped an ownership
line reaching Hadi. This is the scan gate (ask A-105).

Usage:
  python3 ownership_scan.py <file> [<file> ...]   # scan report/reply files
  python3 ownership_scan.py -                     # scan stdin
  python3 ownership_scan.py --selftest            # planted cases

Exit 0 = clean. Exit 1 = hits, printed as `<file>:<line>: <pattern> :: <line>`.
Exit 2 = usage / unreadable file.

Pattern list (deliberately tight -- first-person ownership admissions,
not every mention of failure):
  that's on me / that is on me / this is on me / it's on me
  my miss / my fault / my mistake / my error / my bad
  I failed to / I missed / we missed        (admission forms)
  I take (full) responsibility / I own this miss|failure|mistake
  sorry, my ... / apologies, my ...         (apology-as-ownership)

Exemptions (quoting the rule is not breaking it): a hit is skipped when
the phrase sits inside quotes on that line, or the line frames it as
prohibited ("never write", "no ownership", "C423", "banned", "forbidden")
before the phrase. Keep exemptions narrow; widening them reopens the gap.

Miss/failure marker rule: a first-person miss admission that is NOT an
ownership line (e.g. "we missed the deadline because ...") still needs
both a `root cause` marker and a `fix` marker somewhere in the same
document; missing either is a hit. A document with no miss admission
needs no markers, so ordinary status reports are unaffected.

Hook point: plans/hq/report_log.py loads this module (../core/jobs/
ownership_scan.py) and refuses (exit 2, nothing logged) any report body
with hits -- the same refuse-before-delivery shape as its PREFIX and
REPEATED-WARNING gates. If this file is absent report_log warns and
continues (fail-open on a missing gate file only, never on a hit), so
landing report_log alone cannot brick every lane's reporting.
"""
import re
import sys

OWNERSHIP_PATTERNS = [
    (r"\b(?:that'?s|that is|this is|it'?s|it is)\s+on\s+me\b", "that's on me"),
    (r"\bmy\s+(?:miss|fault|mistake|error|bad)\b", "my miss/fault"),
    (r"\bI\s+failed\s+to\b", "I failed to"),
    (r"\bI\s+missed\b", "I missed"),
    (r"\bI\s+take\s+(?:full\s+)?responsibility\b", "I take responsibility"),
    (r"\bI\s+own\s+(?:this|that|the)\s+(?:miss|failure|mistake)\b", "I own this miss"),
    (r"\b(?:sorry|apologies|apologise|apologize)[, ]+my\b", "sorry, my ..."),
]
# First-person miss admissions that are allowed ONLY with root cause + fix.
MISS_PATTERNS = [
    (r"\bwe\s+missed\b", "we missed"),
    (r"\bwe\s+failed\s+to\b", "we failed to"),
    (r"\bour\s+(?:miss|mistake|error)\b", "our miss"),
]
PROHIBITION = re.compile(
    r"\b(?:never|no ownership|banned|forbidden|prohibited|C423)\b", re.I)
ROOT_CAUSE = re.compile(r"root[\s-]?cause", re.I)
FIX = re.compile(r"\bfix(?:ed|es)?\b|\bstructural fix\b|\bgate landed\b", re.I)


def _exempt(line, start):
    """True if the hit at `start` quotes/prohibits the phrase, not uses it."""
    before = line[:start]
    if PROHIBITION.search(before):
        return True
    # Phrase inside quotes: an odd number of quote chars before it and a
    # closing quote after it on the same line.
    for q in ('"', "“"):
        if before.count(q) % 2 == 1 and q in line[start:]:
            return True
    return False


def scan_text(text, name="<text>"):
    """[(file, line_no, pattern_label, line)] hits; [] means clean."""
    hits = []
    miss_lines = []
    for i, line in enumerate(text.splitlines(), 1):
        for pat, label in OWNERSHIP_PATTERNS:
            for m in re.finditer(pat, line, re.I):
                if not _exempt(line, m.start()):
                    hits.append((name, i, label, line.strip()))
        for pat, label in MISS_PATTERNS:
            for m in re.finditer(pat, line, re.I):
                if not _exempt(line, m.start()):
                    miss_lines.append((i, label, line.strip()))
    if miss_lines and not (ROOT_CAUSE.search(text) and FIX.search(text)):
        missing = [w for w, rx in (("root cause", ROOT_CAUSE), ("fix", FIX))
                   if not rx.search(text)]
        for i, label, line in miss_lines:
            hits.append((name, i,
                         f"{label} without {' + '.join(missing)} marker", line))
    return hits


def format_hits(hits):
    return "\n".join(f"{f}:{n}: ownership line ({label}) :: {line}"
                     for f, n, label, line in hits)


def selftest():
    bad = "[WAKEUP · X · STANDARD]\ndeviation 3. That's on me, sorry.\n"
    bad2 = "my miss on the review queue; I failed to mint ahead.\n"
    bad3 = "we missed the deadline again.\n"  # no root cause / fix markers
    clean = ("[WAKEUP · X · STANDARD]\ndeviation 3. Review queue stalled: "
             "root cause was the picker cap; fix landed in lane_wake.py "
             "(commit abc123), gate now refuses an empty reservoir.\n")
    clean2 = 'Rule C423: never write "that\'s on me" or "my miss" in a report.\n'
    clean3 = ("we missed the deadline. root cause: mint-ahead depth 0. "
              "fix: reservoir gate landed, commit def456.\n")
    cases = [("bad ownership line refused", bad, True),
             ("bad my-miss refused", bad2, True),
             ("bad miss without markers refused", bad3, True),
             ("clean root-cause+fix passes", clean, False),
             ("clean quoted rule passes", clean2, False),
             ("clean miss with markers passes", clean3, False)]
    failed = 0
    for label, text, want_hit in cases:
        hits = scan_text(text, label)
        ok = bool(hits) == want_hit
        print(f"{'PASS' if ok else 'FAIL'} {label}"
              + (f" -> {format_hits(hits)}" if hits else " -> clean"))
        failed += 0 if ok else 1
    print("ownership_scan selftest:", "PASS" if not failed else f"{failed} FAIL")
    return 1 if failed else 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv == ["--selftest"]:
        return selftest()
    if not argv:
        print(__doc__.split("Usage:")[1].split("Exit 0")[0].strip(),
              file=sys.stderr)
        return 2
    all_hits = []
    for path in argv:
        try:
            text = sys.stdin.read() if path == "-" else open(
                path, encoding="utf-8", errors="replace").read()
        except OSError as exc:
            print(f"ownership_scan: cannot read {path}: {exc}", file=sys.stderr)
            return 2
        all_hits += scan_text(text, "<stdin>" if path == "-" else path)
    if all_hits:
        print(format_hits(all_hits))
        print(f"ownership_scan: {len(all_hits)} hit(s) -- replace each with "
              f"root cause + structural fix landed (C423)", file=sys.stderr)
        return 1
    print("ownership_scan: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
