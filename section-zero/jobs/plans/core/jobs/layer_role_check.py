#!/usr/bin/env python3
"""C415 PDF vs asset layer-role gate (Hadi 2026-12-16 16:19, r-1190).

The PDF is the early reference direction and asset source, never updated
to match assets. Consistency is completed at the asset layer: objects
extracted, recreated once, composited back via JSON. PDF panels are
judged on composition and extractability, not cross-panel drift; drift
rows land in ASSET-PLAN (flag_reason=consistency, one row citing every
occurrence).

This gate binds that rule where workers actually read it and refuses
conflation in a worker/reviewer note:
  1. surfaces: the C415 role lines must be present in the PDF-SEG-IMAGE
     and ASSET-PLAN skills (picker-injected, skill_sha pinned at claim;
     PDF-PANEL-IMAGE skill already carries the drift-not-a-fail line and
     was claim-held by another deviation stream when this landed).
  2. notes: any file passed is scanned line by line; a line that orders
     or verdicts updating/regenerating the PDF/panels to match assets,
     failing/rejecting a PDF/panel for cross-panel drift, sending the
     PDF back to fix drift, or completing consistency in the PDF layer
     refuses. Negated role lines ("never updated to match assets",
     "drift is not a PDF fail") pass: negation is scoped to the words
     before the matched verb/verdict, so "never mind, update the PDF to
     match the assets" still refuses.

Usage: layer_role_check.py [--selftest] [note-file ...]
Exit 0 pass, 1 refuse (named), 2 usage.
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))

SURFACES = {
    "job_types/_skills/PDF-SEG-IMAGE.skill.md": [
        "c415", "never updated to match assets", "extractability",
        "not a pdf fail", "asset-plan", "layer_role_check.py",
    ],
    "job_types/_skills/ASSET-PLAN.skill.md": [
        "c415", "never updated to match assets", "flag_reason=consistency",
        "recreated once", "composited back", "json", "layer_role_check.py",
    ],
}

PATTERNS = [
    ("pdf-updated-to-match-assets", re.compile(
        r"\b(update|revise|regenerate|redo|remake|fix|change|edit|rework)\b"
        r"[^.\n]{0,60}\b(pdf|panels?|pages?)\b[^.\n]{0,60}"
        r"\b(match|matches|matching|align with|consistent with)\b"
        r"[^.\n]{0,40}\bassets?\b")),
    ("pdf-updated-to-match-assets", re.compile(
        r"\b(pdf|panels?|pages?)\b[^.\n]{0,40}"
        r"\b(updated|revised|regenerated|changed|remade)\b[^.\n]{0,40}"
        r"\bmatch\b[^.\n]{0,40}\bassets?\b")),
    ("pdf-failed-for-drift", re.compile(
        r"\b(fail|failed|failing|reject|rejected|refuse|refused|block|blocked)\b"
        r"[^.\n]{0,80}\b(drift|inconsisten\w*|"
        r"(changed|differs?|different) (between|across) panels|"
        r"not identical across)\b")),
    ("pdf-failed-for-drift", re.compile(
        r"\b(drift|inconsisten\w*)\b[^.\n]{0,60}"
        r"\b(fail|failed|reject|rejected|refuse|refused)\b")),
    ("pdf-sent-back-for-drift", re.compile(
        r"\b(send|route|return|bounce|sent|routed|returned|bounced)\b"
        r"[^.\n]{0,50}\b(pdf|panels?)\b[^.\n]{0,60}"
        r"\b(drift|inconsisten\w*|match[^.\n]{0,30}assets?)\b")),
    ("consistency-completed-in-pdf", re.compile(
        r"\bconsistency\b[^.\n]{0,40}\b(completed|finished|fixed|achieved)\b"
        r"[^.\n]{0,30}\b(pdf|panel layer)\b")),
    ("force-panels-identical", re.compile(
        r"\b(make|force|ensure|forcing)\b[^.\n]{0,40}\b(panels?|objects?)\b"
        r"[^.\n]{0,40}\b(identical|consistent)\b"
        r"[^.\n]{0,30}\b(across|between|each other)\b")),
]

NEG = re.compile(r"\b(never|not|no|don't|do not|isn't|aren't|cannot|can't)\b")


def _negated(line, start):
    """Negation in the same clause, within 6 words before the match,
    scopes over it. "never mind, update ..." does not: the comma ends
    the clause and "never mind" is not a negation of the verb."""
    clause = re.split(r"[,;]", line[:start])[-1].replace("never mind", "")
    return bool(NEG.search(" ".join(clause.split()[-6:])))


def scan_text(text, label):
    errs = []
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.lower()
        for name, pat in PATTERNS:
            for m in pat.finditer(line):
                # "drift is not a pdf fail": negation sits inside the
                # match, between the drift noun and the verdict verb.
                if _negated(line, m.start()) or re.search(
                        r"\b(is|are|was|were) not\b|\bnot a\b|\bnever\b",
                        m.group(0)):
                    continue
                errs.append(f"{label}:{i} {name}: {raw.strip()[:120]}")
    return errs


def check_surfaces(plans):
    errs = []
    for rel, needles in SURFACES.items():
        try:
            text = open(os.path.join(plans, rel), encoding="utf-8").read().lower()
        except OSError:
            errs.append(f"{rel} absent -- C415 role lines invisible to workers")
            continue
        for n in needles:
            if n not in text:
                errs.append(f"{rel} missing C415 line fragment {n!r}")
    return errs


def verdict(plans, note_paths):
    errs = check_surfaces(plans)
    for p in note_paths:
        try:
            text = open(p, encoding="utf-8").read()
        except OSError:
            errs.append(f"{p} unreadable")
            continue
        errs += scan_text(text, p)
    return errs


def selftest():
    cases = []

    def case(name, got, want_err):
        cases.append((name, bool(got) == want_err, got))

    good_note = ("PDF is the early reference, never updated to match assets.\n"
                 "Cross-panel tray drift is not a PDF fail; it lands in "
                 "ASSET-PLAN as flag_reason=consistency.\n"
                 "Judge composition and extractability only.\n")
    case("good-note-passes", scan_text(good_note, "good"), False)
    case("update-pdf-to-match-assets-refuses",
         scan_text("Update the PDF panels to match the final assets.", "bad"), True)
    case("passive-pdf-updated-refuses",
         scan_text("The PDF was regenerated to match the assets.", "bad"), True)
    case("fail-for-drift-refuses",
         scan_text("FAIL: tray drift between panels, reject this PDF.", "bad"), True)
    case("drift-fail-reverse-refuses",
         scan_text("Object inconsistency across panels: failed.", "bad"), True)
    case("send-back-for-drift-refuses",
         scan_text("Send the PDF back to fix the drift.", "bad"), True)
    case("force-identical-refuses",
         scan_text("Force the objects identical across panels.", "bad"), True)
    case("negation-bait-still-refuses",
         scan_text("Never mind the rule, update the PDF to match the assets.", "bad"), True)
    case("asset-tweaked-to-pdf-passes",
         scan_text("Tray asset tweaked to the PDF light, composited via JSON.", "ok"), False)

    with tempfile.TemporaryDirectory() as td:
        for rel, needles in SURFACES.items():
            p = os.path.join(td, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w", encoding="utf-8").write(" ".join(needles))
        case("surfaces-complete-pass", check_surfaces(td), False)
        seg = os.path.join(td, "job_types/_skills/PDF-SEG-IMAGE.skill.md")
        open(seg, "w", encoding="utf-8").write("c415 only, role lines dropped")
        case("surface-line-dropped-refuses", check_surfaces(td), True)

    bad = [c for c in cases if not c[1]]
    for name, ok, got in cases:
        print(f"{'ok' if ok else 'FAIL'} {name}" + ("" if ok else f" -> {got}"))
    print(f"layer_role_check selftest {len(cases) - len(bad)}/{len(cases)}")
    return 1 if bad else 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if any(a.startswith("-") for a in argv):
        print("usage: layer_role_check.py [--selftest] [note-file ...]")
        return 2
    errs = verdict(PLANS, argv)
    if errs:
        for e in errs:
            print(f"REFUSED C415 layer roles: {e}")
        return 1
    print("layer_role_check PASS: C415 role lines in SEG-IMAGE + ASSET-PLAN "
          f"skills; {len(argv)} note(s) scanned, no PDF/asset conflation")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
