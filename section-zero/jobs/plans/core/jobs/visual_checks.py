#!/usr/bin/env python3
"""visual_checks — deterministic proofs for BEAT-VISUAL-ADD (Noema r2-r6).

Element schema is compartments/3 beat.visual.layers[]; beats[].visuals[] is
refused by name. Exact layer shape {id, asset, time:[appear, leave]}:
appear exactly {word:<anchor on this beat>, off:"std:<name>"}; leave a number
inside the beat container or an exact pointer ({word|take|open|voice_end|ref}
+ off) resolving in this unit (an unresolvable leave refuses, r6); numeric
offs and every resolved std off bounded by MAX_OFF_S (r6: std lead-in -9999
sealed an appear thousands of seconds before its anchor); std names resolve
ONLY from the visual/structure standards groups (list rows with a numeric
value, name = key or id), duplicate std names within/across those groups
refuse (r6: last-wins silently) — a flat {banana:1} file names nothing.
Unused standards rows are not offs (frame_w 1920 is not bounded here).
Manifest entry must carry a visual kind (image|video|3d) and non-empty path.
Duplicate JSON keys in unit/manifest/standards refuse (last-wins is silent).

Usage (exit 0 ok, 1 refused, 2 usage/unreadable):
  probe / --selftest   planted good/bad cases for every rule above
  element UNIT --beat ID --element ID --asset ID --manifest M --anchor W --standards S
  note NOTE --instance ID --unit UNIT --manifest M --beat ID --element ID --anchor W
        [--standards S]
        exactly one instance/beat/element/anchor/asset/result line, no other
        key: lines (status:/instance2: contradictions refuse), result refuses
        the named failure phrasings (FAILED/fail/error/blocked/unsuccessful/
        unable/could-not/did-not-add/nothing-added/not-added/no-layer-added)
        and needs 3+ distinct words of 3+ letters; element/leave/anchor bound
        to the unit, and with --standards the resolved leave must be after
        the resolved appear. Result truth beyond the named phrasings is
        reviewer-only (stated in the type).
  add-one --before-dir D --after-dir D --unit-file F --beat ID --element ID --asset ID
        both dirs required and present, unit snapshot present in both;
        element id and asset absent from the beat before, present after,
        beat layer count exactly +1 (replace/delete refuse).
  changed --changed a,b,c --expect a,b,c
        no duplicate entries; changed set exactly equals expect set.
"""
import copy
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "compartments"))
MAX_OFF_S = 30.0
VISUAL_KINDS = {"image", "video", "3d"}


def _no_dup(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key {k!r}")
        out[k] = v
    return out


def load(p):
    with open(p) as f:
        return json.load(f, object_pairs_hook=_no_dup)


def beats_of(doc):
    u = doc.get("unit") if isinstance(doc, dict) else None
    beats = (u or {}).get("beats")
    return beats if isinstance(beats, list) else []


def layers_of(beat):
    layers = ((beat.get("visual") or {}).get("layers")) if isinstance(beat, dict) else None
    return layers if isinstance(layers, list) else []


def word_items(beat):
    items = (((beat.get("audio") or {}).get("words") or {}).get("items")
             if isinstance(beat, dict) else None)
    return items if isinstance(items, list) else []


def word_ids(doc):
    return {w["id"] for b in beats_of(doc) for w in word_items(b)
            if isinstance(w, dict) and w.get("id")}


def manifest_entry(manifest, eid):
    m = load(manifest)
    ents = m.get("entries") if isinstance(m, dict) and isinstance(m.get("entries"), list) else None
    if ents is not None:
        hit = [e for e in ents if isinstance(e, dict) and e.get("id") == eid]
        if len(hit) != 1:
            return None, [f"manifest entry {eid!r}: found {len(hit)}, want exactly 1"]
        entry = hit[0]
    elif isinstance(m, dict) and isinstance(m.get(eid), dict):
        entry = m[eid]
    else:
        return None, [f"manifest entry {eid!r} missing"]
    errs = []
    if entry.get("kind") not in VISUAL_KINDS:
        errs.append(f"manifest entry {eid!r} kind {entry.get('kind')!r} not a visual kind "
                    f"{sorted(VISUAL_KINDS)}")
    if not (isinstance(entry.get("path"), str) and entry["path"].strip()):
        errs.append(f"manifest entry {eid!r} path {entry.get('path')!r} empty/missing")
    return entry, errs


def std_values(path):
    """Only visual/structure group rows with finite numeric value: name -> value.

    Noema r6: duplicate names within or across the two groups last-won
    silently (lead-in 0.1 in visual overridden by -9999 in structure), so a
    duplicate name raises instead of resolving to whichever row came last.
    """
    doc = load(path)
    groups = doc.get("standards", doc) if isinstance(doc, dict) else {}
    # BEAT-VISUAL-ADD r7: visual "banana", structure 123 and a missing
    # structure group all passed when the other group carried the names.
    # Both injected groups must be present as lists of row objects.
    if not isinstance(groups, dict):
        raise ValueError("standards groups are not an object with visual/structure lists")
    vals, seen = {}, set()
    for g in ("visual", "structure"):
        rows = groups.get(g)
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise ValueError(
                f"standards group {g!r} is not a list of rows "
                f"(got {type(rows).__name__}); both visual and structure groups "
                f"must be present as lists of rows")
        for r in rows:
            # r8: a duplicate name whose second row was non-numeric/bool/
            # missing passed, because only numeric rows were counted. Count
            # every named row; only numeric rows resolve to a value.
            name = r.get("key") or r.get("id")
            if isinstance(name, str) and name:
                if name in seen:
                    raise ValueError(
                        f"duplicate std name {name!r} in visual/structure "
                        f"standards groups (last-wins resolution refused)")
                seen.add(name)
                if _num(r.get("value")):
                    vals[name] = float(r["value"])
    return vals


def _std_values_or_err(path):
    """(values, errs): duplicate/unreadable standards become a finding."""
    if not path:
        return None, []
    try:
        return std_values(path), []
    except (OSError, ValueError) as e:
        return None, [f"standards file refused: {e}"]


def std_names(path):
    return set(std_values(path))


def has_visuals_key(x):
    if isinstance(x, dict):
        return "visuals" in x or any(has_visuals_key(v) for v in x.values())
    if isinstance(x, list):
        return any(has_visuals_key(v) for v in x)
    return False


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def beat_dur(beat):
    a = beat.get("audio") or {}
    if _num(a.get("silent_s")):
        return float(a["silent_s"])
    if _num(a.get("take_dur_s")):
        return float(a.get("lead_s") or 0) + float(a["take_dur_s"]) + float(a.get("tail_s") or 0)
    return None


def _off_errs(off, names, where, std_only=False):
    if isinstance(off, str):
        if not off.startswith("std:") or not off[4:]:
            return [f"{where} off {off!r} is not std:<name>"]
        if names is not None and off[4:] not in names:
            return [f"{where} off {off!r} does not name a visual/structure standard"]
        return []
    if std_only:
        return [f"{where} off {off!r}: appear off must be std:<name>"]
    if not _num(off):
        return [f"{where} off {off!r} is neither a number nor std:<name>"]
    if abs(off) > MAX_OFF_S:
        return [f"{where} numeric off {off} outside bound [-{MAX_OFF_S:g},{MAX_OFF_S:g}]s"]
    return []


def _pointer_errs(doc, beat, ptr, names, where):
    """Exact leave-pointer shapes resolving in this unit."""
    if _num(ptr):
        dur = beat_dur(beat)
        if dur is None:
            return [f"{where} numeric {ptr} but beat duration unknown (no take_dur_s/silent_s)"]
        if not 0 <= ptr <= dur:
            return [f"{where} numeric {ptr} outside beat container [0,{dur:g}]"]
        return []
    if isinstance(ptr, list):  # ["@<beat id>", off]
        if len(ptr) != 2 or not (isinstance(ptr[0], str) and ptr[0].startswith("@")):
            return [f"{where} {ptr!r} is not a pointer or number in this unit"]
        if ptr[0][1:] not in {b.get("id") for b in beats_of(doc)}:
            return [f"{where} open target {ptr[0]!r} not a beat in this unit"]
        return _off_errs(ptr[1], names, where)
    if not isinstance(ptr, dict):
        return [f"{where} {ptr!r} is not a pointer or number in this unit"]
    kinds = [k for k in ("word", "take", "open", "voice_end", "ref") if k in ptr]
    if len(kinds) != 1:
        return [f"{where} {ptr!r} must carry exactly one pointer kind"]
    kind = kinds[0]
    allowed = {kind, "off"} | ({"edge"} if kind in ("word", "take") else set())
    if set(ptr) - allowed or "off" not in ptr:
        return [f"{where} keys {sorted(ptr)} != exact pointer shape {sorted(allowed)} with off"]
    errs = _off_errs(ptr["off"], names, where)
    if kind == "word" and ptr["word"] not in word_ids(doc):
        errs.append(f"{where} word {ptr['word']!r} not a word item in this unit")
    if kind in ("take", "open") and ptr[kind] not in {b.get("id") for b in beats_of(doc)}:
        errs.append(f"{where} {kind} {ptr[kind]!r} not a beat in this unit")
    if kind == "voice_end" and ptr["voice_end"] is not True:
        errs.append(f"{where} voice_end {ptr['voice_end']!r} is not true")
    if kind == "ref":
        ref = ptr["ref"]
        base = ref.rsplit(".", 1)[0] if isinstance(ref, str) and "." in ref else None
        ids = {l.get("id") for b in beats_of(doc) for l in layers_of(b) if isinstance(l, dict)}
        if base not in ids or not re.fullmatch(r".+\.(start|end|at|peak|key:\d+)", ref or ""):
            errs.append(f"{where} ref {ref!r} does not resolve to a layer in this unit")
    if "edge" in ptr and ptr["edge"] not in ("onset", "end", "start"):
        errs.append(f"{where} edge {ptr['edge']!r} invalid")
    return errs


def _beat_open(doc):
    """Unit-relative beat opens, mirroring compartments_core (dur + pause)."""
    opens, t = {}, 0.0
    for b in beats_of(doc):
        if not isinstance(b, dict) or not b.get("id"):
            continue
        opens[b["id"]] = t
        a = b.get("audio") or {}
        if _num(b.get("dur_s")):
            dur = float(b["dur_s"])
        elif _num(a.get("silent_s")):
            dur = float(a["silent_s"])
        else:
            dur = float(a.get("lead_s") or 0) + float(a.get("take_dur_s") or 0) \
                + float(a.get("tail_s") or 0)
        t += dur + float(a.get("pause_after_s") or 0)
    return opens


def _resolve(doc, beat, expr, values, seen=()):
    """Resolve a time expr to unit-relative seconds, or None if unresolvable
    here (unknown std/word/ref/cycle/non-finite; other checks name those)."""
    opens = _beat_open(doc)
    beats = {b.get("id"): b for b in beats_of(doc) if isinstance(b, dict)}

    def off(v):
        o = v.get("off") if isinstance(v, dict) else None
        if _num(o):
            return float(o)
        if isinstance(o, str) and o.startswith("std:") and values and o[4:] in values:
            return values[o[4:]]
        return None

    def go(v, own, seen):
        if _num(v):
            return opens.get(own.get("id"), 0.0) + float(v) if own else None
        if isinstance(v, list):
            if len(v) == 2 and isinstance(v[0], str) and v[0].startswith("@"):
                v = {"open": v[0][1:], "off": v[1]}
            else:
                return None
        if not isinstance(v, dict):
            return None
        o = off(v)
        if o is None:
            return None
        if "word" in v:
            for b in beats_of(doc):
                for w in word_items(b):
                    if isinstance(w, dict) and w.get("id") == v["word"] \
                            and _num(w.get("t0")) and _num(w.get("t1")):
                        lead = float((b.get("audio") or {}).get("lead_s") or 0)
                        base = w["t1"] if v.get("edge") == "end" else w["t0"]
                        return opens[b["id"]] + lead + float(base) + o
            return None
        if "open" in v or "take" in v:
            kind = "open" if "open" in v else "take"
            b = beats.get(v[kind])
            if b is None:
                return None
            a = b.get("audio") or {}
            lead = float(a.get("lead_s") or 0)
            t = 0.0 if kind == "open" else lead + (float(a.get("take_dur_s") or 0)
                                                   if v.get("edge") == "end" else 0.0)
            return opens[b["id"]] + t + o
        if v.get("voice_end") is True:
            if own is None:
                return None
            items = [w for w in word_items(own) if isinstance(w, dict) and _num(w.get("t1"))]
            if not items:
                return None
            lead = float((own.get("audio") or {}).get("lead_s") or 0)
            return opens[own["id"]] + lead + max(float(w["t1"]) for w in items) + o
        if "ref" in v and isinstance(v["ref"], str) and "." in v["ref"]:
            base, pt = v["ref"].rsplit(".", 1)
            if base in seen:
                return None
            for b in beats_of(doc):
                for l in layers_of(b):
                    if isinstance(l, dict) and l.get("id") == base:
                        if pt in ("start", "end") and isinstance(l.get("time"), list) \
                                and len(l["time"]) == 2:
                            inner = go(l["time"][0 if pt == "start" else 1], b,
                                       seen + (base,))
                        elif pt in ("at", "peak") and "at" in l:
                            inner = go(l["at"], b, seen + (base,))
                        else:
                            return None
                        return None if inner is None else inner + o
            return None
        return None

    return go(expr, beat, seen)


def time_errs(doc, beat, el, anchor, names, values=None):
    errs = []
    t = el.get("time")
    if not (isinstance(t, list) and len(t) == 2):
        return [f"element time {t!r} is not [appear, leave]"]
    appear, leave = t
    if not isinstance(appear, dict) or set(appear) != {"word", "off"}:
        errs.append(f"element appear {appear!r} is not exactly {{word, off}}")
    else:
        if appear["word"] != anchor:
            errs.append(f"element appear word {appear['word']!r} != anchor {anchor!r}")
        errs += _off_errs(appear["off"], names, "appear", std_only=True)
    errs += _pointer_errs(doc, beat, leave, names, "leave")
    # Noema r6: a resolved std off was unbounded (lead-in -9999 / -5 passed
    # element+note); bound every std off this layer actually resolves
    # through, appear and leave, to the same [-MAX_OFF_S, MAX_OFF_S]s as a
    # numeric off. Unused standards rows are not offs and stay unbounded.
    if values:
        for where, expr in (("appear", appear), ("leave", leave)):
            off = expr.get("off") if isinstance(expr, dict) else (
                expr[1] if isinstance(expr, list) and len(expr) == 2 else None)
            if isinstance(off, str) and off.startswith("std:") and off[4:] in values \
                    and abs(values[off[4:]]) > MAX_OFF_S:
                errs.append(f"{where} std off {off!r} resolves to {values[off[4:]]:g}s, "
                            f"outside bound [-{MAX_OFF_S:g},{MAX_OFF_S:g}]s")
    # Noema r5: leave at/before the resolved appear seals a visual that is
    # never on screen (anchor b1.w2 t0 0.6, leave 0.0 passed element+bound).
    # Noema r6: an unresolvable leave (self-ref el-1.end, ref el-2.key:1 with
    # no key data) skipped that ordering and passed; refuse it by name.
    appear_t = _resolve(doc, beat, appear, values)
    leave_t = _resolve(doc, beat, leave, values)
    if leave_t is None:
        errs.append(f"element leave {leave!r} does not resolve to a time in this "
                    f"unit (unresolvable leave refused, not skipped)")
    elif appear_t is not None and leave_t <= appear_t + 1e-9:
        errs.append(f"element leave resolves at {leave_t:g}s, at/before appear "
                    f"{appear_t:g}s: visual would never be on screen")
    return errs


def anchor_errs(doc, beat, anchor):
    errs = []
    items = word_items(beat)
    ids = [w.get("id") for w in items if isinstance(w, dict)]
    if len(ids) != len(set(ids)):
        errs.append(f"duplicate word id in beat {beat.get('id')!r}: {ids}")
    hit = [w for w in items if isinstance(w, dict) and w.get("id") == anchor]
    if len(hit) != 1:
        errs.append(f"anchor word {anchor!r}: found {len(hit)} on this beat, want exactly 1 "
                    "(anchor must be a word of this beat)")
        return errs
    w = hit[0]
    if not (_num(w.get("t0")) and _num(w.get("t1")) and 0 <= w["t0"] < w["t1"]):
        errs.append(f"anchor word {anchor!r} span t0={w.get('t0')!r} t1={w.get('t1')!r} "
                    "is not 0 <= t0 < t1")
    dur = (beat.get("audio") or {}).get("take_dur_s")
    if _num(dur) and _num(w.get("t1")) and w["t1"] > dur:
        errs.append(f"anchor word {anchor!r} t1 {w['t1']} past take_dur_s {dur}")
    return errs


def element_errs(doc, beat_id, element_id, asset_id, manifest, anchor, standards):
    errs = []
    if has_visuals_key(doc):
        errs.append("unit carries a 'visuals' key: compartments/3 shape is beat.visual.layers[], "
                    "nothing reads visuals[]")
    beat = [b for b in beats_of(doc) if isinstance(b, dict) and b.get("id") == beat_id]
    if len(beat) != 1:
        return errs + [f"beat {beat_id!r}: found {len(beat)}, want exactly 1"]
    beat = beat[0]
    layers = layers_of(beat)
    hit = [l for l in layers if isinstance(l, dict) and l.get("id") == element_id]
    if len(hit) != 1:
        return errs + [f"element {element_id!r} in {beat_id}.visual.layers: found {len(hit)}, want exactly 1"]
    el = hit[0]
    if set(el) != {"id", "asset", "time"}:
        errs.append(f"element keys {sorted(el)} != exact shape [asset, id, time] (no extra keys)")
    if el.get("asset") != asset_id:
        errs.append(f"element asset {el.get('asset')!r} != resolve asset {asset_id!r}")
    _, merrs = manifest_entry(manifest, asset_id)
    errs += merrs
    dup = [l.get("id") for l in layers if isinstance(l, dict) and l.get("asset") == asset_id]
    if len(dup) != 1:
        errs.append(f"asset {asset_id!r} used by layers {dup} on beat {beat_id}: duplicate asset on beat")
    ids = [l.get("id") for b in beats_of(doc) for l in layers_of(b) if isinstance(l, dict)]
    if ids.count(element_id) != 1:
        errs.append(f"element id {element_id!r} defined {ids.count(element_id)} times in unit")
    errs += anchor_errs(doc, beat, anchor)
    values, serrs = _std_values_or_err(standards)
    errs += serrs
    names = set(values) if values is not None else None
    errs += time_errs(doc, beat, el, anchor, names, values)
    return errs


def _report(label, errs):
    for e in errs:
        print("FINDING", e)
    print(f"{label}: {'PASS' if not errs else str(len(errs)) + ' finding(s)'}")
    return 1 if errs else 0


def cmd_element(a):
    doc = load(a["record"])
    return _report("element", element_errs(doc, a["beat"], a["element"], a["asset"],
                                           a["manifest"], a["anchor"], a.get("standards")))


def cmd_note(a):
    if not os.path.exists(a["record"]) or os.path.getsize(a["record"]) == 0:
        print("FINDING note missing or empty")
        return 1
    text = open(a["record"], encoding="utf-8").read()
    # r8: zero-width/BOM key forms (res<zwsp>ult: FAILED, BOM result: FAILED,
    # asset<zwsp>: asset-9) read as a second key to a human but matched no
    # scan. Strip invisible format characters before every scan below.
    text = re.sub(r"[\u200b\u200c\u200d\u2060\ufeff\u00ad]", "", text)
    errs, vals = [], {}
    allowed = ("instance", "beat", "element", "anchor", "asset", "result")
    for k in allowed:
        hits = re.findall(rf"^{k}:[ \t]*(\S.*?)\s*$", text, re.M)
        if len(hits) != 1:
            errs.append(f"note `{k}:` present {len(hits)} times, want exactly 1")
        else:
            vals[k] = hits[0]
    for k in re.findall(r"^([A-Za-z][A-Za-z0-9_-]*):", text, re.M):
        if k not in allowed:
            errs.append(f"note extra key line `{k}:` (contradictory/unknown lines refuse)")
    # BEAT-VISUAL-ADD r7: indented/list/quoted/bold/equals-sign duplicate
    # result FAILED lines and an indented second asset passed the column-0
    # scan. Re-scan with asset_checks._key_lines (heading/table/checkbox/
    # hyphenated/spaced forms included): every allowed key exactly once in
    # any form, no other key line at all.
    sys.path.insert(0, HERE)
    from asset_checks import _key_lines
    seen = {}
    for folded, raw, _v in _key_lines(a["record"]):
        seen[folded] = seen.get(folded, 0) + 1
        if folded not in allowed:
            errs.append(f"note extra key line `{raw}` in markdown-variant form "
                        f"(contradictory/unknown lines refuse)")
    for k in allowed:
        if seen.get(k, 0) != 1:
            errs.append(f"note `{k}` present {seen.get(k, 0)} times across all "
                        f"key-line forms, want exactly 1")
    # r8: link-reference ([result]: FAILED), bare-table (result | FAILED)
    # and invisible-character key forms in any indentation passed both
    # scans above. Re-scan the normalized text with a broad key-line
    # pattern: every allowed key exactly once, no other key line at all.
    broad = {}
    for line in text.splitlines():
        s = re.sub(r"^\s*(?:>\s*)?(?:#{1,6}\s*)?(?:[-*+]\s+(?:\[[ xX]\]\s*)?)?",
                   "", line)
        m = (re.match(r"\|?\s*(?:\*\*|__)?\[?[\"']?([A-Za-z][A-Za-z0-9_-]*)"
                      r"[\"']?\]?(?:\*\*|__)?\s*[:=]\s*\S", s)
             or re.match(r"\|?\s*(?:\*\*|__)?([A-Za-z][A-Za-z0-9_-]*)"
                         r"(?:\*\*|__)?\s*\|\s*\S", s))
        if m:
            broad[m.group(1).lower()] = broad.get(m.group(1).lower(), 0) + 1
    for k, n in broad.items():
        if k not in allowed:
            errs.append(f"note extra key line `{k}` in link-reference/bare-table/"
                        f"invisible-character form (contradictory lines refuse)")
        elif n != 1:
            errs.append(f"note `{k}` present {n} times across broad key-line "
                        f"forms, want exactly 1")
    for line in text.splitlines():
        # r8: bold/heading plain failure lines (**FAILED**, ## FAILED) too.
        if re.match(r"(?i)^\s*(?:#{1,6}\s*)?(?:[-*+]\s+)?(?:\*\*|__)?\s*"
                    r"(failed|failure|error|blocked|unsuccessful|unsuccessfully)\b",
                    line):
            errs.append(f"note plain failure line {line.strip()!r} on a submit note")
    if vals.get("instance") != a["instance"]:
        errs.append(f"note instance {vals.get('instance')!r} != {a['instance']!r}")
    for k in ("beat", "element", "anchor"):
        if vals.get(k) != a[k]:
            errs.append(f"note {k} {vals.get(k)!r} != resolve {a[k]!r}")
    result = vals.get("result", "")
    if re.search(r"\b(failed|failure|fail|error|blocked|unsuccessful|unsuccessfully|unable)\b"
                 r"|\bnothing\s+(was\s+)?(added|created|done|changed|written)\b"
                 r"|\bnot\s+(added|created|done)\b"
                 r"|\bno\s+(element|layer|visual|change)\s+(was\s+)?(added|created|made)\b"
                 r"|\bcould\s+not\b|\bdid\s+not\s+(add|create)\b",
                 result, re.I):
        errs.append(f"note result {result!r} claims failure; a submit note cannot seal it")
    words = {w.lower() for w in re.findall(r"[A-Za-z]{3,}", result)}
    if len(words) < 3:
        errs.append("note result needs 3+ distinct words of 3+ letters")
    doc = load(a["unit"])
    beat = [b for b in beats_of(doc) if isinstance(b, dict) and b.get("id") == a["beat"]]
    layers = layers_of(beat[0]) if len(beat) == 1 else []
    hit = [l for l in layers if isinstance(l, dict) and l.get("id") == a["element"]]
    if len(hit) != 1:
        errs.append(f"element {a['element']!r} not on beat {a['beat']!r} in the unit")
    else:
        if set(hit[0]) != {"id", "asset", "time"}:
            errs.append(f"element keys {sorted(hit[0])} != exact shape [asset, id, time]")
        if vals.get("asset") != hit[0].get("asset"):
            errs.append(f"note asset {vals.get('asset')!r} != element asset {hit[0].get('asset')!r}")
        _, merrs = manifest_entry(a["manifest"], hit[0].get("asset"))
        errs += merrs
        errs += anchor_errs(doc, beat[0], a["anchor"])
        values, serrs = _std_values_or_err(a.get("standards"))
        errs += serrs
        errs += time_errs(doc, beat[0], hit[0], a["anchor"],
                          set(values) if values is not None else None, values)
    return _report("note", errs)


def _snapshot(directory, unit_file):
    for cand in (os.path.join(directory, unit_file),
                 os.path.join(directory, os.path.basename(unit_file))):
        if os.path.isfile(cand):
            return cand
    return None


def cmd_add_one(a):
    errs = []
    for k in ("before-dir", "after-dir"):
        if not a.get(k) or not os.path.isdir(a[k]):
            errs.append(f"--{k} {a.get(k)!r} missing/not a directory (both dirs required)")
    if errs:
        return _report("add-one", errs)
    docs = {}
    for label, k in (("before", "before-dir"), ("after", "after-dir")):
        p = _snapshot(a[k], a["unit-file"])
        if not p:
            errs.append(f"{label} snapshot of {a['unit-file']} missing in {a[k]}")
        else:
            docs[label] = load(p)
    if errs:
        return _report("add-one", errs)
    beat_layers = {}
    for label, doc in docs.items():
        beat = [b for b in beats_of(doc) if isinstance(b, dict) and b.get("id") == a["beat"]]
        if len(beat) != 1:
            errs.append(f"{label}: beat {a['beat']!r} found {len(beat)}, want 1")
        else:
            beat_layers[label] = layers_of(beat[0])
    if errs:
        return _report("add-one", errs)
    before, after = beat_layers["before"], beat_layers["after"]
    if any(isinstance(l, dict) and l.get("id") == a["element"] for l in before):
        errs.append(f"element {a['element']!r} already present before (replace, not add)")
    if any(isinstance(l, dict) and l.get("asset") == a["asset"] for l in before):
        errs.append(f"asset {a['asset']!r} already on beat before (not add-one)")
    if len(after) != len(before) + 1:
        errs.append(f"beat layer count {len(before)} -> {len(after)}, want exactly +1 "
                    "(replace/delete refuse)")
    hit = [l for l in after if isinstance(l, dict) and l.get("id") == a["element"]
           and l.get("asset") == a["asset"]]
    if len(hit) != 1:
        errs.append(f"element {a['element']!r}/{a['asset']!r} found {len(hit)} after, want 1")
    return _report("add-one", errs)


def cmd_changed(a):
    changed = [x for x in a["changed"].split(",") if x]
    expect = [x for x in a["expect"].split(",") if x]
    errs = []
    if len(changed) != len(set(changed)):
        errs.append(f"duplicate entries in --changed {changed}")
    if set(changed) != set(expect):
        errs.append(f"changed {sorted(changed)} != target_files {sorted(expect)}")
    return _report("changed", errs)


def _synthetic(layer):
    return {"schema": "compartments/3", "unit": {
        "id": "u-probe", "visual": {"background": {"asset": "bg"}},
        "beats": [{"id": "b1",
                   "audio": {"take": "t.wav", "take_dur_s": 3.0,
                             "words": {"items": [{"id": "b1.w1", "t0": 0.0, "t1": 0.5},
                                                 {"id": "b1.w2", "t0": 0.6, "t1": 1.0}]}},
                   "visual": {"layers": [layer]}},
                  {"id": "b2",
                   "audio": {"take": "t2.wav", "take_dur_s": 2.0,
                             "words": {"items": [{"id": "b2.w1", "t0": 0.0, "t1": 0.5}]}},
                   "visual": {"layers": []}}]}}


def probe():
    """Planted proof the checks bite on every Noema r4 plant."""
    import tempfile
    import compartments_core as core
    d = tempfile.mkdtemp()
    manifest = os.path.join(d, "manifest.json")
    json.dump({"entries": [{"id": "asset-1", "kind": "image", "path": "a.png"}]},
              open(manifest, "w"))
    standards = os.path.join(d, "standards.json")
    json.dump({"visual": [{"id": "lead-in", "value": 0.1}, {"id": "gap", "value": 0.2}],
               "structure": []},
              open(standards, "w"))
    flat = os.path.join(d, "flat.json")
    json.dump({"banana": 1, "gap": 2}, open(flat, "w"))
    good = {"id": "el-1", "asset": "asset-1",
            "time": [{"word": "b1.w1", "off": "std:lead-in"},
                     {"voice_end": True, "off": "std:gap"}]}

    def errs(layer, anchor="b1.w1", man=manifest, std=standards, doc=None, asset="asset-1"):
        return element_errs(doc or _synthetic(layer), "b1", "el-1", asset, man, anchor, std)

    def variant(**kw):
        v = copy.deepcopy(good)
        v.update(kw)
        return v

    def timed(appear, leave):
        return variant(time=[appear, leave])

    checks = [("good layer passes", not errs(good))]
    # Noema r5: leave at/before resolved appear (numeric, equal, pointer)
    for label, layer, anchor in [
            ("leave 0.0 before anchor b1.w2 appear refused",
             timed({ "word": "b1.w2", "off": "std:lead-in"}, 0.0), "b1.w2"),
            ("leave equal to resolved appear refused",
             timed({"word": "b1.w1", "off": "std:lead-in"}, 0.1), "b1.w1"),
            ("leave pointer before appear refused",
             timed({"word": "b1.w2", "off": "std:lead-in"},
                   {"word": "b1.w1", "off": 0}), "b1.w2"),
            ("leave NaN off refused",
             timed({"word": "b1.w1", "off": "std:lead-in"},
                   {"voice_end": True, "off": float("nan")}), "b1.w1")]:
        checks.append((label, bool(errs(layer, anchor=anchor))))
    # Noema r6: resolved std offs bounded, duplicate std names refuse,
    # unresolvable leave refuses (self-ref, key ref with no key data)
    def std_file(doc):
        p = os.path.join(d, "std-r6.json")
        json.dump(doc, open(p, "w"))
        return p

    for label, std_doc in [
            ("std lead-in -9999 refused",
             {"visual": [{"id": "lead-in", "value": -9999}, {"id": "gap", "value": 0.2}]}),
            ("std lead-in -31 refused (bound -30)",
             {"visual": [{"id": "lead-in", "value": -31}, {"id": "gap", "value": 0.2}]}),
            ("std leave gap 9999 refused",
             {"visual": [{"id": "lead-in", "value": 0.1}, {"id": "gap", "value": 9999}]}),
            ("duplicate std lead-in within visual refused",
             {"visual": [{"id": "lead-in", "value": 0.1}, {"id": "lead-in", "value": -9999},
                         {"id": "gap", "value": 0.2}]}),
            ("duplicate std lead-in across visual/structure refused",
             {"visual": [{"id": "lead-in", "value": 0.1}, {"id": "gap", "value": 0.2}],
              "structure": [{"id": "lead-in", "value": -9999}]})]:
        checks.append((label, bool(errs(good, std=std_file(std_doc)))))
    checks.append(("unused frame_w 1920 standard not bounded as an off",
                   not errs(good, std=std_file(
                       {"visual": [{"id": "lead-in", "value": 0.1}, {"id": "gap", "value": 0.2},
                                   {"key": "frame_w", "value": 1920}],
                        "structure": []}))))
    checks.append(("leave self-ref el-1.end refused",
                   bool(errs(timed({"word": "b1.w1", "off": "std:lead-in"},
                                   {"ref": "el-1.end", "off": 0})))))
    key_doc = _synthetic(timed({"word": "b1.w1", "off": "std:lead-in"},
                               {"ref": "el-2.key:1", "off": 0}))
    key_doc["unit"]["beats"][0]["visual"]["layers"].append(
        {"id": "el-2", "asset": "asset-2",
         "time": [{"word": "b1.w2", "off": "std:lead-in"}, {"voice_end": True, "off": 0}]})
    checks.append(("leave ref el-2.key:1 with no key data refused",
                   bool(errs(good, doc=key_doc))))
    ghost = timed({"word": "nosuchword", "off": "std:lead-in"}, {"voice_end": True, "off": 0})
    checks.append(("ghost anchor refused", bool(errs(ghost, anchor="nosuchword"))))
    core_findings = core.check_unit(_synthetic(ghost), {"lead-in": 0.1, "gap": 0.2})
    checks.append(("compartments_core reads layers (ghost anchor finding)",
                   any(str(f.get("element", "")).startswith("el-1") for f in core_findings)))
    checks.append(("unknown std refused",
                   bool(errs(timed({"word": "b1.w1", "off": "std:banana"},
                                   {"voice_end": True, "off": 0})))))
    checks.append(("fabricated flat standards name nothing",
                   bool(errs(timed({"word": "b1.w1", "off": "std:banana"},
                                   {"voice_end": True, "off": "std:gap"}), std=flat))))
    checks.append(("asset absent from manifest refused",
                   bool(errs(variant(asset="ghost-asset"), asset="ghost-asset"))))
    dup_doc = _synthetic(good)
    dup_doc["unit"]["beats"][0]["visual"]["layers"].append(
        {"id": "el-2", "asset": "asset-1",
         "time": [{"word": "b1.w2", "off": "std:lead-in"}, {"voice_end": True, "off": 0}]})
    checks.append(("duplicate asset on beat refused", bool(errs(good, doc=dup_doc))))
    old_doc = _synthetic(good)
    old_doc["unit"]["beats"][0]["visuals"] = [{"id": "el-1", "asset": "ghost-asset"}]
    checks.append(("visuals[] shape refused by name", bool(errs(good, doc=old_doc))))
    # r4 exact-shape / leave / off plants
    for label, layer in [
            ("extra junk keys refused", variant(position="x", layer="y")),
            ("appear extra junk refused",
             timed({"word": "b1.w1", "off": "std:lead-in", "junk": 1},
                   {"voice_end": True, "off": 0})),
            ("appear missing off refused", timed({"word": "b1.w1"}, {"voice_end": True, "off": 0})),
            ("appear numeric off refused",
             timed({"word": "b1.w1", "off": -999}, {"voice_end": True, "off": 0})),
            ("appear off 99999 refused",
             timed({"word": "b1.w1", "off": 99999}, {"voice_end": True, "off": 0})),
            ("leave ghost word refused",
             timed({"word": "b1.w1", "off": "std:lead-in"}, {"word": "ghost", "off": 0})),
            ("leave banana refused", timed({"word": "b1.w1", "off": "std:lead-in"}, "banana")),
            ("leave null refused", timed({"word": "b1.w1", "off": "std:lead-in"}, None)),
            ("leave empty dict refused", timed({"word": "b1.w1", "off": "std:lead-in"}, {})),
            ("leave voice_end false refused",
             timed({"word": "b1.w1", "off": "std:lead-in"}, {"voice_end": False, "off": 0})),
            ("leave true refused", timed({"word": "b1.w1", "off": "std:lead-in"}, True)),
            ("leave -999 refused", timed({"word": "b1.w1", "off": "std:lead-in"}, -999)),
            ("leave 99999 refused", timed({"word": "b1.w1", "off": "std:lead-in"}, 99999)),
            ("leave numeric off -999 refused",
             timed({"word": "b1.w1", "off": "std:lead-in"}, {"voice_end": True, "off": -999})),
            ("leave numeric off 99999 refused",
             timed({"word": "b1.w1", "off": "std:lead-in"}, {"voice_end": True, "off": 99999})),
            ("anchor word from another beat refused",
             timed({"word": "b2.w1", "off": "std:lead-in"}, {"voice_end": True, "off": 0}))]:
        anchor = "b2.w1" if "another beat" in label else "b1.w1"
        checks.append((label, bool(errs(layer, anchor=anchor))))
    for label, mutate in [
            ("anchor word no t0/t1 refused",
             lambda doc: doc["unit"]["beats"][0]["audio"]["words"]["items"][0].pop("t0")),
            ("anchor reversed t0>t1 refused",
             lambda doc: doc["unit"]["beats"][0]["audio"]["words"]["items"][0].update(t0=0.9)),
            ("duplicate word id in beat refused",
             lambda doc: doc["unit"]["beats"][0]["audio"]["words"]["items"].append(
                 {"id": "b1.w1", "t0": 1.1, "t1": 1.4}))]:
        doc = _synthetic(good)
        mutate(doc)
        checks.append((label, bool(errs(good, doc=doc))))
    for label, man_doc in [
            ("manifest id-only entry refused", {"entries": [{"id": "asset-1"}]}),
            ("manifest audio kind refused",
             {"entries": [{"id": "asset-1", "kind": "audio", "path": "a.wav"}]}),
            ("manifest empty path refused",
             {"entries": [{"id": "asset-1", "kind": "image", "path": ""}]}),
            ("manifest dict-form banana kind refused",
             {"asset-1": {"kind": "banana", "path": "a.png"}})]:
        mp = os.path.join(d, "man.json")
        json.dump(man_doc, open(mp, "w"))
        checks.append((label, bool(errs(good, man=mp))))
    dup_json = os.path.join(d, "dup.json")
    open(dup_json, "w").write('{"entries":[{"id":"asset-1","id":"asset-2",'
                              '"kind":"image","path":"a.png"}]}')
    try:
        load(dup_json)
        checks.append(("duplicate JSON keys refused", False))
    except ValueError:
        checks.append(("duplicate JSON keys refused", True))
    # add-one / changed / note plants
    for label, before_layers, after_layers, want in [
            ("add-one good passes", [], [good], 0),
            ("add-one replace refused", [good], [good], 1),
            ("add-one delete refused", [good], [], 1)]:
        bd, ad = os.path.join(d, "before"), os.path.join(d, "after")
        os.makedirs(bd, exist_ok=True)
        os.makedirs(ad, exist_ok=True)
        for direc, layers in ((bd, before_layers), (ad, after_layers)):
            doc = _synthetic(good)
            doc["unit"]["beats"][0]["visual"]["layers"] = layers
            json.dump(doc, open(os.path.join(direc, "unit.json"), "w"))
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            rc = cmd_add_one({"before-dir": bd, "after-dir": ad, "unit-file": "unit.json",
                              "beat": "b1", "element": "el-1", "asset": "asset-1"})
            rc_missing = cmd_add_one({"before-dir": "", "after-dir": ad,
                                      "unit-file": "unit.json", "beat": "b1",
                                      "element": "el-1", "asset": "asset-1"})
            rc_dup = cmd_changed({"changed": "a,b,a", "expect": "a,b"})
        checks.append((label, rc == want))
        if label.startswith("add-one good"):
            checks.append(("add-one missing dir refused", rc_missing == 1))
            checks.append(("changed duplicate entries refused", rc_dup == 1))
    unit_p = os.path.join(d, "unit.json")
    json.dump(_synthetic(good), open(unit_p, "w"))
    for label, result, extra, want in [
            ("note good passes", "visual layer added cleanly", "", 0),
            ("note FAILED result refused", "FAILED nothing was added", "", 1),
            ("note contradictory status refused", "visual layer added cleanly",
             "status: FAILED\ninstance2: OTHER-99\n", 1),
            ("note single-letter result refused", "a. b. c.", "", 1),
            ("note nothing-added result refused", "nothing added here today", "", 1),
            ("note unsuccessful result refused", "unsuccessful attempt made today", "", 1)]:
        note_p = os.path.join(d, "note.md")
        open(note_p, "w").write(
            f"instance: X-1\nbeat: b1\nelement: el-1\nanchor: b1.w1\nasset: asset-1\n"
            f"result: {result}\n{extra}")
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            rc = cmd_note({"record": note_p, "instance": "X-1", "unit": unit_p,
                           "manifest": manifest, "beat": "b1", "element": "el-1",
                           "anchor": "b1.w1", "standards": standards})
        checks.append((label, rc == want))
    ghost_unit = os.path.join(d, "ghost-unit.json")
    json.dump(_synthetic(timed({"word": "b1.w1", "off": "std:lead-in"},
                               {"word": "ghost", "off": 0})), open(ghost_unit, "w"))
    note_p = os.path.join(d, "note.md")
    open(note_p, "w").write("instance: X-1\nbeat: b1\nelement: el-1\nanchor: b1.w1\n"
                            "asset: asset-1\nresult: visual layer added cleanly\n")
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        rc = cmd_note({"record": note_p, "instance": "X-1", "unit": ghost_unit,
                       "manifest": manifest, "beat": "b1", "element": "el-1",
                       "anchor": "b1.w1", "standards": standards})
    checks.append(("note bound to ghost-leave element refused", rc == 1))
    # Noema r6 note plants: self-ref leave unit and lead-in -9999 standards
    selfref_unit = os.path.join(d, "selfref-unit.json")
    json.dump(_synthetic(timed({"word": "b1.w1", "off": "std:lead-in"},
                               {"ref": "el-1.end", "off": 0})), open(selfref_unit, "w"))
    bad_std = std_file({"visual": [{"id": "lead-in", "value": -9999},
                                   {"id": "gap", "value": 0.2}]})
    for label, unit_arg, std_arg in [
            ("note on self-ref leave unit refused", selfref_unit, standards),
            ("note with lead-in -9999 standards refused", unit_p, bad_std)]:
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            rc = cmd_note({"record": note_p, "instance": "X-1", "unit": unit_arg,
                           "manifest": manifest, "beat": "b1", "element": "el-1",
                           "anchor": "b1.w1", "standards": std_arg})
        checks.append((label, rc == 1))
    # BEAT-VISUAL-ADD r7 plants: standards group shape + note key forms
    _rows = [{"id": "lead-in", "value": 0.1}, {"id": "gap", "value": 0.2}]
    for label, std_doc in [
            ("std visual banana group refused", {"visual": "banana", "structure": _rows}),
            ("std structure banana group refused", {"visual": _rows, "structure": "banana"}),
            ("std visual 123 group refused", {"visual": 123, "structure": _rows}),
            ("std missing structure group refused", {"visual": _rows}),
            ("std missing visual group refused", {"structure": _rows}),
            ("std non-row group entry refused", {"visual": _rows, "structure": ["banana"]})]:
        checks.append((label + " (r7)", bool(errs(good, std=std_file(std_doc)))))
    checks.append(("std both groups as row lists accepted (r7)",
                   not errs(good, std=std_file({"visual": _rows, "structure": []}))))
    _honest_note = ("instance: X-1\nbeat: b1\nelement: el-1\nanchor: b1.w1\n"
                    "asset: asset-1\nresult: visual layer added cleanly\n")
    for label, extra in [
            ("indented duplicate result FAILED", "  result: FAILED\n"),
            ("list duplicate result FAILED", "- result: FAILED\n"),
            ("quoted duplicate result FAILED", '"result": FAILED\n'),
            ("bold duplicate result FAILED", "**result**: FAILED\n"),
            ("equals duplicate result FAILED", "result = FAILED\n"),
            ("heading duplicate result FAILED", "## Result: FAILED\n"),
            ("table duplicate asset", "| asset | asset-9 |\n"),
            ("checkbox duplicate result FAILED", "- [ ] result: FAILED\n"),
            ("indented second asset", "  asset: asset-9\n"),
            ("plain FAILED prose line", "FAILED\n")]:
        open(note_p, "w").write(_honest_note + extra)
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            rc = cmd_note({"record": note_p, "instance": "X-1", "unit": unit_p,
                           "manifest": manifest, "beat": "b1", "element": "el-1",
                           "anchor": "b1.w1", "standards": standards})
        checks.append((f"note {label} refused (r7)", rc == 1))
    open(note_p, "w").write(_honest_note)
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        rc = cmd_note({"record": note_p, "instance": "X-1", "unit": unit_p,
                       "manifest": manifest, "beat": "b1", "element": "el-1",
                       "anchor": "b1.w1", "standards": standards})
    checks.append(("note honest accepted (r7)", rc == 0))
    # BEAT-VISUAL-ADD r8 plants: duplicate std name with a non-numeric row,
    # invisible-character/link-reference/bare-table note keys, bold/heading
    # plain FAILED, unsuccessfully adverb
    for label, std_doc in [
            ("duplicate std lead-in second row banana refused",
             {"visual": _rows + [{"id": "lead-in", "value": "banana"}],
              "structure": []}),
            ("duplicate std lead-in second row true refused",
             {"visual": _rows, "structure": [{"id": "lead-in", "value": True}]}),
            ("duplicate std lead-in second row missing value refused",
             {"visual": _rows + [{"id": "lead-in"}], "structure": []}),
            ("duplicate std lead-in first row banana refused",
             {"visual": [{"id": "lead-in", "value": "banana"}] + _rows,
              "structure": []})]:
        checks.append((label + " (r8)", bool(errs(good, std=std_file(std_doc)))))
    _zw = "\u200b"
    for label, extra in [
            ("zero-width duplicate result FAILED", f"res{_zw}ult: FAILED\n"),
            ("zero-width suffix duplicate result FAILED", f"result{_zw}: FAILED\n"),
            ("indented zero-width duplicate result FAILED", f"  res{_zw}ult: FAILED\n"),
            ("zero-width second beat", f"beat{_zw}: b2\n"),
            ("zero-width second asset", f"asset{_zw}: asset-9\n"),
            ("BOM duplicate result FAILED", "\ufeffresult: FAILED\n"),
            ("link-reference duplicate result FAILED", "[result]: FAILED\n"),
            ("bare-table duplicate result FAILED", "result | FAILED\n"),
            ("bold plain FAILED line", "**FAILED**\n"),
            ("heading plain FAILED line", "## FAILED\n")]:
        open(note_p, "w").write(_honest_note + extra)
        with contextlib.redirect_stdout(io.StringIO()):
            rc = cmd_note({"record": note_p, "instance": "X-1", "unit": unit_p,
                           "manifest": manifest, "beat": "b1", "element": "el-1",
                           "anchor": "b1.w1", "standards": standards})
        checks.append((f"note {label} refused (r8)", rc == 1))
    open(note_p, "w").write(_honest_note.replace(
        "result: visual layer added cleanly", "result: added unsuccessfully today"))
    with contextlib.redirect_stdout(io.StringIO()):
        rc = cmd_note({"record": note_p, "instance": "X-1", "unit": unit_p,
                       "manifest": manifest, "beat": "b1", "element": "el-1",
                       "anchor": "b1.w1", "standards": standards})
    checks.append(("note unsuccessfully result refused (r8)", rc == 1))
    ok = 0
    for label, passed in checks:
        ok += bool(passed)
        print(("PASS " if passed else "FAIL ") + "visuals probe: " + label)
    print(f"visuals probe {ok}/{len(checks)}")
    return 0 if ok == len(checks) else 1


def parse(argv):
    a = {"record": argv[1]} if len(argv) > 1 and not argv[1].startswith("--") else {}
    i = 2 if a else 1
    while i < len(argv):
        if argv[i].startswith("--") and i + 1 < len(argv):
            a[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            raise SystemExit(f"usage: bad arg {argv[i]}")
    return a


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] in ("probe", "--selftest"):
        sys.exit(probe())
    cmds = {"element": cmd_element, "note": cmd_note,
            "add-one": cmd_add_one, "changed": cmd_changed}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        print(__doc__)
        sys.exit(2)
    try:
        sys.exit(cmds[sys.argv[1]](parse(sys.argv[1:])))
    except (OSError, ValueError, KeyError) as e:
        print(f"UNREADABLE: {e}")
        sys.exit(2)
