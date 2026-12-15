#!/usr/bin/env python3
"""scene_check.py — proof command for SCENE-FILL (video-agnostic; Noema SCENE-FILL r3).

  scene_check.py <unit_file> --scene <scene_id> --registry <asset_registry>
  scene_check.py --selftest

Proves what scene-note does not: the scene's beat_ids are a contiguous slice
of the unit beats in order, scene_id is set on exactly those beats, every
{anchor, off} in the scene anchors inside the range, the background is
registered in the asset registry (status registered) or is the void
(background "void" / visible false), and the scene stores no time.
Exit 0 = pass, 1 = refused with reason, 2 = usage.
"""
import json, os, re, sys, tempfile

TIME_KEYS = {"time", "start", "end", "duration", "at_s", "seconds", "timestamp",
             "start_s", "end_s", "duration_s", "t"}

def _walk(x, path="scene"):
    if isinstance(x, dict):
        yield path, x
        for k, v in x.items():
            yield from _walk(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _walk(v, f"{path}[{i}]")

def check(unit_file, scene_id, registry_file):
    try:
        unit = json.load(open(unit_file, encoding="utf-8"))["unit"]
        scenes, beats = unit["scenes"], unit["beats"]
    except Exception as e:
        return [f"unit file unreadable: {e}"]
    errs = []
    hits = [s for s in scenes if isinstance(s, dict) and s.get("id") == scene_id]
    if len(hits) != 1:
        return [f"scene {scene_id} found {len(hits)} times in unit file"]
    scene = hits[0]
    beat_ids = scene.get("beat_ids")
    if not isinstance(beat_ids, list) or not beat_ids or not all(isinstance(b, str) for b in beat_ids):
        return ["scene beat_ids is not a non-empty list of beat ids (the filled scene carries beat_ids explicitly)"]
    all_ids = [b.get("id") for b in beats if isinstance(b, dict)]
    # Contiguity: beat_ids is one consecutive slice of the unit beats, in order.
    idx = [all_ids.index(b) if b in all_ids else -1 for b in beat_ids]
    if -1 in idx:
        errs.append(f"beat_ids not in unit beats: {[b for b, i in zip(beat_ids, idx) if i < 0]}")
    elif idx != list(range(idx[0], idx[0] + len(idx))):
        errs.append(f"beat_ids {beat_ids} are not a contiguous range of unit beats {all_ids}")
    assigned = [b["id"] for b in beats if isinstance(b, dict) and b.get("scene_id") == scene_id]
    if assigned != beat_ids:
        errs.append(f"beats with scene_id {assigned} != scene beat_ids {beat_ids}")
    # Background: registered pointer or void, never an unregistered thing.
    bg = scene.get("background")
    pointer = None
    if bg == "void" or (isinstance(bg, dict) and bg.get("visible") is False):
        pointer = None
    elif isinstance(bg, str) and bg.strip():
        pointer = bg.strip()
    elif isinstance(bg, dict):
        pointer = bg.get("pointer") or bg.get("id") or bg.get("asset_id") or bg.get("path")
        if bg.get("visible") is False:
            pointer = None
    if bg is None or (isinstance(bg, dict) and not bg):
        errs.append("scene background missing/empty (registered pointer or void required)")
    elif pointer is not None:
        try:
            reg = json.load(open(registry_file, encoding="utf-8"))
            entries = reg.get("entries", []) if isinstance(reg, dict) else []
        except Exception as e:
            entries = []
            errs.append(f"asset registry unreadable: {e}")
        ok = any(isinstance(en, dict) and en.get("status") == "registered"
                 and pointer in (en.get("id"), en.get("asset_path")) for en in entries)
        if not ok:
            errs.append(f"background {pointer!r} is not a registered asset in {registry_file} "
                        "(registered-or-void; scene-note alone is not registry proof)")
    # Anchors inside the range; no stored time anywhere in the scene.
    for path, d in _walk(scene):
        for k in d:
            if k in TIME_KEYS and isinstance(d[k], (int, float)):
                errs.append(f"{path}.{k} stores time ({d[k]}); a scene stores no time, anchors only")
        if "anchor" in d:
            a = d["anchor"]
            if not isinstance(a, str) or not any(a == b or a.startswith(b + ":") or a.startswith(b + "/")
                                                 or a.startswith(b + "#") for b in beat_ids):
                errs.append(f"{path}.anchor {a!r} does not anchor to a beat inside the range {beat_ids}")
            if "off" in d and not (isinstance(d["off"], (int, float)) and not isinstance(d["off"], bool)
                                   or isinstance(d["off"], str) and d["off"].strip()):
                errs.append(f"{path}.off {d['off']!r} is not a number or named offset")
    return errs

def selftest():
    d = tempfile.mkdtemp(); n = 0
    def w(name, obj):
        p = os.path.join(d, name); open(p, "w").write(json.dumps(obj)); return p
    reg = w("reg.json", {"entries": [{"id": "bg-1", "status": "registered", "asset_path": "assets/bg1.png"}]})
    def unit(scene, beats=None):
        return w("u.json", {"unit": {"scenes": [scene], "beats": beats or [
            {"id": "b1", "scene_id": "S1"}, {"id": "b2", "scene_id": "S1"}, {"id": "b3", "scene_id": None}]}})
    good = {"id": "S1", "beat_ids": ["b1", "b2"], "background": "bg-1", "setting": "room",
            "state": "filled", "elements": [{"kind": "camera", "anchor": "b1:door", "off": 0.5}]}
    assert check(unit(good), "S1", reg) == []; n += 1
    void = dict(good, background="void")
    assert check(unit(void), "S1", reg) == []; n += 1
    def bad(scene, want, beats=None):
        nonlocal n
        e = check(unit(scene, beats), "S1", reg)
        assert any(want in x for x in e), (want, e); n += 1
    # Noema SCENE-FILL r3 plants
    bad(dict(good, beat_ids=["b1", "b3"]), "not a contiguous",
        beats=[{"id": "b1", "scene_id": "S1"}, {"id": "b2", "scene_id": None}, {"id": "b3", "scene_id": "S1"}])
    bad(dict(good, background="unregistered-thing"), "not a registered asset")
    bad({k: v for k, v in good.items() if k != "beat_ids"}, "beat_ids")
    bad(dict(good, elements=[{"kind": "camera", "anchor": "b3:door", "off": 0}]), "does not anchor")
    bad(dict(good, elements=[{"kind": "camera", "anchor": "b1", "off": 0, "start_s": 12.5}]), "stores time")
    bad(good, "scene_id", beats=[{"id": "b1", "scene_id": "S1"}, {"id": "b2", "scene_id": None},
                                 {"id": "b3", "scene_id": None}])
    bad(dict(good, background={}), "missing/empty")
    print(f"scene_check selftest PASS {n}/{n}")

if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit(0)
    args = sys.argv[1:]
    def arg(name):
        return args[args.index(name) + 1] if name in args else None
    if not args or not arg("--scene") or not arg("--registry"):
        print(__doc__); sys.exit(2)
    errs = check(args[0], arg("--scene"), arg("--registry"))
    print("\n".join(errs) or "PASS"); sys.exit(1 if errs else 0)
