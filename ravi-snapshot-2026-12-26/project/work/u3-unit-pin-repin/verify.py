#!/usr/bin/env python3
"""Verify U3-UNIT-PIN-REPIN: unit pin fresh via pin writer, chunk pins untouched."""
import copy, hashlib, json, os, sys
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, "draft"))
import film_gate

fails = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" " + detail) if detail else ""))
    if not ok:
        fails.append(name)

pin, pin_sha, why = film_gate.read_pin("u3")
check("unit pin reads valid", pin is not None, why or pin_sha[:12])
if pin:
    check("pinned_by", pin.get("pinned_by") == "U3-UNIT-PIN-REPIN", str(pin.get("pinned_by")))
    live = hashlib.sha256(open(os.path.join(
        PROJ, "unit3-build/spec/intended-differences.json"), "rb").read()).hexdigest()
    check("intended-differences pin == live", pin["inputs_sha256"].get(
        "unit3-build/spec/intended-differences.json") == live, live[:12])
    check("inputs_problem none", film_gate.inputs_problem(pin, "since") is None,
          str(film_gate.inputs_problem(pin, "since")))
    script_live = hashlib.sha256(open(os.path.join(PROJ, pin["script"]), "rb").read()).hexdigest()
    check("script pin == live", pin["script_sha256"] == script_live, script_live[:12])
    # hostile: stale intended hash (the old f2a4c5d4 pin) must refuse by name
    bad = copy.deepcopy(pin)
    bad["inputs_sha256"]["unit3-build/spec/intended-differences.json"] = \
        "f2a4c5d4c74849e2577bd29dcf4bcd0d0ef5dc933ca1b1a609d60f506bbdf7f5"
    r = film_gate.inputs_problem(bad, "since")
    check("stale intended hash refused by name",
          bool(r) and "intended-differences.json" in r, str(r)[:100])
    bad2 = copy.deepcopy(pin)
    bad2["inputs_sha256"]["unit3-build/spec/intended-differences.json"] = "not-a-hash"
    r2 = film_gate.inputs_shape_problem(bad2)
    check("non-hash input refused by name", bool(r2), str(r2)[:100])
    # unit pin equals c01 chunk pin except note/pinned_at/pinned_by
    c01 = json.load(open(os.path.join(PROJ, "draft/u3/c01/compare.json")))
    strip = lambda d: {k: v for k, v in d.items()
                       if k not in ("note", "pinned_at", "pinned_by")}
    check("unit pin == c01 pin modulo note/at/by", strip(pin) == strip(c01))

for c in ("c01", "c02", "c03", "c04", "c05"):
    p, s, w = film_gate.read_pin("u3", c)
    check(f"chunk pin {c} reads valid", p is not None and
          film_gate.inputs_problem(p, "since") is None, w or (p or {}).get("pinned_by", ""))

def shalog(name):
    out = {}
    for line in open(os.path.join(PROJ, "work/u3-unit-pin-repin", name)):
        h, path = line.split()
        out[path] = h
    return out
before, after = shalog("before-sha.log"), shalog("after-sha.log")
changed = sorted(k for k in before if before[k] != after.get(k))
check("only unit pin changed", changed == ["draft/u3/compare.json"], str(changed))

print("ALL OK" if not fails else f"FAILURES {fails}")
sys.exit(1 if fails else 0)
