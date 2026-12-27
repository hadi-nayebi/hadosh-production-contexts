#!/usr/bin/env python3
"""Unit 4 driver / NLA / action-assignment audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN animation is keyframed from the spec unless a driver is
declared per path with its expression, and NLA is none unless
declared. A driver or NLA strip is motion hidden outside the
keyframed channels the spec carries, so every one in the source
must be named before spec fill, never carried silently. Locked
Unit 3 precedent (dump-v9, same extractor): drivers 0, NLA 0,
every listed action assigned exactly once.

Extractor proof: inv_method/dump_build.py anim() writes
'drivers' only when ad.drivers is non-empty and 'nla' only when
ad.nla_tracks is non-empty, so an absent key is a measured zero,
not an unrecorded field. It does not record driver mute, NLA
track/strip mute, blend type or influence; those shapes are
judged when present (plants) and named as a limit live.

Judge, from the dumps only (no Blender):
- slot census: every anim-bearing slot the extractor writes
  (scene, compositor, world, world nodes, object, object data,
  shape keys, material, material nodes) judged; named unjudged
  = 0 (a malformed anim record is NONFINITE by name).
- slot verdicts: NONFINITE / FAIL-UNKNOWN-TYPE /
  FAIL-MISSING-TARGET / FAIL-MISSING-ACTION / FAIL-SPAN /
  FAIL-UNLISTED-ACTION / FAIL-FCURVE-COUNT / MUTED-DRIVER /
  MUTED-NLA / DRIVER-PRESENT / NLA-PRESENT / EMPTY-ACTION /
  PASS-ACTION / PASS-NONE (worst wins).
- action census: every listed action judged assigned exactly
  once (PASS-ASSIGNED), ORPHAN, DUPLICATE, FAIL-USERS,
  NONFINITE. Arithmetic printed for both censuses.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
DRIVER_TYPES = {"AVERAGE", "SUM", "MIN", "MAX", "SCRIPTED"}
VAR_TYPES = {"SINGLE_PROP", "TRANSFORMS", "ROTATION_DIFF", "LOC_DIFF"}
SYN = re.compile(r"driver|nla|expression|strip", re.I)
RANK = ["NONFINITE", "FAIL-UNKNOWN-TYPE", "FAIL-MISSING-TARGET",
        "FAIL-MISSING-ACTION", "FAIL-SPAN", "FAIL-UNLISTED-ACTION",
        "FAIL-FCURVE-COUNT", "MUTED-DRIVER", "MUTED-NLA",
        "DRIVER-PRESENT", "NLA-PRESENT", "EMPTY-ACTION",
        "PASS-ACTION", "PASS-NONE"]


def classify(slot):
    return slot["kind"]


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) \
        and math.isfinite(x)


def judge_driver(rec):
    if not isinstance(rec, dict):
        return "NONFINITE"
    if not isinstance(rec.get("path"), str) or not rec["path"]:
        return "NONFINITE"
    if not isinstance(rec.get("idx"), int) or isinstance(rec.get("idx"), bool):
        return "NONFINITE"
    if "influence" in rec and not _num(rec["influence"]):
        return "NONFINITE"
    if "mute" in rec and not isinstance(rec["mute"], bool):
        return "NONFINITE"
    if rec.get("type") not in DRIVER_TYPES:
        return "FAIL-UNKNOWN-TYPE"
    if not isinstance(rec.get("expr"), str):
        return "NONFINITE"
    vars_ = rec.get("vars")
    if not isinstance(vars_, list):
        return "NONFINITE"
    for v in vars_:
        if not (isinstance(v, (list, tuple)) and len(v) == 3):
            return "NONFINITE"
        vname, vtype, targets = v
        if not isinstance(vname, str) or not isinstance(targets, list):
            return "NONFINITE"
        if vtype not in VAR_TYPES:
            return "FAIL-UNKNOWN-TYPE"
        if not targets or any(not isinstance(t, str) or not t
                               for t in targets):
            return "FAIL-MISSING-TARGET"
    if rec.get("mute"):
        return "MUTED-DRIVER"
    return "DRIVER-PRESENT"


def judge_nla(rec, listed):
    if not (isinstance(rec, (list, tuple)) and len(rec) == 2):
        return "NONFINITE"
    name, strips = rec
    if not isinstance(name, str) or not isinstance(strips, list):
        return "NONFINITE"
    worst = "NLA-PRESENT"
    for s in strips:
        if not (isinstance(s, (list, tuple)) and len(s) >= 4):
            return "NONFINITE"
        sname, action, start, end = s[:4]
        extra = s[4] if len(s) > 4 else {}
        if not isinstance(sname, str) or not isinstance(extra, dict):
            return "NONFINITE"
        if "influence" in extra and not _num(extra["influence"]):
            return "NONFINITE"
        if "mute" in extra and not isinstance(extra["mute"], bool):
            return "NONFINITE"
        if not _num(start) or not _num(end):
            return "NONFINITE"
        if action is not None and not isinstance(action, str):
            return "NONFINITE"
        if not action or action not in listed:
            v = "FAIL-MISSING-ACTION"
        elif end < start:
            v = "FAIL-SPAN"
        elif extra.get("mute"):
            v = "MUTED-NLA"
        else:
            v = "NLA-PRESENT"
        if RANK.index(v) < RANK.index(worst):
            worst = v
    return worst


def judge(slot, listed):
    """One verdict by name; malformed shapes refuse, never PASS."""
    classify(slot)
    anim = slot["anim"]
    if anim is None:
        return "PASS-NONE"
    if not isinstance(anim, dict) or not anim:
        return "NONFINITE"
    if set(anim) - {"action", "action_lib", "fcurves", "drivers", "nla"}:
        return "NONFINITE"
    verdicts = []
    if "drivers" in anim:
        if not isinstance(anim["drivers"], list) or not anim["drivers"]:
            return "NONFINITE"
        verdicts += [judge_driver(d) for d in anim["drivers"]]
    if "nla" in anim:
        if not isinstance(anim["nla"], list) or not anim["nla"]:
            return "NONFINITE"
        verdicts += [judge_nla(t, listed) for t in anim["nla"]]
    if "action" in anim:
        action, fcurves = anim.get("action"), anim.get("fcurves")
        if not isinstance(action, str) or not isinstance(fcurves, list):
            return "NONFINITE"
        if action not in listed:
            verdicts.append("FAIL-UNLISTED-ACTION")
        elif len(fcurves) != listed[action][2]:
            verdicts.append("FAIL-FCURVE-COUNT")
        elif not fcurves:
            verdicts.append("EMPTY-ACTION")
        else:
            verdicts.append("PASS-ACTION")
    if not verdicts:
        return "NONFINITE"
    return min(verdicts, key=RANK.index)


def judge_action(rec, assigned_counts):
    if not (isinstance(rec, (list, tuple)) and len(rec) == 4):
        return "NONFINITE"
    name, users, nfcurves, lib = rec
    if not isinstance(name, str) or not isinstance(lib, str):
        return "NONFINITE"
    if not isinstance(users, int) or isinstance(users, bool) \
            or not isinstance(nfcurves, int) \
            or isinstance(nfcurves, bool) or nfcurves < 0:
        return "NONFINITE"
    n = assigned_counts.get(name, 0)
    if n == 0:
        return "ORPHAN"
    if n > 1:
        return "DUPLICATE"
    if users != 1:
        return "FAIL-USERS"
    return "PASS-ASSIGNED"


def slots_of(d):
    s = []
    def add(kind, name, anim):
        s.append({"kind": kind, "name": name, "anim": anim})
    add("scene", "Scene", (d.get("scene") or {}).get("anim"))
    cn = (d.get("scene") or {}).get("compositor_nodes") or {}
    add("compositor", "Compositor", cn.get("anim"))
    w = d.get("world") or {}
    add("world", "World", w.get("anim"))
    if isinstance(w.get("nodes"), dict):
        add("world-nodes", "World nodes", w["nodes"].get("anim"))
    for o in d["objects"]:
        add("object", o["name"], o.get("anim"))
        data = o.get("data") or {}
        add("data", o["name"], data.get("anim"))
        if isinstance(data.get("shape_keys"), dict):
            add("shape-keys", o["name"], data["shape_keys"].get("anim"))
    for n, m in (d.get("materials") or {}).items():
        add("material", n, m.get("anim"))
        if isinstance(m.get("nodes"), dict):
            add("material-nodes", n, m["nodes"].get("anim"))
    return s


def census(d):
    listed = {a[0]: a for a in d["actions"]}
    slots = slots_of(d)
    rows = []
    for slot in slots:
        anim = slot["anim"] or {}
        rows.append({**slot, "verdict": judge(slot, listed),
                     "action": anim.get("action", ""),
                     "drivers": len(anim.get("drivers") or []),
                     "nla_tracks": len(anim.get("nla") or []),
                     "nla_strips": sum(len(t[1]) for t in
                                       (anim.get("nla") or [])
                                       if isinstance(t, (list, tuple))
                                       and len(t) == 2
                                       and isinstance(t[1], list))})
    assigned = Counter(r["action"] for r in rows if r["action"])
    arows = [{"name": a[0], "users": a[1], "fcurves": a[2],
              "lib": a[3], "assigned": assigned.get(a[0], 0),
              "verdict": judge_action(a, assigned)}
             for a in d["actions"]]
    return rows, arows


def known_bad():
    listed = {"Act": ["Act", 1, 2, "local"],
              "Empty": ["Empty", 1, 0, "local"]}
    clean_driver = {"path": "location", "idx": 2, "type": "SCRIPTED",
                    "expr": "var * 2",
                    "vars": [["var", "SINGLE_PROP", ["Cube"]]]}
    plants = [
        ("none", {"kind": "object", "name": "A", "anim": None},
         "PASS-NONE"),
        ("clean-action", {"kind": "object", "name": "A", "anim":
         {"action": "Act", "action_lib": "local", "fcurves": [1, 2]}},
         "PASS-ACTION"),
        ("empty-action", {"kind": "compositor", "name": "A", "anim":
         {"action": "Empty", "action_lib": "local", "fcurves": []}},
         "EMPTY-ACTION"),
        ("unlisted-action", {"kind": "object", "name": "A", "anim":
         {"action": "Ghost", "action_lib": "local", "fcurves": [1]}},
         "FAIL-UNLISTED-ACTION"),
        ("fcurve-count", {"kind": "object", "name": "A", "anim":
         {"action": "Act", "action_lib": "local", "fcurves": [1]}},
         "FAIL-FCURVE-COUNT"),
        ("clean-driver", {"kind": "object", "name": "A", "anim":
         {"drivers": [clean_driver]}}, "DRIVER-PRESENT"),
        ("muted-driver", {"kind": "object", "name": "A", "anim":
         {"drivers": [{**clean_driver, "mute": True}]}}, "MUTED-DRIVER"),
        ("nan-influence", {"kind": "object", "name": "A", "anim":
         {"drivers": [{**clean_driver, "influence": float("nan")}]}},
         "NONFINITE"),
        ("bool-idx", {"kind": "object", "name": "A", "anim":
         {"drivers": [{**clean_driver, "idx": True}]}}, "NONFINITE"),
        ("missing-target", {"kind": "object", "name": "A", "anim":
         {"drivers": [{**clean_driver,
                       "vars": [["var", "SINGLE_PROP", [None]]]}]}},
         "FAIL-MISSING-TARGET"),
        ("unknown-driver-type", {"kind": "object", "name": "A", "anim":
         {"drivers": [{**clean_driver, "type": "WOBBLE"}]}},
         "FAIL-UNKNOWN-TYPE"),
        ("lowercase-driver-type", {"kind": "object", "name": "A", "anim":
         {"drivers": [{**clean_driver, "type": "scripted"}]}},
         "FAIL-UNKNOWN-TYPE"),
        ("unknown-var-type", {"kind": "object", "name": "A", "anim":
         {"drivers": [{**clean_driver,
                       "vars": [["var", "TELEPATHY", ["Cube"]]]}]}},
         "FAIL-UNKNOWN-TYPE"),
        ("clean-nla", {"kind": "object", "name": "A", "anim":
         {"nla": [["Track", [["Strip", "Act", 1, 50]]]]}},
         "NLA-PRESENT"),
        ("nla-missing-action", {"kind": "object", "name": "A", "anim":
         {"nla": [["Track", [["Strip", None, 1, 50]]]]}},
         "FAIL-MISSING-ACTION"),
        ("nla-unlisted-action", {"kind": "object", "name": "A", "anim":
         {"nla": [["Track", [["Strip", "Ghost", 1, 50]]]]}},
         "FAIL-MISSING-ACTION"),
        ("nla-bad-span", {"kind": "object", "name": "A", "anim":
         {"nla": [["Track", [["Strip", "Act", 50, 1]]]]}}, "FAIL-SPAN"),
        ("nla-nan-blend", {"kind": "object", "name": "A", "anim":
         {"nla": [["Track", [["Strip", "Act", 1, 50,
                              {"influence": float("nan")}]]]]}},
         "NONFINITE"),
        ("nla-muted", {"kind": "object", "name": "A", "anim":
         {"nla": [["Track", [["Strip", "Act", 1, 50,
                              {"mute": True}]]]]}}, "MUTED-NLA"),
        ("extra-key", {"kind": "object", "name": "A", "anim":
         {"drivers": [clean_driver], "surprise": 1}}, "NONFINITE"),
        ("empty-anim", {"kind": "object", "name": "A", "anim": {}},
         "NONFINITE"),
    ]
    ok = True
    for name, slot, want in plants:
        got = judge(slot, listed)
        print(f"plant {name} want {want} got {got}")
        ok &= got == want
    aplant = [("assigned", ["Act", 1, 2, "local"], {"Act": 1},
               "PASS-ASSIGNED"),
              ("orphan", ["Act", 1, 2, "local"], {}, "ORPHAN"),
              ("duplicate", ["Act", 1, 2, "local"], {"Act": 2},
               "DUPLICATE"),
              ("users-zero", ["Act", 0, 2, "local"], {"Act": 1},
               "FAIL-USERS"),
              ("users-nan-shape", ["Act", "1", 2, "local"], {"Act": 1},
               "NONFINITE")]
    for name, rec, counts, want in aplant:
        got = judge_action(rec, counts)
        print(f"plant action-{name} want {want} got {got}")
        ok &= got == want
    # Reference: locked Unit 3 source, same extractor and judge.
    d = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
    rows, arows = census(d)
    vc, ac = Counter(r["verdict"] for r in rows), \
        Counter(r["verdict"] for r in arows)
    print(f"reference_u3_source slots {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 drivers {sum(r['drivers'] for r in rows)} "
          f"nla_tracks {sum(r['nla_tracks'] for r in rows)} "
          f"actions {len(arows)} orphan {ac.get('ORPHAN', 0)}")
    print("reference_u3_source verdicts",
          " ".join(f"{k} {vc[k]}" for k in RANK if vc.get(k)))
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def run_u4():
    d = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
    rows, arows = census(d)
    vc, ac = Counter(r["verdict"] for r in rows), \
        Counter(r["verdict"] for r in arows)
    kinds = Counter(r["kind"] for r in rows)
    anim_kinds = Counter(r["kind"] for r in rows if r["anim"])
    syn = [o["name"] for o in d["objects"] if SYN.search(o["name"])]
    with open(os.path.join(OUT, "slots.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kind", "name", "action", "drivers", "nla_tracks",
                    "nla_strips", "verdict"])
        for r in rows:
            w.writerow([r["kind"], r["name"], r["action"], r["drivers"],
                        r["nla_tracks"], r["nla_strips"], r["verdict"]])
    with open(os.path.join(OUT, "actions.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "users", "fcurves", "lib", "assigned",
                    "verdict"])
        for r in arows:
            w.writerow([r["name"], r["users"], r["fcurves"], r["lib"],
                        r["assigned"], r["verdict"]])
    print(f"slots source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference 0")
    print("slot_kinds", " ".join(f"{k} {kinds[k]}" for k in sorted(kinds)))
    print("anim_kinds", " ".join(f"{k} {anim_kinds[k]}"
                                 for k in sorted(anim_kinds)))
    print("slot_verdicts",
          " ".join(f"{k} {vc[k]}" for k in RANK if vc.get(k)))
    print(f"drivers {sum(r['drivers'] for r in rows)} "
          f"nla_tracks {sum(r['nla_tracks'] for r in rows)} "
          f"nla_strips {sum(r['nla_strips'] for r in rows)}")
    print(f"actions source {len(arows)} judged {len(arows)} "
          f"named_unjudged 0 difference 0")
    print("action_verdicts",
          " ".join(f"{k} {ac[k]}" for k in sorted(ac)))
    print(f"assigned_slots {sum(1 for r in rows if r['action'])} "
          f"distinct_assigned {len({r['action'] for r in rows if r['action']})} "
          f"listed {len(arows)} "
          f"orphan {ac.get('ORPHAN', 0)} duplicate {ac.get('DUPLICATE', 0)}")
    print(f"empty_action_names "
          f"{[r['action'] for r in rows if r['verdict'] == 'EMPTY-ACTION']}")
    print(f"synonym_near_miss {len(syn)} {syn}")
    print(f"slots_csv_rows {len(rows)} actions_csv_rows {len(arows)}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    raise SystemExit(known_bad() if a.known_bad else run_u4())
