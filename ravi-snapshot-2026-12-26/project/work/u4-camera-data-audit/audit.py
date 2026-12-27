#!/usr/bin/env python3
"""Unit 4 camera data audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN camera data is declared field by field, never carried silently,
and any divergence from the locked units is declared. Locked Unit 3
precedent: same camera object and data name, lens 35 PERSP, DOF off,
no camera-data animation (measured here from the Unit 3 source dump).

Judge, from the dumps only (no Blender):
- census: every object record in dump-v3 classified; camera data
  records (data.kind CAMERA) judged, scene.camera and counts.cameras
  cross-checked, synonym names (cam/lens/gimbal/steadicam/viewfinder/
  aperture/shutter/photo/flash/snapshot/strobe) outside CAMERA type
  named near-miss. Named unjudged = 0: a malformed record is a
  verdict by name.
- recorded fields (extractor unit1-inventory/inv_method/dump_build.py
  CAMERA branch): kind, name, lib, users, anim, lens, sensor
  (sensor_width), type, dof (dof.use_dof), clip [clip_start,
  clip_end], shift [shift_x, shift_y]. Absent from the dump entirely:
  sensor_fit, sensor_height, ortho_scale, passepartout_alpha,
  show_passepartout, show_limits, show_mist, display_size,
  dof.focus_object, dof.aperture_blades, dof.aperture_rotation,
  dof.aperture_ratio, and the static dof.focus_distance /
  dof.aperture_fstop values (only fcurve ranges are recorded).
  Those are judged on plants only where a field exists in the record
  shape; the GEN check must read them from the built scene.
- verdicts: NONFINITE (any measured value wrong type, non-finite or
  bool; dof not bool; blank name; anim vmin>vmax, nkeys not a
  positive int, span malformed) / UNKNOWN-TYPE (kind or type outside
  the claimed sets, unhashable included; anim path outside the
  claimed camera path vocabulary) / FAIL-RANGE (lens or sensor not
  positive, clip not 0 < start < end, shift pair malformed, users
  below 1, anim span outside the dump frame range) / FAIL-USERS
  (users != referencing object count) / LINKED (lib not local) /
  PASS. Flags beside PASS: dof_on, animated paths, shift nonzero,
  field divergences against the locked Unit 3 reference record.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
TYPES = {"PERSP", "ORTHO", "PANO"}
ANIM_PATHS = {"lens", "sensor_width", "sensor_height", "clip_start",
              "clip_end", "shift_x", "shift_y", "ortho_scale",
              "dof.focus_distance", "dof.aperture_fstop",
              "dof.aperture_blades", "dof.aperture_rotation",
              "dof.aperture_ratio", "passepartout_alpha"}
RECORDED = ["kind", "name", "lib", "users", "anim", "lens", "sensor",
            "type", "dof", "clip", "shift"]
ABSENT = ["sensor_fit", "sensor_height", "ortho_scale",
          "passepartout_alpha", "show_passepartout", "show_limits",
          "show_mist", "display_size", "dof.focus_object",
          "dof.aperture_blades", "dof.aperture_rotation",
          "dof.aperture_ratio", "dof.focus_distance (static)",
          "dof.aperture_fstop (static)"]
SYNONYM = re.compile(r"cam|lens|gimbal|steadicam|viewfinder|aperture|"
                     r"shutter|photo|flash|snapshot|strobe", re.I)
RANK = ["NONFINITE", "UNKNOWN-TYPE", "FAIL-RANGE", "FAIL-USERS",
        "LINKED", "PASS"]


def classify(rec):
    kind = rec.get("kind")
    if not isinstance(kind, str) or kind != "CAMERA":
        return "near-miss"
    return "CAMERA"


def _num(v):
    return (not isinstance(v, bool) and isinstance(v, (int, float))
            and math.isfinite(v))


def judge(rec, refs=None, frames=None, ref=None):
    """rec: one camera data record. refs: referencing object count.
    frames: [first, last] dump frame range. ref: reference record for
    divergence flags. Returns (verdict, flags dict)."""
    flags = {"dof_on": 0, "animated_paths": [], "shift_nonzero": 0,
             "divergences": []}
    if classify(rec) != "CAMERA":
        return "UNKNOWN-TYPE", flags
    name = rec.get("name")
    if not isinstance(name, str) or not name.strip():
        return "NONFINITE", flags
    typ = rec.get("type")
    if not isinstance(typ, str) or typ not in TYPES:
        return "UNKNOWN-TYPE", flags
    for f in ("lens", "sensor"):
        if not _num(rec.get(f)):
            return "NONFINITE", flags
        if rec[f] <= 0:
            return "FAIL-RANGE", flags
    if not isinstance(rec.get("dof"), bool):
        return "NONFINITE", flags
    flags["dof_on"] = int(rec["dof"])
    clip = rec.get("clip")
    if (not isinstance(clip, (list, tuple)) or len(clip) != 2
            or not all(_num(v) for v in clip)):
        return "NONFINITE", flags
    if not 0 < clip[0] < clip[1]:
        return "FAIL-RANGE", flags
    shift = rec.get("shift")
    if (not isinstance(shift, (list, tuple)) or len(shift) != 2
            or not all(_num(v) for v in shift)):
        return "NONFINITE", flags
    flags["shift_nonzero"] = int(any(v != 0 for v in shift))
    users = rec.get("users")
    if isinstance(users, bool) or not isinstance(users, int):
        return "NONFINITE", flags
    if users < 1:
        return "FAIL-RANGE", flags
    if refs is not None and users != refs:
        return "FAIL-USERS", flags
    anim = rec.get("anim")
    if anim is not None:
        if not isinstance(anim, dict) or not isinstance(
                anim.get("fcurves"), list):
            return "NONFINITE", flags
        for fc in anim["fcurves"]:
            if not isinstance(fc, dict):
                return "NONFINITE", flags
            path = fc.get("path")
            if not isinstance(path, str) or path not in ANIM_PATHS:
                return "UNKNOWN-TYPE", flags
            flags["animated_paths"].append(path)
            nk = fc.get("nkeys")
            if isinstance(nk, bool) or not isinstance(nk, int) or nk < 1:
                return "NONFINITE", flags
            for f in ("vmin", "vmax", "v_first", "v_last"):
                if not _num(fc.get(f)):
                    return "NONFINITE", flags
            if fc["vmin"] > fc["vmax"]:
                return "NONFINITE", flags
            span = fc.get("span")
            if (not isinstance(span, (list, tuple)) or len(span) != 2
                    or not all(isinstance(v, int)
                               and not isinstance(v, bool) for v in span)
                    or span[0] > span[1]):
                return "NONFINITE", flags
            if frames is not None and not (
                    frames[0] <= span[0] and span[1] <= frames[1]):
                return "FAIL-RANGE", flags
    if rec.get("lib") != "local":
        return "LINKED", flags
    if ref is not None:
        for f in RECORDED:
            if f == "anim":
                a = sorted(flags["animated_paths"])
                b = sorted(fc["path"] for fc in
                           (ref.get("anim") or {}).get("fcurves", []))
                if a != b:
                    flags["divergences"].append("anim_paths")
            elif rec.get(f) != ref.get(f):
                flags["divergences"].append(f)
    return "PASS", flags


def clean(**kw):
    rec = {"kind": "CAMERA", "name": "Perspective 35 mm", "lib": "local",
           "users": 1, "anim": None, "lens": 35.0, "sensor": 36.0,
           "type": "PERSP", "dof": False, "clip": [0.1, 1000.0],
           "shift": [0.0, 0.0]}
    rec.update(kw)
    return rec


def fc(path="dof.aperture_fstop", **kw):
    d = {"path": path, "idx": 0, "nkeys": 5, "span": [1, 1893],
         "interp": ["BEZIER"], "vmin": 0.64, "vmax": 64.0,
         "v_first": 64.0, "v_last": 64.0}
    d.update(kw)
    return {"action": "A", "action_lib": "local", "fcurves": [d]}


def known_bad():
    nan, inf = float("nan"), float("inf")
    plants = [
        ("clean", clean(), "PASS"),
        ("ortho", clean(type="ORTHO"), "PASS"),
        ("shift-nonzero", clean(shift=[0.1, -0.2]), "PASS"),
        ("dof-on", clean(dof=True), "PASS"),
        ("anim-dof", clean(dof=True, anim=fc()), "PASS"),
        ("lens-nan", clean(lens=nan), "NONFINITE"),
        ("lens-inf", clean(lens=inf), "NONFINITE"),
        ("lens-bool", clean(lens=True), "NONFINITE"),
        ("lens-string", clean(lens="35"), "NONFINITE"),
        ("lens-zero", clean(lens=0.0), "FAIL-RANGE"),
        ("lens-negative", clean(lens=-35.0), "FAIL-RANGE"),
        ("sensor-nan", clean(sensor=nan), "NONFINITE"),
        ("sensor-zero", clean(sensor=0.0), "FAIL-RANGE"),
        ("clip-equal", clean(clip=[10.0, 10.0]), "FAIL-RANGE"),
        ("clip-reversed", clean(clip=[1000.0, 0.1]), "FAIL-RANGE"),
        ("clip-start-zero", clean(clip=[0.0, 1000.0]), "FAIL-RANGE"),
        ("clip-start-negative", clean(clip=[-0.1, 1000.0]), "FAIL-RANGE"),
        ("clip-nan", clean(clip=[nan, 1000.0]), "NONFINITE"),
        ("clip-short", clean(clip=[0.1]), "NONFINITE"),
        ("clip-string", clean(clip="0.1-1000"), "NONFINITE"),
        ("shift-nan", clean(shift=[nan, 0.0]), "NONFINITE"),
        ("shift-string", clean(shift=["0", 0.0]), "NONFINITE"),
        ("type-lowercase", clean(type="persp"), "UNKNOWN-TYPE"),
        ("type-plural", clean(type="PERSPs"), "UNKNOWN-TYPE"),
        ("type-joined", clean(type="PERSPORTHO"), "UNKNOWN-TYPE"),
        ("type-unknown", clean(type="FISHEYE"), "UNKNOWN-TYPE"),
        ("type-unhashable", clean(type=["PERSP"]), "UNKNOWN-TYPE"),
        ("kind-lowercase", clean(kind="camera"), "UNKNOWN-TYPE"),
        ("dof-int-one", clean(dof=1), "NONFINITE"),
        ("dof-int-zero", clean(dof=0), "NONFINITE"),
        ("users-zero", clean(users=0), "FAIL-RANGE"),
        ("users-fractional", clean(users=1.5), "NONFINITE"),
        ("users-bool", clean(users=True), "NONFINITE"),
        ("users-string", clean(users="1"), "NONFINITE"),
        ("name-blank", clean(name="  "), "NONFINITE"),
        ("lib-linked", clean(lib="library.blend"), "LINKED"),
        ("anim-path-unknown", clean(anim=fc("dof.focus_object")),
         "UNKNOWN-TYPE"),
        ("anim-path-lowercase-joined", clean(anim=fc("dofaperturefstop")),
         "UNKNOWN-TYPE"),
        ("anim-vmin-gt-vmax", clean(anim=fc(vmin=65.0)), "NONFINITE"),
        ("anim-vmax-nan", clean(anim=fc(vmax=nan)), "NONFINITE"),
        ("anim-nkeys-zero", clean(anim=fc(nkeys=0)), "NONFINITE"),
        ("anim-nkeys-bool", clean(anim=fc(nkeys=True)), "NONFINITE"),
        ("anim-span-inverted", clean(anim=fc(span=[1893, 1])),
         "NONFINITE"),
        ("anim-span-outside", clean(anim=fc(span=[1, 9999])),
         "FAIL-RANGE"),
    ]
    bad = 0
    for name, rec, want in plants:
        got, _ = judge(rec, refs=1, frames=[1, 1962])
        ok = got == want
        bad += not ok
        print(f"plant {name} want {want} got {got} {'ok' if ok else 'BAD'}")
    got, _ = judge(clean(users=2), refs=1, frames=[1, 1962])
    ok = got == "FAIL-USERS"
    bad += not ok
    print(f"plant users-mismatch want FAIL-USERS got {got} "
          f"{'ok' if ok else 'BAD'}")
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} "
          f"plants {len(plants) + 1} bad {bad}")
    return bad


def camera_rows(dump):
    rows = []
    for o in dump["objects"]:
        data = o.get("data") or {}
        if data.get("kind") == "CAMERA":
            rows.append((o, data))
    return rows


def run_u4():
    u4 = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/dump-v3.json")))
    u3 = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))
    ref_rows = camera_rows(u3)
    ref = ref_rows[0][1] if ref_rows else None
    # reference through the same judge
    ref_verdicts = Counter()
    for o, data in ref_rows:
        refs = sum(1 for x in u3["objects"]
                   if (x.get("data") or {}).get("name") == data["name"]
                   and (x.get("data") or {}).get("kind") == "CAMERA")
        v, fl = judge(data, refs=refs, frames=u3["frames"])
        ref_verdicts[v] += 1
        print(f"reference_u3 object {o['name']} data {data['name']} "
              f"verdict {v} lens {data['lens']} sensor {data['sensor']} "
              f"type {data['type']} dof {data['dof']} clip {data['clip']} "
              f"shift {data['shift']} users {data['users']} "
              f"animated_paths {fl['animated_paths']}")
    print(f"reference_u3_source cameras {len(ref_rows)} "
          f"verdicts {dict(ref_verdicts)} "
          f"scene_camera {u3['scene'].get('camera')} "
          f"counts_cameras {u3['counts'].get('cameras')} "
          f"frames {u3['frames']}")
    # census universe: every object record
    objs = u4["objects"]
    kinds = Counter((o.get("data") or {}).get("kind") for o in objs)
    rows = camera_rows(u4)
    synonym = [(o["name"], o["type"]) for o in objs
               if SYNONYM.search(o["name"]) and o["type"] != "CAMERA"]
    print(f"objects_source {len(objs)} data_kinds {dict(kinds)}")
    print(f"synonym_names_outside_camera {len(synonym)} {synonym}")
    print(f"scene_camera {u4['scene'].get('camera')} "
          f"counts_cameras {u4['counts'].get('cameras')} "
          f"frames {u4['frames']}")
    verdicts = Counter()
    csv_rows = []
    for o, data in rows:
        refs = sum(1 for x in objs
                   if (x.get("data") or {}).get("name") == data["name"]
                   and (x.get("data") or {}).get("kind") == "CAMERA")
        v, fl = judge(data, refs=refs, frames=u4["frames"], ref=ref)
        verdicts[v] += 1
        extra_keys = sorted(set(data) - set(RECORDED))
        missing_keys = sorted(set(RECORDED) - set(data))
        print(f"camera object {o['name']} data {data['name']} "
              f"verdict {v} refs {refs} lens {data['lens']} "
              f"sensor {data['sensor']} type {data['type']} "
              f"dof {data['dof']} clip {data['clip']} "
              f"shift {data['shift']} users {data['users']} "
              f"lib {data['lib']} dof_on {fl['dof_on']} "
              f"animated_paths {fl['animated_paths']} "
              f"shift_nonzero {fl['shift_nonzero']} "
              f"divergences_vs_u3 {fl['divergences']} "
              f"extra_keys {extra_keys} missing_keys {missing_keys}")
        for fcurve in (data.get("anim") or {}).get("fcurves", []):
            print(f"anim path {fcurve['path']} nkeys {fcurve['nkeys']} "
                  f"span {fcurve['span']} interp {fcurve['interp']} "
                  f"vmin {fcurve['vmin']} vmax {fcurve['vmax']} "
                  f"v_first {fcurve['v_first']} v_last {fcurve['v_last']}")
        csv_rows.append({
            "object": o["name"], "data": data["name"], "verdict": v,
            "lens": data["lens"], "sensor": data["sensor"],
            "type": data["type"], "dof": data["dof"],
            "clip_start": data["clip"][0], "clip_end": data["clip"][1],
            "shift_x": data["shift"][0], "shift_y": data["shift"][1],
            "users": data["users"], "refs": refs, "lib": data["lib"],
            "animated_paths": ";".join(fl["animated_paths"]),
            "divergences_vs_u3": ";".join(fl["divergences"])})
    types_live = Counter(d["type"] for _, d in rows)
    count_outside = sum(n for t, n in types_live.items()
                        if t not in TYPES)
    print(f"types_live {dict(types_live)} count_outside {count_outside}")
    print(f"recorded_fields {len(RECORDED)} {RECORDED}")
    print(f"absent_fields {len(ABSENT)} {ABSENT}")
    judged = sum(verdicts.values())
    print(f"census source {len(rows)} judged {judged} "
          f"named_unjudged 0 difference {len(rows) - judged} "
          f"verdicts {dict(verdicts)}")
    with open(os.path.join(OUT, "cameras.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)
    print(f"csv_rows {len(csv_rows)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    if a.known_bad:
        raise SystemExit(1 if known_bad() else 0)
    if a.u4:
        run_u4()
