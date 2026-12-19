#!/usr/bin/env python3
"""target_lead_check — TARGET pulses must sit in the beat frame, not the take frame.

Noema B032 recurrence gate (n-3043, 2026-12-18): B032 lead_s=0.57 is the
measured take placement; its two TARGET pulses carried take-local `at`
(0.15, 1.353) instead of beat-local (0.72, 1.923), so they fire 0.55 s
before their words. Fix shape: add lead to `at`, never edit lead_s.
This checker makes that convention break impossible to reintroduce silently.

Data: plans/context/compartments/unit-NN.json, units 1-8. A TARGET pulse is
any dict {"kind": "TARGET", "at": <beat-local seconds>, "word": "B032.w01"}
anywhere under a beat (not only beat.visual — a misplaced pulse is still a
pulse; value-validation fix, Noema n-3049). Word t0 is take-local (audio.words.items); the voice
starts at audio.lead_s in the beat frame, so a correct pulse satisfies:
  at >= lead_s            (never before the voice starts)
  |(at - lead_s) - t0| <= tol
Default tol 0.20 s: largest legit |diff| on current data is 0.146 s (B024);
the B032 break is 0.55 s. Override with --tol.

Checks (one JSON finding per line on stdout):
  T1 at-before-lead    at < lead_s
  T2 at-word-mismatch  |(at - lead_s) - t0| > tol
  T3 word-unresolved   pulse word id not in the beat's word items
  T4 at-not-numeric    pulse at missing/not a number (cannot be checked)
  T5 lead-missing      beat has TARGET pulses but no audio.lead_s
  T6 unit-file-missing compartment file absent (coverage gap, e.g. unit-04)
  T7 word-t0-invalid   word t0 missing/not a finite non-bool number

Usage:
  python3 plans/core/checks/target_lead_check.py [--plans DIR] [--units 1-8] [--tol 0.20]
  python3 plans/core/checks/target_lead_check.py --selftest   # planted failures

Exit: 0 no findings · 1 findings · 2 usage/unreadable data.
Summary JSON (incl. TARGET count per unit) on stderr.
"""
import argparse
import json
import math
import os
import re
import sys
import tempfile

PLANS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EPS = 1e-9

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



def _finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)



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
    "\u03c5": "u", "\u03c7": "x",
    # Round-16: small-caps lookalikes (\u1d1b\u1d00\u0280\u0262\u1d07\u1d1b) evaded kind norm.
    "\u1d00": "A", "\u0299": "B", "\u1d04": "C", "\u1d05": "D",
    "\u1d07": "E", "\u0262": "G", "\u029c": "H", "\u026a": "I",
    "\u1d0a": "J", "\u1d0b": "K", "\u029f": "L", "\u1d0d": "M",
    "\u0274": "N", "\u1d0f": "O", "\u1d18": "P", "\u0280": "R",
    "\u0455": "S", "\u1d1b": "T", "\u1d1c": "U", "\u1d20": "V",
    "\u1d21": "W", "\u028f": "Y", "\u1d22": "Z"})


def _beat_fold(bid):
    # Round-16: B001/b001, B001/B01 and B001/B001. are the same beat under
    # case/padding/trailing-punct drift; exact-string dup checks passed them.
    bid = re.sub(r"[._-]+$", "", bid.casefold())
    return re.sub(r"\d+$", lambda m: str(int(m.group())), bid)

def _kind_norm(kind):
    # Round-12: NFKC + format/combining strip + confusable fold, so
    # fullwidth/homoglyph/soft-hyphen/combining TARGET forms still count.
    import unicodedata
    k = unicodedata.normalize("NFKD", kind.strip())
    k = "".join(c for c in k if unicodedata.category(c) not in ("Cf", "Mn", "Me"))
    # Round-13: separator forms (T.A.R.G.E.T, -TARGET, NBSP-split) evaded
    # the prefix test; fail-safe counting (r-2396 TARGETED) extends to them.
    return re.sub(r"[^A-Z0-9]", "", k.translate(_SKELETON).upper())


def _is_target_kind(kind):
    # Round-16: suffix forms (ARROW_TARGET, VISUAL-TARGET) and list kind
    # (["TARGET"]) evaded the prefix test; negated forms stay excluded.
    kinds = kind if isinstance(kind, list) else [kind]
    for k in kinds:
        if not isinstance(k, str):
            continue
        norm = _kind_norm(k)
        if norm.startswith(("NONTARGET", "NOTTARGET", "ANTITARGET")):
            continue
        if norm.startswith("TARGET") or norm.endswith("TARGET"):
            return True
    return False


def pulses(obj):
    """Yield every TARGET pulse dict under obj (iterative: round-16 deep
    nesting outside a beat raised RecursionError out of check())."""
    stack = [obj]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            if _is_target_kind(cur.get("kind")):
                yield cur
            stack.extend(cur.values())
        elif isinstance(cur, list):
            stack.extend(cur)


def check(plans, lo, hi, tol):
    findings, counts = [], {}
    seen_beats = {}  # round-16: same beat in two units passed target
    for n in range(lo, hi + 1):
        uid = "unit-%02d" % n
        path = os.path.join(plans, "context", "compartments", uid + ".json")
        if not os.path.isfile(path):
            counts[uid] = None
            findings.append({"unit": uid, "check": "T6 unit-file-missing",
                             "value": "missing " + os.path.relpath(path, plans),
                             "expected": "compartment file present"})
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                doc = _strict_load(fh)
            # r-2401 ruling 3: schema identity verified before interpretation.
            if not isinstance(doc, dict) or doc.get("schema") != "compartments/3":
                raise ValueError("schema=%r, want 'compartments/3'"
                                 % (doc.get("schema") if isinstance(doc, dict) else type(doc).__name__,))
            unit = doc["unit"]
        except (ValueError, KeyError, TypeError, OSError, RecursionError) as exc:
            counts[uid] = None
            findings.append({"unit": uid, "check": "T9 unit-shape-bad",
                             "value": "unreadable compartment: %s" % exc,
                             "expected": "strict JSON, no duplicate keys"})
            continue
        counts[uid] = 0
        # Round-12: a TARGET pulse outside any beat is invisible to the
        # beat-scoped scan; any such pulse is itself a finding (T13).
        # Round-16: doc-level pulse (beside "unit") was outside that scan.
        if isinstance(unit, dict):
            outside = [{k: v for k, v in unit.items() if k != "beats"},
                       {k: v for k, v in doc.items() if k != "unit"}]
            for p in pulses(outside):
                counts[uid] += 1
                findings.append({"unit": uid, "beat": None, "word": p.get("word"),
                                 "at": p.get("at"),
                                 "check": "T13 pulse-outside-beat",
                                 "value": "TARGET pulse not under any beat",
                                 "expected": "pulses live under their beat"})
        beats = unit.get("beats") if isinstance(unit, dict) else None
        if (not isinstance(unit, dict) or unit.get("id") != uid
                or not isinstance(beats, list) or not beats
                or any(not isinstance(b, dict) or not isinstance(b.get("id"), str)
                       or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", b["id"]) for b in beats)  # round-12: trailing-space/homoglyph beat id
                or len({_beat_fold(b["id"]) for b in beats}) != len(beats)
                or any(_beat_fold(b["id"]) in seen_beats for b in beats)):
            findings.append({"unit": uid, "check": "T9 unit-shape-bad",
                             "value": "unit.id/beats malformed",
                             "expected": "unit.id == %s, beats non-empty dicts with id" % uid})
            continue
        seen_beats.update({_beat_fold(b["id"]): uid for b in beats})
        for beat in beats:
            try:
                found = list(pulses(beat))
                counts[uid] += len(found)
                if not found:
                    continue
                audio = beat.get("audio") or {}
                lead = audio.get("lead_s")
                items = (audio.get("words") or {}).get("items", [])
                words = {w["id"]: w for w in items}
                dup_words = len(words) != len(items)
                seen_pulses = set()
                for p in found:
                    key = p.get("word")  # (beat, word): same word twice at any at is a double-fire
                    if key in seen_pulses:
                        findings.append({"unit": uid, "beat": beat["id"],
                                         "word": p.get("word"), "at": p.get("at"),
                                         "check": "T12 duplicate-pulse",
                                         "value": "same word TARGET pulse twice in beat",
                                         "expected": "one pulse per word per beat"})
                        continue
                    seen_pulses.add(key)
                    base = {"unit": uid, "beat": beat["id"], "word": p.get("word"),
                            "at": p.get("at"), "lead_s": lead}
                    if dup_words:
                        findings.append({**base, "check": "T8 duplicate-word-id",
                                         "value": "words.items ids not unique",
                                         "expected": "unique word ids per beat"})
                        continue
                    if not _finite(p.get("at")) or p["at"] < 0 or p["at"] > 3600:  # round-12: absurd-time cap
                        findings.append({**base, "check": "T4 at-not-numeric",
                                         "value": p.get("at"),
                                         "expected": "numeric beat-local at"})
                        continue
                    if not _finite(lead) or lead < 0 or lead > 3600:
                        findings.append({**base, "check": "T5 lead-missing",
                                         "value": lead, "expected": "audio.lead_s present"})
                        continue
                    if p["at"] < lead - EPS:
                        findings.append({**base, "check": "T1 at-before-lead",
                                         "value": round(p["at"] - lead, 3),
                                         "expected": "at >= lead_s"})
                    if not (isinstance(p.get("word"), str)
                            and re.fullmatch(re.escape(beat["id"]) + r"\.w\d+", p["word"])):
                        findings.append({**base, "check": "T11 word-beat-prefix-mismatch",
                                         "value": p.get("word"),
                                         "expected": "word id prefixed by beat id %s" % beat["id"]})
                        continue
                    w = words.get(p.get("word"))
                    if w is None:
                        findings.append({**base, "check": "T3 word-unresolved",
                                         "value": p.get("word"),
                                         "expected": "word id in beat audio.words.items"})
                        continue
                    if not _finite(w.get("t0")) or w["t0"] < 0 or w["t0"] > 3600:
                        findings.append({**base, "check": "T7 word-t0-invalid",
                                         "value": w.get("t0"),
                                         "expected": "finite numeric word t0"})
                        continue
                    diff = (p["at"] - lead) - w["t0"]
                    if abs(diff) > tol:
                        findings.append({**base, "check": "T2 at-word-mismatch",
                                         "value": round(diff, 3), "word_t0": w["t0"],
                                         "expected": "|(at-lead_s)-t0| <= %s" % tol})
            except (KeyError, TypeError, AttributeError, IndexError, RecursionError) as exc:
                findings.append({"unit": uid, "beat": beat.get("id"),
                                 "check": "T10 beat-unreadable", "value": str(exc),
                                 "expected": "audio/words shape readable per beat"})
    return findings, counts


def _write_unit(root, n, beats):
    d = os.path.join(root, "context", "compartments")
    os.makedirs(d, exist_ok=True)
    doc = {"schema": "compartments/3",
           "unit": {"id": "unit-%02d" % n, "visual": {}, "beats": beats}}
    with open(os.path.join(d, "unit-%02d.json" % n), "w") as fh:
        json.dump(doc, fh)


def _beat(lead, pulse):
    return {"id": "B001",
            "audio": {"lead_s": lead,
                      "words": {"items": [{"id": "B001.w01", "w": "The", "t0": 0.133}]}},
            "visual": {"layers": [{"id": "x", "pulse": pulse}]}}


def selftest():
    cases = []

    def run(name, setup, expect):
        with tempfile.TemporaryDirectory() as root:
            setup(root)
            findings, _ = check(root, 1, 1, 0.20)
            got = sorted(f["check"].split()[0] for f in findings)
            cases.append((name, got == sorted(expect), got, sorted(expect)))

    # B032 shape: lead 0.57, take-local at 0.15 for word t0 0.133.
    run("planted T1+T2 take-local at (B032 shape)",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": 0.15,
                                                  "word": "B001.w01"})]),
        ["T1", "T2"])
    run("good beat-local at passes",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": 0.72,
                                                  "word": "B001.w01"})]),
        [])
    run("planted T2 mismatch only",
        lambda r: _write_unit(r, 1, [_beat(0.10, {"kind": "TARGET", "at": 1.50,
                                                  "word": "B001.w01"})]),
        ["T2"])
    run("planted T3 unresolved word",
        lambda r: _write_unit(r, 1, [_beat(0.10, {"kind": "TARGET", "at": 0.25,
                                                  "word": "B001.w99"})]),
        ["T3"])
    run("planted T4 non-numeric at",
        lambda r: _write_unit(r, 1, [_beat(0.10, {"kind": "TARGET", "at": "soon",
                                                  "word": "B001.w01"})]),
        ["T4"])
    run("planted T5 lead missing",
        lambda r: _write_unit(r, 1, [_beat(None, {"kind": "TARGET", "at": 0.25,
                                                  "word": "B001.w01"})]),
        ["T5"])
    run("planted T6 unit file missing", lambda r: None, ["T6"])
    run("planted T4 bare TARGET no at/word",
        lambda r: _write_unit(r, 1, [_beat(0.10, {"kind": "TARGET"})]), ["T4"])
    run("planted T9 NaN at (non-strict JSON)",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": float("nan"),
                                                  "word": "B001.w01"})]), ["T9"])
    run("planted T4 bool at",
        lambda r: _write_unit(r, 1, [_beat(0.867, {"kind": "TARGET", "at": True,
                                                   "word": "B001.w01"})]), ["T4"])
    run("planted T9 NaN lead (non-strict JSON)",
        lambda r: _write_unit(r, 1, [_beat(float("nan"), {"kind": "TARGET", "at": 0.72,
                                                          "word": "B001.w01"})]), ["T9"])
    run("planted T4 negative lead/at consistent",
        lambda r: _write_unit(r, 1, [_beat(-0.57, {"kind": "TARGET", "at": -0.437,
                                                   "word": "B001.w01"})]),
        ["T4"])
    def dup_word(r):
        b = _beat(0.57, {"kind": "TARGET", "at": 0.703, "word": "B001.w01"})
        b["audio"]["words"]["items"].insert(0, {"id": "B001.w01", "t0": 9.9})
        _write_unit(r, 1, [b])
    run("planted T8 duplicate word id", dup_word, ["T8"])
    run("planted T1+T2 kind lowercase typo still counted",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "target", "at": 0.15,
                                                  "word": "B001.w01"})]),
        ["T1", "T2"])
    run("planted T1+T2 kind TARGET_PULSE drift still counted",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET_PULSE", "at": 0.15,
                                                  "word": "B001.w01"})]),
        ["T1", "T2"])
    def audio_string(r):
        b = _beat(0.57, {"kind": "TARGET", "at": 0.72, "word": "B001.w01"})
        b["audio"] = "oops"
        _write_unit(r, 1, [b])
    run("planted T10 audio string per-beat finding", audio_string, ["T10"])
    run("planted T9 beats empty",
        lambda r: _write_unit(r, 1, []), ["T9"])
    def outside_visual(r):
        b = _beat(0.57, {"kind": "TARGET", "at": 0.72, "word": "B001.w01"})
        b["pulse"] = b["visual"]["layers"][0].pop("pulse")
        b["pulse"]["at"] = 0.15
        _write_unit(r, 1, [b])
    run("planted T1+T2 pulse outside visual", outside_visual, ["T1", "T2"])

    def nonstrict_elsewhere(r):
        b = _beat(0.57, {"kind": "TARGET", "at": 0.72, "word": "B001.w01"})
        b["visual"]["carry"] = float("inf")
        _write_unit(r, 1, [b])
    run("planted T9 Infinity outside pulse", nonstrict_elsewhere, ["T9"])
    def dup_key(r):
        _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": 0.72,
                                        "word": "B001.w01"})])
        p = os.path.join(r, "context", "compartments", "unit-01.json")
        txt = open(p).read()
        open(p, "w").write('{"unit": {"id": "unit-99", "beats": []},' + txt[1:])
    run("planted T9 duplicate JSON key", dup_key, ["T9"])
    def dup_beat(r):
        b = _beat(0.57, {"kind": "TARGET", "at": 0.72, "word": "B001.w01"})
        _write_unit(r, 1, [b, dict(b)])
    run("planted T9 duplicate beat id", dup_beat, ["T9"])
    def deep_nest(r):
        _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": 0.72, "word": "B001.w01"})])
        p = os.path.join(r, "context", "compartments", "unit-01.json")
        open(p, "w").write('{"unit": ' + "[" * 5000 + "]" * 5000 + "}")
    run("planted T9 deep nesting no traceback", deep_nest, ["T9"])
    def dup_pulse(r):
        b = _beat(0.57, {"kind": "TARGET", "at": 0.72, "word": "B001.w01"})
        b["visual"]["layers"].append({"id": "y", "pulse":
            {"kind": "TARGET", "at": 0.72, "word": "B001.w01"}})
        _write_unit(r, 1, [b])
    run("planted T12 duplicate pulse same beat", dup_pulse, ["T12"])
    run("planted T11 word without dot prefix",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": 0.72,
                                                  "word": "w01"})]), ["T11"])
    def beat_id_dot(r):
        b = {"id": "B001.5",
             "audio": {"lead_s": 0.57, "words": {"items":
                 [{"id": "B001.5.w01", "w": "The", "t0": 0.133}]}},
             "visual": {"layers": [{"id": "x", "pulse":
                 {"kind": "TARGET", "at": 0.72, "word": "B001.5.w01"}}]}}
        _write_unit(r, 1, [b])
    run("good beat id with dot passes T11", beat_id_dot, [])
    def homoglyph_kind(r):
        _write_unit(r, 1, [_beat(0.57, {"kind": "T\u0410RGET", "at": 0.15,
                                        "word": "B001.w01"})])
    run("planted T1+T2 homoglyph kind (round-12)", homoglyph_kind, ["T1", "T2"])
    def pulse_outside_beat(r):
        _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": 0.72,
                                        "word": "B001.w01"})])
        p = os.path.join(r, "context", "compartments", "unit-01.json")
        doc = json.load(open(p))
        doc["unit"]["visual"] = {"layers": [{"pulse":
            {"kind": "TARGET", "at": 0.15, "word": "B001.w01"}}]}
        json.dump(doc, open(p, "w"))
    run("planted T13 pulse outside beat (round-12)", pulse_outside_beat, ["T13"])
    def absurd_time(r):
        b = _beat(1e308, {"kind": "TARGET", "at": 1e308, "word": "B001.w01"})
        b["audio"]["words"]["items"][0]["t0"] = 0
        _write_unit(r, 1, [b])
    run("planted T4 absurd at/lead (round-12)", absurd_time, ["T4"])
    run("planted T1+T2 kind TARGETED counted (r-2396)",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "TARGETED", "at": 0.15,
                                                  "word": "B001.w01"})]),
        ["T1", "T2"])
    run("planted T1+T2 kind separator-split counted (round-13)",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "T\u00a0ARGET", "at": 0.15,
                                                  "word": "B001.w01"})]),
        ["T1", "T2"])

    def schema_wrong(r):
        _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": 0.72, "word": "B001.w01"})])
        p = os.path.join(r, "context", "compartments", "unit-01.json")
        doc = json.load(open(p)); doc["schema"] = "other/9"; json.dump(doc, open(p, "w"))
    run("planted T9 schema wrong (round-15, r-2401)", schema_wrong, ["T9"])


    # Round-16 plants (all exit 0 / exit 2 before the fix).
    run("planted T1+T2 suffix kind ARROW_TARGET (round-16)",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "ARROW_TARGET",
                                                  "at": 0.15, "word": "B001.w01"})]),
        ["T1", "T2"])
    run("planted T1+T2 kind list [TARGET] (round-16)",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": ["TARGET"],
                                                  "at": 0.15, "word": "B001.w01"})]),
        ["T1", "T2"])
    run("planted T1+T2 small-caps kind (round-16)",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "\u1d1b\u1d00\u0280\u0262\u1d07\u1d1b",
                                                  "at": 0.15, "word": "B001.w01"})]),
        ["T1", "T2"])
    run("negated kind NON-TARGET not counted (round-16 guard)",
        lambda r: _write_unit(r, 1, [_beat(0.57, {"kind": "NON-TARGET",
                                                  "at": 0.15, "word": "B001.w01"})]),
        [])
    def doc_level_pulse(r):
        _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": 0.72,
                                        "word": "B001.w01"})])
        p = os.path.join(r, "context", "compartments", "unit-01.json")
        doc = json.load(open(p))
        doc["pulse"] = {"kind": "TARGET", "at": 0.15, "word": "B001.w01"}
        json.dump(doc, open(p, "w"))
    run("planted T13 doc-level pulse outside unit (round-16)", doc_level_pulse, ["T13"])
    def deep_outside(r):
        _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": 0.72,
                                        "word": "B001.w01"})])
        p = os.path.join(r, "context", "compartments", "unit-01.json")
        doc = json.load(open(p))
        deep = '{"x":' * 3000 + '{"pulse":{"kind":"TARGET","at":0.15,"word":"B001.w01"}}' + '}' * 3000
        raw = json.dumps(doc).replace('"visual": {}', '"visual": ' + deep)
        open(p, "w").write(raw)
    run("planted T13 deep-nested pulse outside beat (round-16)", deep_outside, ["T13"])
    def dup_beat_across_units(r):
        _write_unit(r, 1, [_beat(0.57, {"kind": "TARGET", "at": 0.72,
                                        "word": "B001.w01"})])
        _write_unit(r, 2, [_beat(0.57, {"kind": "TARGET", "at": 0.72,
                                        "word": "B001.w01"})])
        findings, _ = check(r, 1, 2, 0.20)
        got = sorted(f["check"].split()[0] for f in findings)
        cases.append(("planted T9 dup beat unit1+unit2 (round-16)",
                      got == ["T9"], got, ["T9"]))
    with tempfile.TemporaryDirectory() as _r:
        dup_beat_across_units(_r)

    failed = 0
    for name, ok, got, want in cases:
        print("%s %s (got %s, want %s)" % ("PASS" if ok else "FAIL", name, got, want))
        failed += 0 if ok else 1
    print("selftest: %d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plans", default=PLANS)
    ap.add_argument("--units", default="1-8", help="range LO-HI inclusive")
    ap.add_argument("--tol", type=float, default=0.20)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    try:
        lo, hi = (int(x) for x in args.units.split("-"))
        if lo < 1 or hi < lo:
            raise ValueError("units range %s checks no units" % args.units)
        if not _finite(args.tol) or args.tol < 0:
            raise ValueError("tol %r is not a finite non-negative number" % args.tol)
        findings, counts = check(args.plans, lo, hi, args.tol)
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, RecursionError, json.JSONDecodeError) as exc:
        print("target_lead_check: unreadable data: %s" % exc, file=sys.stderr)
        return 2
    for f in findings:
        print(json.dumps(f))
    print(json.dumps({"summary": {"target_pulses_per_unit": counts,
                                   "tol_s": args.tol, "findings": len(findings)}}),
          file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
