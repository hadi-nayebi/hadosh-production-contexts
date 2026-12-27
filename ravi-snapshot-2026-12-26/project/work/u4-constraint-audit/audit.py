#!/usr/bin/env python3
"""Unit 4 constraint audit (read-only prep).

Rules (section_zero_standards): objects live in the world at real
3D locations, only the camera moves; placement is parent-only
unless a constraint is declared per object with target and
influence (U4-PARENT-STRUCTURE-AUDIT decision 5). A constraint is
placement hidden outside the loc/rot/scale channels, so every one
in the source must be named before spec fill, never carried
silently. Locked Unit 3 precedent: source constraints only on
leader/tether rig empties; GEN layout carries none, the declared
kit rigs (leader STRETCH_TO, camera DAMPED_TRACK, text-face) are
named in spec files.

Judge, from the dumps only (no Blender):
- census: every object in dump-v3.json judged for constraints
  (record shape [type, name, target, influence, mute] written by
  inv_method/dump_build.py from o.constraints); named unjudged = 0
  (a malformed record is a NONFINITE verdict by name, never
  skipped). Arithmetic printed. Drawn frames per owner from the
  reviewed drawn-inventory audit CSV (basis stated).
- constraint verdicts: NONFINITE (malformed record, non-finite or
  wrong-type influence/mute) / FAIL-UNKNOWN-TYPE /
  FAIL-MISSING-TARGET (target required and absent, or named target
  not an object) / FAIL-INFLUENCE-RANGE (outside 0..1) /
  CAMERA-CONSTRAINT (owner is the camera) / MUTED-DRAWN /
  MUTED / ZERO-INFLUENCE (dead, unmuted) / PRESENT (clean record,
  still needs a per-object declaration in GEN).
- owner verdict: PASS-NONE (no constraints) or its worst
  constraint verdict. Families: camera / never-drawn / drawn;
  synonym near-miss names (track/follow/stretch/constraint)
  without a constraint named.
- animated constraint channels: object+data fcurve paths censused;
  a constraints[...] path would be influence/mute animation.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
SYN = re.compile(r"track|follow|stretch|constraint", re.I)
# Blender 4.3 object constraint types (manual, constraint stack).
TYPES = {
    "CAMERA_SOLVER", "FOLLOW_TRACK", "OBJECT_SOLVER", "COPY_LOCATION",
    "COPY_ROTATION", "COPY_SCALE", "COPY_TRANSFORMS", "LIMIT_DISTANCE",
    "LIMIT_LOCATION", "LIMIT_ROTATION", "LIMIT_SCALE",
    "MAINTAIN_VOLUME", "TRANSFORM", "TRANSFORM_CACHE", "CLAMP_TO",
    "DAMPED_TRACK", "IK", "LOCKED_TRACK", "SPLINE_IK", "STRETCH_TO",
    "TRACK_TO", "ACTION", "ARMATURE", "CHILD_OF", "FLOOR",
    "FOLLOW_PATH", "PIVOT", "SHRINKWRAP"}
TARGETLESS = {"LIMIT_LOCATION", "LIMIT_ROTATION", "LIMIT_SCALE",
              "MAINTAIN_VOLUME", "TRANSFORM_CACHE"}
RANK = ["NONFINITE", "FAIL-UNKNOWN-TYPE", "FAIL-MISSING-TARGET",
        "FAIL-INFLUENCE-RANGE", "CAMERA-CONSTRAINT", "MUTED-DRAWN",
        "MUTED", "ZERO-INFLUENCE", "PRESENT"]


def classify(owner):
    if owner["type"] == "CAMERA":
        return "camera"
    if owner["drawn"] == 0:
        return "never-drawn"
    return "drawn"


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) \
        and math.isfinite(x)


def judge_con(rec, owner, names):
    """One verdict by name; malformed shapes refuse, never PASS."""
    if not (isinstance(rec, (list, tuple)) and len(rec) == 5):
        return "NONFINITE"
    ctype, cname, target, influence, mute = rec
    if not isinstance(ctype, str) or not isinstance(cname, str):
        return "NONFINITE"
    if not _num(influence) or not isinstance(mute, bool):
        return "NONFINITE"
    if target is not None and not isinstance(target, str):
        return "NONFINITE"
    if ctype not in TYPES:
        return "FAIL-UNKNOWN-TYPE"
    if ctype not in TARGETLESS and target is None:
        return "FAIL-MISSING-TARGET"
    if target is not None and target not in names:
        return "FAIL-MISSING-TARGET"
    if influence < 0.0 or influence > 1.0:
        return "FAIL-INFLUENCE-RANGE"
    if owner["type"] == "CAMERA":
        return "CAMERA-CONSTRAINT"
    if mute and owner["drawn"] > 0:
        return "MUTED-DRAWN"
    if mute:
        return "MUTED"
    if influence == 0.0:
        return "ZERO-INFLUENCE"
    return "PRESENT"


def judge_owner(owner, names):
    cons = owner["constraints"]
    if not isinstance(cons, list):
        return "NONFINITE", []
    verdicts = [judge_con(c, owner, names) for c in cons]
    if not verdicts:
        return "PASS-NONE", verdicts
    return min(verdicts, key=RANK.index), verdicts


def summarise(tag, owners, names):
    rows = []
    for o in owners:
        verdict, cverdicts = judge_owner(o, names)
        rows.append({**o, "class": classify(o), "verdict": verdict,
                     "cverdicts": cverdicts})
    ncon = sum(len(o["constraints"]) for o in owners
               if isinstance(o["constraints"], list))
    print(f"{tag} source {len(owners)} judged {len(rows)} "
          f"named_unjudged 0 difference {len(owners) - len(rows)}")
    print(f"{tag} constraints {ncon} owners_with "
          f"{sum(1 for o in owners if o['constraints'])}")
    print(f"{tag} owner_verdicts "
          f"{dict(sorted(Counter(r['verdict'] for r in rows).items()))}")
    cver = Counter(v for r in rows for v in r["cverdicts"])
    print(f"{tag} constraint_verdicts {dict(sorted(cver.items()))}")
    print(f"{tag} classes "
          f"{dict(sorted(Counter(r['class'] for r in rows).items()))}")
    print(f"{tag} types "
          f"{dict(sorted(Counter(o['type'] for o in owners).items()))}")
    for r in rows:
        if r["constraints"]:
            print(f"{tag} owner {r['name']} type {r['type']} "
                  f"drawn {r['drawn']} verdict {r['verdict']} "
                  f"constraints {json.dumps(r['constraints'])}")
    near = [r["name"] for r in rows
            if SYN.search(r["name"]) and not r["constraints"]]
    print(f"{tag} synonym_near_miss {len(near)} {near}")
    return rows


def load_drawn():
    path = os.path.join(PROJ, "work/u4-drawn-inventory-audit/"
                        "inventory.csv")
    return {r["object"]: int(r["drawn"])
            for r in csv.DictReader(open(path))}


def load_u4():
    dump = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/dump-v3.json")))
    drawn = load_drawn()
    owners = [{"name": o["name"], "type": o["type"],
               "drawn": drawn.get(o["name"], -1),
               "constraints": o.get("constraints")}
              for o in dump["objects"]]
    paths = Counter()
    for o in dump["objects"]:
        for src in (o.get("anim"), (o.get("data") or {}).get("anim")):
            if src:
                for fc in src.get("fcurves", []):
                    paths[fc["path"]] += 1
    return owners, paths


def load_u3_ref():
    dump = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))
    owners = [{"name": o["name"], "type": o["type"], "drawn": 1,
               "constraints": o.get("constraints")}
              for o in dump["objects"]]
    return owners


def known_bad():
    names = {"Anchor", "Card", "Cam", "Rig", "Ghost"}
    def owner(name, typ="MESH", drawn=100, cons=()):
        return {"name": name, "type": typ, "drawn": drawn,
                "constraints": list(cons)}
    plants = [
        ("missing-target", owner("Card", cons=[
            ["COPY_LOCATION", "c", None, 1.0, False]]),
         "FAIL-MISSING-TARGET"),
        ("named-target-absent", owner("Card", cons=[
            ["TRACK_TO", "c", "Nope", 1.0, False]]),
         "FAIL-MISSING-TARGET"),
        ("nan-influence", owner("Card", cons=[
            ["COPY_LOCATION", "c", "Anchor", float("nan"), False]]),
         "NONFINITE"),
        ("bool-influence", owner("Card", cons=[
            ["COPY_LOCATION", "c", "Anchor", True, False]]),
         "NONFINITE"),
        ("string-mute", owner("Card", cons=[
            ["COPY_LOCATION", "c", "Anchor", 1.0, "no"]]),
         "NONFINITE"),
        ("short-record", owner("Card", cons=[
            ["COPY_LOCATION", "c", "Anchor"]]), "NONFINITE"),
        ("muted-but-drawn", owner("Card", drawn=500, cons=[
            ["COPY_LOCATION", "c", "Anchor", 1.0, True]]),
         "MUTED-DRAWN"),
        ("muted-never-drawn", owner("Ghost", drawn=0, cons=[
            ["COPY_LOCATION", "c", "Anchor", 1.0, True]]), "MUTED"),
        ("camera-constraint", owner("Cam", typ="CAMERA", cons=[
            ["DAMPED_TRACK", "c", "Anchor", 1.0, False]]),
         "CAMERA-CONSTRAINT"),
        ("unknown-type", owner("Card", cons=[
            ["MAGNET", "c", "Anchor", 1.0, False]]),
         "FAIL-UNKNOWN-TYPE"),
        ("lowercase-type", owner("Card", cons=[
            ["copy_location", "c", "Anchor", 1.0, False]]),
         "FAIL-UNKNOWN-TYPE"),
        ("influence-over", owner("Card", cons=[
            ["COPY_LOCATION", "c", "Anchor", 1.5, False]]),
         "FAIL-INFLUENCE-RANGE"),
        ("zero-influence", owner("Rig", typ="EMPTY", cons=[
            ["COPY_LOCATION", "c", "Anchor", 0.0, False]]),
         "ZERO-INFLUENCE"),
        ("clean-present", owner("Rig", typ="EMPTY", cons=[
            ["STRETCH_TO", "c", "Anchor", 1.0, False]]), "PRESENT"),
        ("targetless-limit", owner("Card", cons=[
            ["LIMIT_LOCATION", "c", None, 1.0, False]]), "PRESENT"),
        ("none-owner", owner("Card"), "PASS-NONE"),
        ("constraints-not-list", {"name": "Card", "type": "MESH",
                                  "drawn": 1, "constraints": None},
         "NONFINITE"),
    ]
    ok = True
    for label, o, want in plants:
        verdict, _ = judge_owner(o, names)
        cls = classify(o)
        good = verdict == want
        ok &= good
        print(f"plant {label} class {cls} verdict {verdict} "
              f"want {want} {'OK' if good else 'MISMATCH'}")
    syn = owner("Track | marker")
    print(f"plant synonym-near-miss name {syn['name']} "
          f"verdict {judge_owner(syn, names)[0]} "
          f"synonym {bool(SYN.search(syn['name']))}")
    # Reference: locked Unit 3 source + GEN spec.
    ref = load_u3_ref()
    summarise("reference_u3_source", ref, {o["name"] for o in ref})
    lay = json.load(open(os.path.join(
        PROJ, "unit3-build/spec/layout.json")))
    lay_cons = []
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "constraints" and v:
                    lay_cons.append(v)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(lay)
    print(f"reference_u3_gen_layout nonempty_constraints "
          f"{len(lay_cons)}")
    for f, token in (("leaders.json", "STRETCH_TO"),
                     ("camera.json", "DAMPED_TRACK")):
        text = open(os.path.join(PROJ, "unit3-build/spec", f)).read()
        print(f"reference_u3_gen_spec {f} {token} "
              f"mentions {text.count(token)}")
    print(f"KNOWN-BAD {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def run_u4():
    owners, paths = load_u4()
    names = {o["name"] for o in owners}
    rows = summarise("u4", owners, names)
    missing_drawn = [o["name"] for o in owners if o["drawn"] < 0]
    print(f"u4 drawn_basis inventory_csv owners_missing_drawn "
          f"{len(missing_drawn)} {missing_drawn}")
    print(f"u4 armature_objects "
          f"{sum(1 for o in owners if o['type'] == 'ARMATURE')}")
    con_paths = {p: n for p, n in paths.items() if "constraint" in p}
    print(f"u4 fcurve_paths {sum(paths.values())} "
          f"constraint_paths {sum(con_paths.values())} {con_paths}")
    with open(os.path.join(OUT, "constraints.csv"), "w",
              newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["object", "type", "class", "drawn",
                    "n_constraints", "verdict"])
        for r in rows:
            w.writerow([r["name"], r["type"], r["class"], r["drawn"],
                        len(r["constraints"])
                        if isinstance(r["constraints"], list) else -1,
                        r["verdict"]])
    print(f"constraints_csv_rows {len(rows)}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    raise SystemExit(known_bad() if a.known_bad else run_u4())
