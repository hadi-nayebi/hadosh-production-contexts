#!/usr/bin/env python3
"""visual_checks — deterministic proofs for BEAT-VISUAL-ADD (Noema r2).

The element schema is the one compartments/3 already defines and the player
already reads: beat.visual.layers[] with time pointers. There is no
beats[].visuals[] shape; this checker refuses it by name so a type can never
promise a shape nothing reads.

Usage (exit 0 ok, 1 refused, 2 usage/unreadable):
  probe
        Runnable HELD-gate probe: plants a good layer plus ghost-anchor,
        unknown-standard, duplicate-asset and visuals[] variants on a
        synthetic unit and proves compartments_core reads layers (findings on
        the ghost anchor / unknown std) and this checker refuses the rest.
        Exit 0 = the visuals checks exist and bite; claimable is measured.
  element UNIT --beat ID --element ID --asset ID --manifest MANIFEST.json
          --anchor WORD_ID --standards STD_JSON
        Exactly one layer with --element id in beat --beat's visual.layers;
        its asset == --asset and that asset is a manifest entry (exactly
        once); no other layer on the beat uses the same asset; time is
        [appear, leave], appear is a word pointer to --anchor, and --anchor
        is a word item in this unit; every off "std:<name>" names a standard
        in --standards; no "visuals" key anywhere in the unit.
  note NOTE --instance ID --unit UNIT --manifest MANIFEST.json
       --beat ID --element ID --anchor WORD_ID
        Submit note bound to reality: exactly one line each of instance/
        beat/element/anchor/asset/result; beat/element/anchor equal the
        resolve values AND the element really sits on that beat anchored at
        that word with an asset in the manifest; result 3+ distinct words.
  --selftest   planted good/bad cases (same plants as probe, asserted)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "compartments"))


def load(p):
    with open(p) as f:
        return json.load(f)


def beats_of(doc):
    u = doc.get("unit") if isinstance(doc, dict) else None
    return (u or {}).get("beats") or []


def word_ids(doc):
    out = set()
    for b in beats_of(doc):
        items = (((b.get("audio") or {}).get("words") or {}).get("items") or [])
        for w in items:
            if isinstance(w, dict) and w.get("id"):
                out.add(w["id"])
    return out


def manifest_entry(manifest, eid):
    m = load(manifest)
    ents = m.get("entries") if isinstance(m, dict) and isinstance(m.get("entries"), list) else None
    if ents is not None:
        hit = [e for e in ents if isinstance(e, dict) and e.get("id") == eid]
        if len(hit) != 1:
            return None, [f"manifest entry {eid!r}: found {len(hit)}, want exactly 1"]
        return hit[0], []
    if isinstance(m, dict) and isinstance(m.get(eid), dict):
        return m[eid], []
    return None, [f"manifest entry {eid!r} missing"]


def std_names(path):
    """Named timing/visual standards: {name: value} dicts anywhere in the file,
    or standards groups of {id, ...} rows. Returns the set of usable names."""
    doc = load(path)
    names = set()

    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get("id"), str):
                names.add(x["id"])
            for k, v in x.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    names.add(k)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    walk(doc)
    return names


def has_visuals_key(x):
    if isinstance(x, dict):
        return "visuals" in x or any(has_visuals_key(v) for v in x.values())
    if isinstance(x, list):
        return any(has_visuals_key(v) for v in x)
    return False


def element_errs(doc, beat_id, element_id, asset_id, manifest, anchor, standards):
    errs = []
    if has_visuals_key(doc):
        errs.append("unit carries a 'visuals' key: compartments/3 shape is beat.visual.layers[], "
                    "nothing reads visuals[]")
    beat = [b for b in beats_of(doc) if b.get("id") == beat_id]
    if len(beat) != 1:
        return errs + [f"beat {beat_id!r}: found {len(beat)}, want exactly 1"]
    layers = ((beat[0].get("visual") or {}).get("layers") or [])
    hit = [l for l in layers if isinstance(l, dict) and l.get("id") == element_id]
    if len(hit) != 1:
        return errs + [f"element {element_id!r} in {beat_id}.visual.layers: found {len(hit)}, want exactly 1"]
    el = hit[0]
    if el.get("asset") != asset_id:
        errs.append(f"element asset {el.get('asset')!r} != resolve asset {asset_id!r}")
    _, merrs = manifest_entry(manifest, asset_id)
    errs += merrs
    dup = [l.get("id") for l in layers if isinstance(l, dict) and l.get("asset") == asset_id]
    if len(dup) != 1:
        errs.append(f"asset {asset_id!r} used by layers {dup} on beat {beat_id}: duplicate asset on beat")
    ids = [l.get("id") for b in beats_of(doc)
           for l in ((b.get("visual") or {}).get("layers") or []) if isinstance(l, dict)]
    if ids.count(element_id) != 1:
        errs.append(f"element id {element_id!r} defined {ids.count(element_id)} times in unit")
    t = el.get("time")
    if not (isinstance(t, list) and len(t) == 2):
        errs.append(f"element time {t!r} is not [appear, leave]")
        t = [None, None]
    appear = t[0]
    if not (isinstance(appear, dict) and appear.get("word") == anchor):
        errs.append(f"element appear {appear!r} is not a word pointer to anchor {anchor!r}")
    if anchor not in word_ids(doc):
        errs.append(f"anchor word {anchor!r} is not a word item in this unit")
    names = std_names(standards) if standards else set()
    for end in t:
        if isinstance(end, dict):
            off = end.get("off", 0.0)
            if isinstance(off, str):
                if not off.startswith("std:") or off[4:] not in names:
                    errs.append(f"off {off!r} does not name a standard in {standards}")
            elif isinstance(off, bool) or not isinstance(off, (int, float)):
                errs.append(f"off {off!r} is neither a number nor std:<name>")
    return errs


def cmd_element(a):
    doc = load(a["record"])
    errs = element_errs(doc, a["beat"], a["element"], a["asset"],
                        a["manifest"], a["anchor"], a.get("standards"))
    for e in errs:
        print("FINDING", e)
    print(f"element: {'PASS' if not errs else str(len(errs)) + ' finding(s)'}")
    return 1 if errs else 0


def cmd_note(a):
    if not os.path.exists(a["record"]) or os.path.getsize(a["record"]) == 0:
        print("FINDING note missing or empty")
        return 1
    text = open(a["record"], encoding="utf-8").read()
    errs, vals = [], {}
    for k in ("instance", "beat", "element", "anchor", "asset", "result"):
        hits = re.findall(rf"^{k}:[ \t]*(\S.*?)\s*$", text, re.M)
        if len(hits) != 1:
            errs.append(f"note `{k}:` present {len(hits)} times, want exactly 1")
        else:
            vals[k] = hits[0]
    if vals.get("instance") != a["instance"]:
        errs.append(f"note instance {vals.get('instance')!r} != {a['instance']!r}")
    for k in ("beat", "element", "anchor"):
        if vals.get(k) != a[k]:
            errs.append(f"note {k} {vals.get(k)!r} != resolve {a[k]!r}")
    if len({w.strip(" .,:;").lower() for w in re.split(r"\s+", vals.get("result", "")) if w.strip(" .,:;")}) < 3:
        errs.append("note result needs 3+ distinct words")
    doc = load(a["unit"])
    # asset in the note must be the element's real asset and a manifest entry;
    # beat/element/anchor must be real in the unit, not just equal to resolve.
    beat = [b for b in beats_of(doc) if b.get("id") == a["beat"]]
    layers = ((beat[0].get("visual") or {}).get("layers") or []) if len(beat) == 1 else []
    hit = [l for l in layers if isinstance(l, dict) and l.get("id") == a["element"]]
    if len(hit) != 1:
        errs.append(f"element {a['element']!r} not on beat {a['beat']!r} in the unit")
    else:
        if vals.get("asset") != hit[0].get("asset"):
            errs.append(f"note asset {vals.get('asset')!r} != element asset {hit[0].get('asset')!r}")
        _, merrs = manifest_entry(a["manifest"], hit[0].get("asset"))
        errs += merrs
        appear = (hit[0].get("time") or [None])[0]
        if not (isinstance(appear, dict) and appear.get("word") == a["anchor"]):
            errs.append(f"element appear {appear!r} does not point at anchor {a['anchor']!r}")
    if a["anchor"] not in word_ids(doc):
        errs.append(f"anchor word {a['anchor']!r} is not a word item in this unit")
    for e in errs:
        print("FINDING", e)
    print(f"note: {'PASS' if not errs else str(len(errs)) + ' finding(s)'}")
    return 1 if errs else 0


def _synthetic(layer):
    return {"schema": "compartments/3", "unit": {
        "id": "u-probe", "visual": {"background": {"asset": "bg"}},
        "beats": [{"id": "b1",
                   "audio": {"take": "t.wav", "take_dur_s": 3.0,
                             "words": {"items": [{"id": "b1.w1", "t0": 0.0, "t1": 0.5},
                                                 {"id": "b1.w2", "t0": 0.6, "t1": 1.0}]}},
                   "visual": {"layers": [layer]}}]}}


def probe():
    """Planted proof the layers checks exist and bite (the HELD gate, measured)."""
    import tempfile
    import compartments_core as core
    d = tempfile.mkdtemp()
    manifest = os.path.join(d, "manifest.json")
    json.dump({"entries": [{"id": "asset-1", "kind": "image", "path": "a.png"}]},
              open(manifest, "w"))
    standards = os.path.join(d, "standards.json")
    json.dump({"visual": [{"id": "lead-in", "value": 0.1}, {"id": "gap", "value": 0.2}]},
              open(standards, "w"))
    good = {"id": "el-1", "asset": "asset-1",
            "time": [{"word": "b1.w1", "off": "std:lead-in"}, {"voice_end": True, "off": "std:gap"}]}
    checks = []
    checks.append(("good layer passes element check",
                   not element_errs(_synthetic(good), "b1", "el-1", "asset-1",
                                    manifest, "b1.w1", standards)))
    ghost = dict(good, time=[{"word": "nosuchword", "off": "std:lead-in"}, {"voice_end": True}])
    checks.append(("ghost anchor refused by element check",
                   bool(element_errs(_synthetic(ghost), "b1", "el-1", "asset-1",
                                     manifest, "nosuchword", standards))))
    core_findings = core.check_unit(_synthetic(ghost), {"lead-in": 0.1, "gap": 0.2})
    checks.append(("compartments_core reads layers (ghost anchor finding)",
                   any(str(f.get("element", "")).startswith("el-1") for f in core_findings)))
    bad_std = dict(good, time=[{"word": "b1.w1", "off": "std:banana"}, {"voice_end": True}])
    checks.append(("unknown std off refused",
                   bool(element_errs(_synthetic(bad_std), "b1", "el-1", "asset-1",
                                     manifest, "b1.w1", standards))))
    checks.append(("asset absent from manifest refused",
                   bool(element_errs(_synthetic(dict(good, asset="ghost-asset")),
                                     "b1", "el-1", "ghost-asset", manifest, "b1.w1", standards))))
    dup_doc = _synthetic(good)
    dup_doc["unit"]["beats"][0]["visual"]["layers"].append(
        {"id": "el-2", "asset": "asset-1", "time": [{"word": "b1.w2"}, {"voice_end": True}]})
    checks.append(("duplicate asset on beat refused",
                   bool(element_errs(dup_doc, "b1", "el-1", "asset-1", manifest, "b1.w1", standards))))
    old_doc = _synthetic(good)
    old_doc["unit"]["beats"][0]["visuals"] = [
        {"id": "el-1", "asset": "ghost-asset", "layer": "banana", "position": "nowhere",
         "appear": {"anchor": "nosuchword", "off": "banana"},
         "leave": {"anchor": "alsono", "off": "banana"}}]
    checks.append(("visuals[] shape refused by name",
                   bool(element_errs(old_doc, "b1", "el-1", "asset-1", manifest, "b1.w1", standards))))
    ok = 0
    for label, passed in checks:
        ok += bool(passed)
        print(("PASS " if passed else "FAIL ") + "visuals probe: " + label)
    print(f"visuals probe {ok}/{len(checks)}")
    return 0 if ok == len(checks) else 1


def parse(argv):
    a = {"record": argv[1]} if len(argv) > 1 else {}
    i = 2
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
    if len(sys.argv) < 3 or sys.argv[1] not in ("element", "note"):
        print(__doc__)
        sys.exit(2)
    try:
        sys.exit({"element": cmd_element, "note": cmd_note}[sys.argv[1]](parse(sys.argv[1:])))
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as e:
        print(f"UNREADABLE: {e}")
        sys.exit(2)
