#!/usr/bin/env python3
"""REV-U3-UNIT-PIN-REPIN own plants: in-memory pin copies only, no live file touched."""
import copy, os, sys
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, "draft"))
import film_gate

pin, sha, why = film_gate.read_pin("u3")
assert pin, why
fails = []
def plant(name, mutate, expect_refuse=True):
    bad = copy.deepcopy(pin)
    mutate(bad)
    try:
        r = film_gate.inputs_shape_problem(bad) or film_gate.inputs_problem(bad, "since")
    except Exception as e:
        r = f"CRASH {type(e).__name__}: {e}"
    ok = bool(r) and not str(r).startswith("CRASH") if expect_refuse else r is None
    print(("PASS " if ok else "FAIL ") + name + " -> " + str(r)[:120])
    if not ok:
        fails.append(name)

plant("honest pin admitted", lambda b: None, expect_refuse=False)
plant("stale intended hash", lambda b: b["inputs_sha256"].__setitem__(
    "unit3-build/spec/intended-differences.json",
    "f2a4c5d4c74849e2577bd29dcf4bcd0d0ef5dc933ca1b1a609d60f506bbdf7f5"))
plant("tampered arrows hash", lambda b: b["inputs_sha256"].__setitem__(
    "unit3-build/spec/arrows.json", "0" * 64))
plant("input entry deleted", lambda b: b["inputs_sha256"].pop(
    "unit3-build/spec/intended-differences.json"))
plant("inputs as list", lambda b: b.__setitem__("inputs_sha256", ["x"]))
plant("input hash int", lambda b: b["inputs_sha256"].__setitem__(
    "unit3-build/spec/sets.json", 123))
plant("input path traversal", lambda b: b["inputs_sha256"].__setitem__(
    "../outside.json", "a" * 64))
plant("extra invented input", lambda b: b["inputs_sha256"].__setitem__(
    "unit3-build/spec/nope.json", "b" * 64))
print("ALL PASS" if not fails else f"FAILURES {fails}")
sys.exit(1 if fails else 0)
