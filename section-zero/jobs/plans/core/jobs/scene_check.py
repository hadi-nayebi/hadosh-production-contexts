#!/usr/bin/env python3
"""scene_check.py — proof command for SCENE-FILL (video-agnostic; Noema SCENE-FILL r3+r4).

  scene_check.py <unit_file> --scene <scene_id> --registry <asset_registry>
                 --beat-ids b1,b2 [--off-max S]
  scene_check.py --selftest

Proves what scene-note does not: the filled scene is exactly the pinned
range in order, scene_id is set on exactly those beats, the record is
exactly {id, beat_ids, background, setting, state, camera, light,
material, grammar, motion} with camera moves anchored {anchor, off} to
real words inside the range and bounded offsets, the background is the
exact {pointer, visible} shape naming a registered background-kind
asset (visible true) or the void (pointer "void", visible false), and
the scene stores no time under any renamed/string form. Unit and
registry JSON load strictly: duplicate keys at any level and
non-finite constants refuse. Exit 0 = pass, 1 = refused, 2 = usage.
"""
import json, math, os, re, sys, tempfile, unicodedata

# r4: stored time under renamed/string forms sealed (time as string,
# start_time, at, frame, duration_ms, startS, t as string, nested).
TIME_KEYS = {"time", "start", "end", "duration", "at", "frame", "timestamp",
             "seconds", "t", "starts", "ends", "durations", "durationms",
             "starttime", "endtime", "ats", "durations2"}
SCENE_KEYS = {"id", "beat_ids", "background", "setting", "state",
              "camera", "light", "material", "grammar", "motion"}

def _visible(s):
    # wake1803: a zero-width/format-only string is not non-empty.
    return isinstance(s, str) and any(
        not c.isspace() and unicodedata.category(c) != "Cf" for c in s)

def _strict_load(path):
    def no_dup(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"duplicate JSON key {k!r}")
            out[k] = v
        return out
    def no_const(c):
        raise ValueError(f"non-finite JSON constant {c}")
    return json.load(open(path, encoding="utf-8"),
                     object_pairs_hook=no_dup, parse_constant=no_const)

def _walk(x, path="scene"):
    if isinstance(x, dict):
        yield path, x
        for k, v in x.items():
            yield from _walk(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _walk(v, f"{path}[{i}]")

def _beat_words(b):
    words = set()
    texts = [b.get("text")]
    a = b.get("audio") if isinstance(b.get("audio"), dict) else {}
    texts.append(a.get("transcript"))
    for t in texts:
        if isinstance(t, str):
            words |= set(re.findall(r"[A-Za-z0-9']+", t))
    items = ((a.get("words") or {}).get("items")
             if isinstance(a.get("words"), dict) else None)
    if isinstance(items, list):
        words |= {str(it.get("w", "")) for it in items
                  if isinstance(it, dict)}
    if isinstance(b.get("words"), list):
        words |= {str(w) for w in b["words"]}
    return words

def check(unit_file, scene_id, registry_file, beat_ids_pin=None, off_max=30.0):
    try:
        unit = _strict_load(unit_file)["unit"]
        scenes, beats = unit["scenes"], unit["beats"]
        if not isinstance(scenes, list) or not isinstance(beats, list):
            raise ValueError("unit scenes/beats are not lists")
    except Exception as e:
        return [f"unit file unreadable/strict JSON refused: {e}"]
    errs = []
    all_ids = [b.get("id") if isinstance(b, dict) else None for b in beats]
    if len(set(all_ids)) != len(all_ids) or None in all_ids:
        errs.append(f"duplicate or missing beat records: {all_ids}")
    hits = [s for s in scenes if isinstance(s, dict) and s.get("id") == scene_id]
    if len(hits) != 1:
        return errs + [f"scene {scene_id} found {len(hits)} times in unit file"]
    scene = hits[0]
    # r4: exact filled record; a scene with only id/beat_ids/background
    # and extra banana/winner keys sealed before.
    if set(scene) != SCENE_KEYS:
        errs.append(f"scene keys {sorted(scene)} != exact filled record {sorted(SCENE_KEYS)}")
    beat_ids = scene.get("beat_ids")
    if not isinstance(beat_ids, list) or not beat_ids or not all(isinstance(b, str) for b in beat_ids):
        return errs + ["scene beat_ids is not a non-empty list of beat ids (the filled scene carries beat_ids explicitly)"]
    # r4: pinned range; subset b1 and shifted b2,b3 against pinned
    # b1,b2 sealed on every deliverable before.
    if beat_ids_pin is not None and beat_ids != list(beat_ids_pin):
        errs.append(f"scene beat_ids {beat_ids} != pinned range {list(beat_ids_pin)}")
    idx = [all_ids.index(b) if b in all_ids else -1 for b in beat_ids]
    if -1 in idx:
        errs.append(f"beat_ids not in unit beats: {[b for b, i in zip(beat_ids, idx) if i < 0]}")
    elif idx != list(range(idx[0], idx[0] + len(idx))):
        errs.append(f"beat_ids {beat_ids} are not a contiguous range of unit beats {all_ids}")
    assigned = [b["id"] for b in beats if isinstance(b, dict) and b.get("scene_id") == scene_id]
    if assigned != beat_ids:
        errs.append(f"beats with scene_id {assigned} != scene beat_ids {beat_ids}")
    for other in scenes:
        if isinstance(other, dict) and other is not scene:
            ob = other.get("beat_ids")
            if isinstance(ob, list) and set(ob) & set(beat_ids):
                errs.append(f"adjacent scene {other.get('id')} also claims beats {sorted(set(ob) & set(beat_ids))}")
    for k in ("setting", "state", "light", "material", "grammar", "motion"):
        if not _visible(scene.get(k)):
            errs.append(f"scene {k} {scene.get(k)!r} is not a non-empty string")
    # Background: one exact shape, shared with scene-note (r4).
    bg = scene.get("background")
    if not isinstance(bg, dict) or set(bg) != {"pointer", "visible"}:
        errs.append("scene background is not the exact {pointer, visible} shape")
    else:
        pointer, visible = bg["pointer"], bg["visible"]
        if not isinstance(pointer, str) or not pointer.strip():
            errs.append(f"scene background pointer {pointer!r} is not a non-empty string")
        elif not isinstance(visible, bool):
            errs.append(f"scene background visible {visible!r} is not a boolean")
        elif (pointer == "void") != (visible is False):
            errs.append("void background must carry visible false; a registered pointer visible true")
        elif pointer != "void":
            try:
                reg = _strict_load(registry_file)
                entries = reg.get("entries") if isinstance(reg, dict) else None
                if not isinstance(entries, list):
                    raise ValueError("registry entries is not a list")
            except Exception as e:
                entries = []
                errs.append(f"asset registry unreadable/strict JSON refused: {e}")
            ids = [en.get("id") for en in entries if isinstance(en, dict)]
            if len(set(ids)) != len(ids):
                errs.append(f"duplicate registry entries for one id: {ids}")
            hit = [en for en in entries if isinstance(en, dict)
                   and pointer in (en.get("id"), en.get("asset_path"))]
            if len(hit) != 1:
                errs.append(f"background {pointer!r} found {len(hit)} times in registry")
            else:
                en = hit[0]
                kind = en.get("kind") or en.get("role") or en.get("medium")
                if en.get("status") != "registered":
                    errs.append(f"background {pointer!r} is not a registered asset")
                if kind != "background":
                    errs.append(f"background {pointer!r} registry kind {kind!r} is not background")
    # Camera moves: anchored to real words inside the range, bounded
    # numeric or named (std:<name>) offsets (r4).
    camera = scene.get("camera")
    if not isinstance(camera, list) or not camera:
        errs.append(f"scene camera {camera!r} is not a non-empty list of moves")
    else:
        by_id = {b.get("id"): b for b in beats if isinstance(b, dict)}
        seen_moves = [json.dumps(mv, sort_keys=True) for mv in camera]
        if len(set(seen_moves)) != len(seen_moves):  # wake1803
            errs.append("scene camera carries a duplicated identical move")
        for i, mv in enumerate(camera):
            if not isinstance(mv, dict) or set(mv) != {"anchor", "off", "move"}:
                errs.append(f"camera[{i}] keys {sorted(mv) if isinstance(mv, dict) else mv!r} != exact anchor/off/move")
                continue
            if not _visible(mv["move"]):
                errs.append(f"camera[{i}].move is not a non-empty string")
            a = mv["anchor"]
            m = re.fullmatch(r"([A-Za-z0-9._-]+)(?::([A-Za-z0-9']+))?", a) if isinstance(a, str) else None
            if not m or m.group(1) not in beat_ids:
                errs.append(f"camera[{i}].anchor {a!r} does not anchor to a beat inside the range {beat_ids}")
            elif m.group(2) and m.group(2) not in _beat_words(by_id.get(m.group(1), {})):  # wake1803: exact case only
                errs.append(f"camera[{i}].anchor {a!r} names no real word of beat {m.group(1)}")
            off = mv["off"]
            if isinstance(off, bool) or not (
                    (isinstance(off, (int, float)) and math.isfinite(off)
                     and abs(off) <= off_max)
                    or (isinstance(off, str)
                        and re.fullmatch(r"std:[A-Za-z0-9._-]+", off))):
                errs.append(f"camera[{i}].off {off!r} is not a bounded number (|off| <= {off_max}) or std:<name> offset")
    # No stored time anywhere in the scene, any spelling or type.
    for path, d in _walk(scene):
        for k in d:
            if re.sub(r"[^a-z0-9]", "", k.lower()) in TIME_KEYS:
                errs.append(f"{path}.{k} stores time ({d[k]!r}); a scene stores no time, anchors only")
    return errs

def selftest():
    d = tempfile.mkdtemp(); n = 0
    def w(name, obj):
        p = os.path.join(d, name)
        open(p, "w").write(obj if isinstance(obj, str) else json.dumps(obj)); return p
    reg = w("reg.json", {"entries": [{"id": "bg-1", "kind": "background",
                                      "status": "registered", "asset_path": "assets/bg1.png"}]})
    beats = [{"id": "b1", "scene_id": "S1", "text": "door opens wide"},
             {"id": "b2", "scene_id": "S1", "text": "light falls"},
             {"id": "b3", "scene_id": None, "text": "later"}]
    def unit(scene, bts=None, scenes=None):
        return w("u.json", {"unit": {"scenes": scenes or [scene],
                                     "beats": bts or beats}})
    good = {"id": "S1", "beat_ids": ["b1", "b2"],
            "background": {"pointer": "bg-1", "visible": True},
            "setting": "room", "state": "filled",
            "camera": [{"anchor": "b1:door", "off": 0.5, "move": "push in"}],
            "light": "soft key", "material": "matte", "grammar": "wide to close",
            "motion": "background drifts slowly"}
    assert check(unit(good), "S1", reg, ["b1", "b2"]) == []; n += 1
    void = dict(good, background={"pointer": "void", "visible": False})
    assert check(unit(void), "S1", reg, ["b1", "b2"]) == []; n += 1
    def bad(scene, want, bts=None, scenes=None, pin=("b1", "b2"), registry=None):
        nonlocal n
        e = check(unit(scene, bts, scenes), "S1", registry or reg, list(pin))
        assert any(want in x for x in e), (want, e); n += 1
    # Noema SCENE-FILL r3 plants
    bad(dict(good, beat_ids=["b1", "b3"]), "not a contiguous",
        bts=[dict(beats[0]), dict(beats[1], scene_id=None), dict(beats[2], scene_id="S1")],
        pin=("b1", "b3"))
    bad(dict(good, background={"pointer": "unregistered-thing", "visible": True}),
        "found 0 times")
    bad({k: v for k, v in good.items() if k != "beat_ids"}, "beat_ids")
    bad(dict(good, camera=[{"anchor": "b3:later", "off": 0, "move": "pan"}]),
        "does not anchor")
    bad(good, "scene_id", bts=[dict(beats[0]), dict(beats[1], scene_id=None), beats[2]])
    bad(dict(good, background={}), "exact {pointer, visible}")
    # r4 plants: pinned range
    bad(dict(good, beat_ids=["b1"]), "pinned range",
        bts=[dict(beats[0]), dict(beats[1], scene_id=None), beats[2]])
    bad(dict(good, beat_ids=["b2", "b3"]), "pinned range",
        bts=[dict(beats[0], scene_id=None), beats[1], dict(beats[2], scene_id="S1")])
    # r4: exact record and field types
    bad({"id": "S1", "beat_ids": ["b1", "b2"],
         "background": {"pointer": "bg-1", "visible": True}}, "exact filled record")
    bad(dict(good, banana=1), "exact filled record")
    bad(dict(good, winner="me"), "exact filled record")
    bad(dict(good, camera="banana"), "camera")
    for k in ("light", "material", "grammar", "motion"):
        for v in (3, None, ["x"], {"x": 1}):
            bad(dict(good, **{k: v}), k)
    bad(dict(good, camera=[{"anchor": "b1:banana", "off": 0, "move": "pan"}]),
        "no real word")
    for off, want in ((-99999, "off"), ("banana", "off"), (float("nan"), "strict")):
        bad(dict(good, camera=[{"anchor": "b1:door", "off": off, "move": "pan"}]),
            want)
    # r4: background shape/kind/registry duplicates
    aud = w("reg-aud.json", {"entries": [{"id": "bg-1", "kind": "audio",
                                          "status": "registered"}]})
    bad(good, "kind", registry=aud)
    bad(dict(good, background={"pointer": "nope", "visible": False}), "void background")
    bad(dict(good, background={"pointer": "void", "visible": True}), "void background")
    dupreg = w("reg-dup.json", {"entries": [
        {"id": "bg-1", "kind": "background", "status": "retired"},
        {"id": "bg-1", "kind": "background", "status": "registered"}]})
    bad(good, "duplicate registry", registry=dupreg)
    # r4: stored-time variants
    for k, v in (("time", "1"), ("start_time", 1), ("at", 1), ("frame", 3),
                 ("duration_ms", 5), ("startS", 1), ("t", "1")):
        bad(dict(good, camera=[{"anchor": "b1:door", "off": 0, "move": "pan", k: v}]),
            "stores time")
    bad(dict(good, motion={"start_time": 1}), "stores time")
    # r4: duplicate JSON keys / duplicated beat / adjacent scene
    dup = w("dup.json", '{"unit": {"scenes": [{"id": "S1", "beat_ids": ["b1"],'
            ' "beat_ids": ["b1", "b2"]}], "beats": []}}')
    assert check(dup, "S1", reg, ["b1", "b2"]); n += 1
    bad(good, "duplicate or missing beat", bts=beats + [dict(beats[0])])
    bad(good, "also claims", scenes=[good, dict(good, id="S2")])
    # wake1803 hardening plants
    for k in ("setting", "state", "light", "material", "grammar", "motion"):
        bad(dict(good, **{k: "\u200b\u200c\ufeff"}), k)
    bad(dict(good, camera=[{"anchor": "b1:Door", "off": 0, "move": "pan"}]),
        "no real word")
    bad(dict(good, camera=good["camera"] * 2), "duplicated identical")
    two = dict(good, camera=good["camera"] + [
        {"anchor": "b2:light", "off": 0, "move": "pan"}])
    assert check(unit(two), "S1", reg, ["b1", "b2"]) == []; n += 1
    print(f"scene_check selftest PASS {n}/{n}")

if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit(0)
    args = sys.argv[1:]
    def arg(name):
        return args[args.index(name) + 1] if name in args else None
    if not args or not arg("--scene") or not arg("--registry") or not arg("--beat-ids"):
        print(__doc__); sys.exit(2)
    errs = check(args[0], arg("--scene"), arg("--registry"),
                 [x for x in arg("--beat-ids").split(",") if x],
                 float(arg("--off-max")) if arg("--off-max") else 30.0)
    print("\n".join(errs) or "PASS"); sys.exit(1 if errs else 0)
