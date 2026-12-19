#!/usr/bin/env python3
"""compartments_check — every unit 01..14 has its join files.

Noema n-3043 found: both gate flags (A1 unit-01 transcript, AC1 unit-04
compartment) are the same object — a unit whose join file is missing while
neighbours have it. This checker asserts completeness so the next one is
caught by code, not by review.

Per unit NN in 1..14:
  compartment  plans/context/compartments/unit-NN.json exists, parses,
               unit.id == "unit-NN", beats non-empty
  transcript   plans/context/units/unit-NN/TRANSCRIPT_LOCKED.md, or a
               TRANSCRIPT*.md whose head says LOCKED (unit-02's
               TRANSCRIPT_v1.md is headed LOCKED; canonical-name absence
               is reported as info, not a finding)

Checks (one JSON finding per line on stdout):
  C1 compartment-missing   no compartment file (AC1 shape)
  C2 compartment-bad       unparseable / wrong unit.id / no beats
  C3 transcript-missing    no locked transcript (A1 shape); canonical must be a
                           non-empty file, non-canonical head must say LOCKED
                           without NOT LOCKED/UNLOCKED (Noema n-3049)

Usage:
  python3 plans/core/checks/compartments_check.py [--plans DIR] [--units 1-14]
  python3 plans/core/checks/compartments_check.py --selftest   # planted failures

Exit: 0 no findings · 1 findings · 2 usage error.
Summary JSON on stderr.
"""
import argparse
import glob
import json
import os
import re
import sys
import tempfile

PLANS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def _no_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("duplicate JSON key: %r" % k)
        obj[k] = v
    return obj


def _reject_constant(name):
    # NaN/Infinity/-Infinity are Python json extensions, not strict JSON:
    # a compartment file carrying one fails JSON.parse in the player even
    # when both neighbours agree on the value (round-6 planted hole).
    raise ValueError("non-strict JSON constant: %s" % name)


def _reject_float(text):
    # 1e999 overflows to inf in Python json, bypassing parse_constant
    # (round-7 planted hole): non-finite numbers are not strict JSON.
    import math
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("non-finite JSON number: %s" % text)
    return value


def _reject_int(text):
    # 10^400 is a Python int but Infinity in JS / OverflowError in float
    # math (round-11 planted hole): bound to JS safe-integer range.
    value = int(text)
    if abs(value) > 2**53 - 1:
        raise ValueError("JSON integer outside JS safe range: %s" % text[:40])
    return value


def _strict_load(fh):
    return json.load(fh, object_pairs_hook=_no_dup_keys,
                     parse_constant=_reject_constant, parse_float=_reject_float,
                     parse_int=_reject_int)



_NEG_LOCKED = re.compile(
    r"\bNOT[-_\s]+(?:YET[-_\s]+|BEEN[-_\s]+)?LOCKED\b|\bUN[-_\s]?LOCKED\b"
    r"|\bNEVER[-_\s]+(?:BEEN[-_\s]+)?LOCKED\b|\bTO[-_\s]+BE[-_\s]+LOCKED\b"
    r"|\bNO[-_\s]+LONGER[-_\s]+LOCKED\b|\bISN'?T[-_\s]+LOCKED\b"
    r"|\bNOT[-_\s]+\w+[-_\s]+LOCKED\b", re.I)

# Affirmative gate (round-8, major L3xI4=12): negation regex alone was
# evadable 10 ways (DRAFT head, LOCKED: no, superseded, previously/was
# LOCKED, NOT.LOCKED, NOT LOCKED past line 20, LOCKED in dialogue).
# The first non-empty line must affirm LOCKED (real shape: "# Unit 3
# transcript \u2014 LOCKED by Hadi ...") and carry no draft/negation marker.
_DRAFT_MARKER = re.compile(
    r"\bDRAFT\b|\bSUPERSEDED\b|\bPREVIOUSLY\b|\bWAS\s+LOCKED\b"
    r"|\bLOCK\s+REMOVED\b|\bLOCKED\s*:\s*NO\b|\bNOW\s+(?:A\s+)?(?:DRAFT|OPEN)\b"
    r"|\bNOT\W{0,4}(?:YET\W{0,4})?LOCKED\b", re.I)



# Round-12: confusable skeleton — Cyrillic/Greek lookalikes fold to Latin
# before marker/kind/node comparisons (homoglyph NOT/DRАFT/TАRGET evaded).
_SKELETON = str.maketrans({
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K",
    "\u041c": "M", "\u041d": "H", "\u041e": "O", "\u0420": "P",
    "\u0421": "C", "\u0422": "T", "\u0425": "X", "\u0430": "a",
    "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0445": "x", "\u0443": "y", "\u0391": "A", "\u0392": "B",
    "\u0395": "E", "\u0397": "H", "\u0399": "I", "\u039a": "K",
    "\u039c": "M", "\u039d": "N", "\u039f": "O", "\u03a1": "P",
    "\u03a4": "T", "\u03a7": "X", "\u03bf": "o", "\u03c1": "p",
    "\u03c5": "u", "\u03c7": "x"})

_QUALIFIER = re.compile(
    r"\bPENDING\b|\bALMOST\b|\bNEARLY\b|\bREOPENED\b|\bDO NOT USE\b"
    r"|LOCKED\s*\?|\bIS IT LOCKED\b|\bNOT FINAL\b|\bAWAITING\b"
    r"|\bUNAPPROVED\b|\bPROVISIONAL\b|\bTENTATIVE\b|\bFOR REVIEW\b"
    r"|\bREVOKED\b|\bWITHDRAWN\b|\bFORMERLY\s+LOCKED\b"
    r"|\bONCE\s+LOCKED\b|\bLOCKED\s+NO\s+MORE\b", re.I)



def _beat_fold(bid):
    # Round-16: B001/b001, B001/B01 and B001/B001. are the same beat under
    # case/padding/trailing-punct drift; exact-string dup checks passed them.
    bid = re.sub(r"[._-]+$", "", bid.casefold())
    return re.sub(r"\d+$", lambda m: str(int(m.group())), bid)

def _affirms_locked(text, n=None):
    # Round-10 major: first-line-only was evadable by a line-2 reopen/
    # supersede note under a retained LOCKED header, qualifier forms
    # ("LOCKED pending approval", "almost LOCKED", "Is it LOCKED? No"),
    # dialogue LOCKED, and header-only files. Scan the head block
    # (first 20 lines) for markers, require the affirming line to be a
    # header/status line (starts with # or status:), and require a
    # non-empty body after it.
    # round-11/12: strip format chars, fold confusables, normalise curly
    # apostrophe — ZW/homoglyph/typographic keyword forms evaded markers.
    text = "".join(c for c in text if __import__("unicodedata").category(c) != "Cf")
    text = text.translate(_SKELETON).replace("\u2019", "'")
    lines = text.splitlines()
    head = "\n".join(lines[:20])
    # Round-12: qualifier scans the same head block as other markers (was
    # first-3), and header/status lines anywhere are scanned (a reopen note
    # after 20 filler lines evaded the head bound).
    headers = "\n".join(x for x in lines if re.match(r"\s*(#|status\s*:)", x, re.I))
    # Round-13: a plain meta line after the head block ("Note: this
    # transcript is NOT LOCKED anymore", line 25) evaded every scan.
    # Meta-prefixed / marker-initial lines anywhere are status, not dialogue.
    # Round-16: "**Note:** NOT LOCKED" and "Editor's note: ..." past the
    # head block evaded the meta scan (markdown emphasis / possessive).
    meta = "\n".join(x for x in lines if re.match(
        r"\s*(?:#|>|[-*+]\s*)?[*_]{0,2}(?:editor'?s\s+)?"
        r"(?:note|status|update|warning|attention|important"
        r"|reopened|superseded|unlocked|not\s+locked)\b", x, re.I))
    scan = head + "\n" + headers + "\n" + meta
    if _NEG_LOCKED.search(scan) or _DRAFT_MARKER.search(scan) \
            or _QUALIFIER.search(scan):
        return False
    for i, line in enumerate(lines):
        if line.strip():
            if not re.match(r"\s*(#|status\s*:)", line, re.I):
                return False
            if not re.search(r"(?<![-\w])LOCKED(?![-\w])", line, re.I):
                return False
            # Round-16: strikethrough / "LOCKED — no, not yet" / "temporarily
            # LOCKED for now" affirmed cleanly. Weak qualifiers checked on
            # the affirming line only, so dialogue "for now" cannot trip it.
            if re.search(r"~~[^~]*\bLOCKED\b|\bTEMPORARILY\b|\bFOR NOW\b"
                         r"|\bNOT YET\b|\bLOCKED\s*[\u2014\u2013,:-]\s*NO\b"
                         r"|\bLOCKED UNTIL\b", line, re.I):
                return False
            # Round-13: another unit's LOCKED transcript copied into this
            # unit's dir affirmed cleanly; a unit number named in the
            # affirming line must be this unit.
            # Round-16: "Units 3-4" (plural/range) and "U3" headers in
            # unit-01 evaded the singular unit-<n> test.
            if n is not None:
                named = [(int(a), int(b) if b else int(a)) for a, b in
                         re.findall(r"\bunits?[-\s]?(\d+)(?:\s*[-\u2013]\s*(\d+))?\b",
                                    line, re.I)]
                named += [(int(a), int(a)) for a in
                          re.findall(r"\bU(\d{1,2})\b", line)]
                if named and not any(lo <= n <= hi for lo, hi in named):
                    return False
            # r-2403 ruling: body under 10 words is a stub, not locked.
            # Round-16: an HTML comment alone supplied the 10 body words.
            body = re.sub(r"<!--.*?-->", " ", "\n".join(
                x for x in lines[i + 1:]
                if not re.match(r"\s*(#|status\s*:)", x, re.I)), flags=re.S)
            return len(re.findall(r"[A-Za-z]{2,}", body)) >= 10
    return False


def locked_transcript(plans, n):
    """Return (path, canonical, error) for the unit's locked transcript.

    r-2401 ruling 4: transcript UTF-8 BOM passes (utf-8-sig), UTF-16 is
    rejected everywhere and the decode error names the encoding instead
    of reporting a present file as C3 "transcript-missing"."""
    d = os.path.join(plans, "context", "units", "unit-%02d" % n)
    canonical = os.path.join(d, "TRANSCRIPT_LOCKED.md")
    if os.path.lexists(canonical) and not os.path.isfile(canonical):
        # Round-16: canonical as a directory fell through to a stale alt.
        return None, False, "TRANSCRIPT_LOCKED.md present but not a file"
    if os.path.isfile(canonical):
        try:
            with open(canonical, encoding="utf-8-sig") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            return None, False, "TRANSCRIPT_LOCKED.md present but unreadable as utf-8: %s" % exc
        # Canonical name is not proof: first line must affirm LOCKED.
        if _affirms_locked(text, n):
            return canonical, True, None
        # Round-12 major: canonical present but failing must not fall
        # through to a stale LOCKED-headed alternate in the same dir.
        return None, False, None
    error = None
    for path in sorted(glob.glob(os.path.join(d, "TRANSCRIPT*.md"))):
        if not os.path.isfile(path):
            continue
        # Round-16: TRANSCRIPT_NOT_LOCKED.md / TRANSCRIPT_DRAFT.md with a
        # LOCKED head affirmed; the filename is a status claim too.
        if re.search(r"NOT[_-]?LOCKED|UNLOCKED|DRAFT|SUPERSEDED|REVOKED|STALE|_OLD\b",
                     os.path.basename(path), re.I):
            continue
        try:
            with open(path, encoding="utf-8-sig") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            error = "%s present but unreadable as utf-8: %s" % (os.path.basename(path), exc)
            continue
        if _affirms_locked(text, n):
            return path, False, None
    return None, False, error


def check(plans, lo, hi):
    findings, info = [], []
    seen_beats = {}  # round-13: same beat id in non-neighbour units passed all
    for n in range(lo, hi + 1):
        uid = "unit-%02d" % n
        path = os.path.join(plans, "context", "compartments", uid + ".json")
        if not os.path.exists(path) or not os.path.isfile(path):
            findings.append({"unit": uid, "check": "C1 compartment-missing",
                             "value": "missing " + os.path.relpath(path, plans),
                             "expected": "compartment file present"})
        else:
            try:
                with open(path, encoding="utf-8") as fh:
                    doc = _strict_load(fh)
                # r-2401 ruling 3: never interpret a file whose format
                # identity was not verified (schema missing/wrong passed).
                if not isinstance(doc, dict) or doc.get("schema") != "compartments/3":
                    raise ValueError("schema=%r, want 'compartments/3'"
                                     % (doc.get("schema") if isinstance(doc, dict) else type(doc).__name__,))
                unit = doc["unit"]
                beats = unit.get("beats") if isinstance(unit, dict) else None
                if (not isinstance(unit, dict) or unit.get("id") != uid
                        or not isinstance(beats, list) or not beats
                        or any(not isinstance(b, dict)
                               or not isinstance(b.get("id"), str)
                               or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", b["id"]) for b in beats)  # round-12: homoglyph/ZW beat ids
                        or len({_beat_fold(b["id"]) for b in beats
                                if isinstance(b, dict)
                                and isinstance(b.get("id"), str)}) != len(beats)):
                    raise ValueError("unit.id=%r beats-shape=%s"
                                     % (unit.get("id") if isinstance(unit, dict) else None,
                                        type(beats).__name__))
                dup_global = [b["id"] for b in beats
                              if _beat_fold(b["id"]) in seen_beats]
                if dup_global:
                    raise ValueError("beat id(s) %s already in %s"
                                     % (dup_global,
                                        seen_beats[_beat_fold(dup_global[0])]))
                seen_beats.update({_beat_fold(b["id"]): uid for b in beats})
            except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError, json.JSONDecodeError) as exc:
                findings.append({"unit": uid, "check": "C2 compartment-bad",
                                 "value": str(exc),
                                 "expected": "parses, unit.id == %s, beats non-empty" % uid})
        tpath, canonical, terr = locked_transcript(plans, n)
        if tpath is None:
            findings.append({"unit": uid, "check": "C3 transcript-missing",
                             "value": terr or ("no TRANSCRIPT_LOCKED.md and no LOCKED-headed "
                                      "TRANSCRIPT*.md in context/units/%s/" % uid),
                             "expected": "locked transcript present"})
        elif not canonical:
            info.append({"unit": uid, "info": "locked transcript under non-canonical name",
                         "value": os.path.relpath(tpath, plans)})
    return findings, info


def _plant(root, n, compartment=True, transcript="canonical", bad=False):
    if compartment:
        d = os.path.join(root, "context", "compartments")
        os.makedirs(d, exist_ok=True)
        doc = ({"unit": {"id": "unit-99", "beats": []}} if bad else
               {"schema": "compartments/3",
                "unit": {"id": "unit-%02d" % n, "visual": {}, "beats": [{"id": "B001"}]}})
        with open(os.path.join(d, "unit-%02d.json" % n), "w") as fh:
            json.dump(doc, fh)
    if transcript:
        d = os.path.join(root, "context", "units", "unit-%02d" % n)
        os.makedirs(d, exist_ok=True)
        name, head = (("TRANSCRIPT_LOCKED.md", "# locked\none two three four five six seven eight nine ten eleven\n") if transcript == "canonical"
                      else ("TRANSCRIPT_v1.md", "# transcript v1 \u2014 LOCKED by Hadi\none two three four five six seven eight nine ten eleven\n"))
        with open(os.path.join(d, name), "w") as fh:
            fh.write(head)


def selftest():
    cases = []

    def run(name, setup, expect):
        with tempfile.TemporaryDirectory() as root:
            setup(root)
            findings, _ = check(root, 1, 1)
            got = sorted(f["check"].split()[0] for f in findings)
            cases.append((name, got == sorted(expect), got, sorted(expect)))

    run("complete unit passes", lambda r: _plant(r, 1), [])
    run("planted C1 compartment missing (AC1 shape)",
        lambda r: _plant(r, 1, compartment=False), ["C1"])
    run("planted C2 compartment bad",
        lambda r: _plant(r, 1, bad=True), ["C2"])
    run("planted C3 transcript missing (A1 shape)",
        lambda r: _plant(r, 1, transcript=None), ["C3"])
    run("LOCKED-headed TRANSCRIPT_v1 passes (unit-02 shape)",
        lambda r: _plant(r, 1, transcript="v1"), [])
    def not_locked(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_v9.md"), "w").write("# status: NOT LOCKED - draft, UNLOCKED\n")
    run("planted C3 NOT LOCKED head", not_locked, ["C3"])
    def empty_canonical(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").close()
    run("planted C3 empty canonical", empty_canonical, ["C3"])
    def ws_canonical(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write("   \n")
    run("planted C3 whitespace-only canonical", ws_canonical, ["C3"])
    def dir_canonical(r):
        _plant(r, 1, transcript=None)
        os.makedirs(os.path.join(r, "context", "units", "unit-01", "TRANSCRIPT_LOCKED.md"))
    run("planted C3 canonical is directory", dir_canonical, ["C3"])
    def beats_null(r):
        _plant(r, 1)
        path = os.path.join(r, "context", "compartments", "unit-01.json")
        doc = json.load(open(path)); doc["unit"]["beats"] = [None]
        json.dump(doc, open(path, "w"))
    run("planted C2 beats [null]", beats_null, ["C2"])
    def beats_str(r):
        _plant(r, 1)
        path = os.path.join(r, "context", "compartments", "unit-01.json")
        doc = json.load(open(path)); doc["unit"]["beats"] = "B001"
        json.dump(doc, open(path, "w"))
    run("planted C2 beats string", beats_str, ["C2"])
    def canonical_not_locked(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# status: NOT LOCKED - draft, do not use\nwords\n")
    run("planted C3 canonical NOT LOCKED head", canonical_not_locked, ["C3"])
    def canonical_draft_word(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# DRAFT - do not use\nwords\n")
    run("planted C3 canonical DRAFT head (round-8 major)", canonical_draft_word, ["C3"])
    def overflow_junk(r):
        _plant(r, 1)
        path = os.path.join(r, "context", "compartments", "unit-01.json")
        text = open(path).read().replace('"beats"', '"junk": 1e999, "beats"', 1)
        open(path, "w").write(text)
    run("planted C2 overflow 1e999 (round-8)", overflow_junk, ["C2"])
    def beatid_int_dup(r):
        _plant(r, 1)
        path = os.path.join(r, "context", "compartments", "unit-01.json")
        doc = json.load(open(path)); doc["unit"]["beats"] = [{"id": 123}, {"id": 123}]
        json.dump(doc, open(path, "w"))
    run("planted C2 beat id int/duplicate", beatid_int_dup, ["C2"])
    def canonical_lower_not_locked(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# not locked - draft\nwords\n")
    run("planted C3 canonical lowercase not locked", canonical_lower_not_locked, ["C3"])
    def beatid_whitespace(r):
        _plant(r, 1)
        path = os.path.join(r, "context", "compartments", "unit-01.json")
        doc = json.load(open(path)); doc["unit"]["beats"] = [{"id": " "}]
        json.dump(doc, open(path, "w"))
    run("planted C2 beat id whitespace", beatid_whitespace, ["C2"])
    def not_locked_hyphen(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_v9.md"), "w").write("# status: NOT-LOCKED draft\n")
    run("planted C3 NOT-LOCKED hyphen head", not_locked_hyphen, ["C3"])
    def neg_variants(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write("# UN-LOCKED draft\nwords\n")
    run("planted C3 canonical UN-LOCKED head", neg_variants, ["C3"])
    def not_yet(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write("# not yet locked\nwords\n")
    run("planted C3 canonical not-yet-locked head", not_yet, ["C3"])
    def locked_out(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_v9.md"), "w").write("# LOCKED-OUT of edit bay\n")
    run("planted C3 LOCKED-OUT head", locked_out, ["C3"])
    def dup_key(r):
        _plant(r, 1)
        path = os.path.join(r, "context", "compartments", "unit-01.json")
        open(path, "w").write('{"unit": {"id": "unit-99", "beats": [{"id": "B001"}]},'
                              ' "unit": {"id": "unit-01", "beats": [{"id": "B001"}]}}')
    run("planted C2 duplicate JSON key", dup_key, ["C2"])
    def nonstrict(r):
        _plant(r, 1)
        path = os.path.join(r, "context", "compartments", "unit-01.json")
        doc = json.load(open(path)); doc["unit"]["beats"][0]["at"] = float("nan")
        json.dump(doc, open(path, "w"))
    run("planted C2 non-strict NaN in beats", nonstrict, ["C2"])
    def no_longer(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write("# no longer locked - reopened\nwords\n")
    run("planted C3 canonical no-longer-locked head", no_longer, ["C3"])
    def line6_not_locked(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# transcript\n\nunit one\ndraft\nstatus below\nNOT LOCKED\nwords\n")
    run("planted C3 canonical NOT LOCKED on line 6", line6_not_locked, ["C3"])
    def deep_nest(r):
        _plant(r, 1)
        path = os.path.join(r, "context", "compartments", "unit-01.json")
        open(path, "w").write('{"unit": ' + "[" * 5000 + "]" * 5000 + "}")
    run("planted C2 deep nesting no traceback", deep_nest, ["C2"])
    def locked_then_reopened(r):
        _plant(r, 1)
        d = os.path.join(r, "context", "units", "unit-01")
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# LOCKED\n# NOT LOCKED - reopened, DRAFT, do not use\nwords\n")
    run("planted C3 LOCKED then reopened line2", locked_then_reopened, ["C3"])
    def locked_pending(r):
        _plant(r, 1)
        d = os.path.join(r, "context", "units", "unit-01")
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# LOCKED pending Hadi approval - not final\nwords\n")
    run("planted C3 LOCKED pending approval", locked_pending, ["C3"])
    def locked_no_body(r):
        _plant(r, 1)
        d = os.path.join(r, "context", "units", "unit-01")
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write("# LOCKED\n\n\n")
    run("planted C3 LOCKED header only no body", locked_no_body, ["C3"])
    def zw_split_not_locked(r):
        _plant(r, 1)
        d = os.path.join(r, "context", "units", "unit-01")
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# LOCKED\n# NOT LOCK\u200bED\nwords\n")
    run("planted C3 ZW-split NOT LOCKED line2 (round-11)", zw_split_not_locked, ["C3"])
    def bom_legit_locked(r):
        _plant(r, 1)
        d = os.path.join(r, "context", "units", "unit-01")
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "\ufeff# LOCKED\none two three four five six seven eight nine ten eleven\n")
    run("good BOM before LOCKED header passes (round-11)", bom_legit_locked, [])
    def huge_int(r):
        _plant(r, 1)
        path = os.path.join(r, "context", "compartments", "unit-01.json")
        data = open(path).read().replace('"schema": "compartments/3"',
                                         '"schema": "compartments/3", "junk": 1' + "0" * 400)
        open(path, "w").write(data)
    run("planted C2 huge int 10^400 (round-11)", huge_int, ["C2"])
    def canonical_negated_stale_alt(r):
        _plant(r, 1)
        d = os.path.join(r, "context", "units", "unit-01")
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write("# NOT LOCKED draft\nwords\n")
        open(os.path.join(d, "TRANSCRIPT_v1.md"), "w").write("# LOCKED\nwords\n")
    run("planted C3 canonical negated, stale alt (round-12)", canonical_negated_stale_alt, ["C3"])
    def homoglyph_not_locked(r):
        _plant(r, 1)
        d = os.path.join(r, "context", "units", "unit-01")
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write("# LOCKED\n# N\u041eT LOCKED\nwords\n")
    run("planted C3 homoglyph NOT LOCKED (round-12)", homoglyph_not_locked, ["C3"])
    def qualifier_line5(r):
        _plant(r, 1)
        d = os.path.join(r, "context", "units", "unit-01")
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write("# LOCKED\na\nb\nc\n# pending approval\nwords\n")
    run("planted C3 qualifier line 5 (round-12)", qualifier_line5, ["C3"])
    def wrong_unit_header(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# Unit 99 transcript \u2014 LOCKED by Hadi\nwords words words\n")
    run("planted C3 wrong-unit LOCKED header (round-13)", wrong_unit_header, ["C3"])
    def meta_neg_late(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# Unit 1 transcript \u2014 LOCKED\n" + "word " * 40 + "\n"
            + "filler line of transcript\n" * 25
            + "Note: this transcript is NOT LOCKED anymore.\n")
    run("planted C3 meta NOT LOCKED line 25+ (round-13)", meta_neg_late, ["C3"])
    def revoked_head(r):
        _plant(r, 1, transcript=None)
        d = os.path.join(r, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# transcript \u2014 LOCKED, revoked yesterday\nwords words\n")
    run("planted C3 LOCKED revoked head (round-13)", revoked_head, ["C3"])
    def dup_beat_global(r):
        for n, b in [(1, "B001"), (2, "B002"), (3, "B001")]:
            _plant(r, n)
            p = os.path.join(r, "context", "compartments", "unit-%02d.json" % n)
            doc = json.load(open(p)); doc["unit"]["beats"] = [{"id": b}]
            json.dump(doc, open(p, "w"))
        findings, _ = check(r, 1, 3)
        got = sorted(f["check"].split()[0] for f in findings)
        cases.append(("planted C2 dup beat unit1+unit3 (round-13)",
                      got == ["C2"], got, ["C2"]))
    with tempfile.TemporaryDirectory() as _r:
        dup_beat_global(_r)
    run("planted C1+C3 both missing",
        lambda r: _plant(r, 1, compartment=False, transcript=None), ["C1", "C3"])

    def stub_transcript(root):
        _plant(root, 1, transcript=None)
        d = os.path.join(root, "context", "units", "unit-01")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "w").write(
            "# locked\nonly two words here\n")
    run("planted C3 stub transcript <10 words (r-2403)", stub_transcript, ["C3"])


    def schema_missing(root):
        _plant(root, 1)
        p = os.path.join(root, "context", "compartments", "unit-01.json")
        doc = json.load(open(p)); del doc["schema"]; json.dump(doc, open(p, "w"))
    run("planted C2 schema missing (round-15, r-2401)", schema_missing, ["C2"])
    def schema_wrong(root):
        _plant(root, 1)
        p = os.path.join(root, "context", "compartments", "unit-01.json")
        doc = json.load(open(p)); doc["schema"] = "compartments/2"; json.dump(doc, open(p, "w"))
    run("planted C2 schema wrong version (round-15, r-2401)", schema_wrong, ["C2"])
    def transcript_utf16(root):
        _plant(root, 1, transcript=None)
        d = os.path.join(root, "context", "units", "unit-01"); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "wb").write(
            "# locked\none two three four five six seven eight nine ten eleven\n".encode("utf-16"))
    run("planted C3 transcript utf-16 named (round-15, r-2401)", transcript_utf16, ["C3"])
    def transcript_bom(root):
        _plant(root, 1, transcript=None)
        d = os.path.join(root, "context", "units", "unit-01"); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TRANSCRIPT_LOCKED.md"), "wb").write(
            b"\xef\xbb\xbf# locked\none two three four five six seven eight nine ten eleven\n")
    run("transcript utf-8 BOM passes (round-15, r-2401)", transcript_bom, [])


    # Round-16 plants (all exit 0 before the fix).
    def _r16_transcript(text, name="TRANSCRIPT_LOCKED.md", beats=None):
        def setup(root):
            _plant(root, 1, transcript=None)
            if beats is not None:
                p = os.path.join(root, "context", "compartments", "unit-01.json")
                doc = json.load(open(p))
                doc["unit"]["beats"] = [{"id": b} for b in beats]
                json.dump(doc, open(p, "w"))
            d = os.path.join(root, "context", "units", "unit-01")
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, name), "w").write(text)
        return setup
    _r16_body = "one two three four five six seven eight nine ten eleven\n"
    _r16_good = "# Unit 1 transcript \u2014 LOCKED by Hadi\n" + _r16_body
    _r16_filler = "".join("filler line %d with several plain words here\n" % i
                          for i in range(24))
    run("planted C3 bold-meta NOT LOCKED line25+ (round-16)",
        _r16_transcript(_r16_good + _r16_filler
                        + "**Note:** this transcript is NOT LOCKED anymore\n"), ["C3"])
    run("planted C3 editor-note NOT LOCKED line25+ (round-16)",
        _r16_transcript(_r16_good + _r16_filler
                        + "Editor's note: this is NOT LOCKED anymore\n"), ["C3"])
    run("planted C3 strikethrough LOCKED header (round-16)",
        _r16_transcript("# Unit 1 transcript \u2014 ~~LOCKED~~ by Hadi\n" + _r16_body), ["C3"])
    run("planted C3 LOCKED no-not-yet header (round-16)",
        _r16_transcript("# Unit 1 transcript \u2014 LOCKED \u2014 no, not yet\n" + _r16_body), ["C3"])
    run("planted C3 temporarily LOCKED header (round-16)",
        _r16_transcript("# Unit 1 transcript \u2014 temporarily LOCKED for now\n" + _r16_body), ["C3"])
    run("planted C3 wrong-unit Units 3-4 header (round-16)",
        _r16_transcript("# Units 3-4 transcript \u2014 LOCKED by Hadi\n" + _r16_body), ["C3"])
    run("planted C3 wrong-unit U3 header (round-16)",
        _r16_transcript("# U3 transcript \u2014 LOCKED by Hadi\n" + _r16_body), ["C3"])
    run("planted C3 alt TRANSCRIPT_NOT_LOCKED affirming (round-16)",
        _r16_transcript(_r16_good, name="TRANSCRIPT_NOT_LOCKED.md"), ["C3"])
    def canon_dir_alt(root):
        _r16_transcript(_r16_good, name="TRANSCRIPT_v1.md")(root)
        os.makedirs(os.path.join(root, "context", "units", "unit-01",
                                 "TRANSCRIPT_LOCKED.md"))
    run("planted C3 canonical dir + stale alt (round-16)", canon_dir_alt, ["C3"])
    run("planted C2 beat case-dup B001+b001 (round-16)",
        _r16_transcript(_r16_good, beats=["B001", "b001"]), ["C2"])
    run("planted C3 body only HTML comment (round-16)",
        _r16_transcript("# Unit 1 transcript \u2014 LOCKED\n<!-- "
                        + _r16_body.strip() + " -->\n"), ["C3"])

    failed = 0
    for name, ok, got, want in cases:
        print("%s %s (got %s, want %s)" % ("PASS" if ok else "FAIL", name, got, want))
        failed += 0 if ok else 1
    print("selftest: %d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plans", default=PLANS)
    ap.add_argument("--units", default="1-14", help="range LO-HI inclusive")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    try:
        lo, hi = (int(x) for x in args.units.split("-"))
        if lo < 1 or hi < lo:
            raise ValueError("units range %s checks no units" % args.units)
    except ValueError:
        print("compartments_check: bad --units %r" % args.units, file=sys.stderr)
        return 2
    findings, info = check(args.plans, lo, hi)
    for f in findings:
        print(json.dumps(f))
    print(json.dumps({"summary": {"units_checked": hi - lo + 1,
                                   "findings": len(findings), "info": info}}),
          file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
