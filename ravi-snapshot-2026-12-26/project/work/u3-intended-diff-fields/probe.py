"""U3-INTENDED-DIFF-FIELDS probe: fields complete, diff confined to the 11
added fields, every pin input SHA matches the live file, hostile plants refused
by check_skeleton's intended-difference rule (in-memory copies only)."""
import copy, hashlib, json, os, sys

PROJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
SPEC = os.path.join(PROJ, "unit3-build", "spec")
sys.path.insert(0, SPEC)
import check_skeleton as C  # noqa: E402

fails = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f" {detail}" if detail else ""))
    if not ok:
        fails.append(name)

live = json.load(open(os.path.join(SPEC, "intended-differences.json")))
pre = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "pre", "intended-differences.json")))
diffs = live["differences"]
check("15 entries", len(diffs) == 15, f"got {len(diffs)}")
for d in diffs:
    for k, n in (("proof", 3), ("known_bad", 3), ("span", 3), ("pattern", 2)):
        check(f"{d['id']}.{k} present", isinstance(d.get(k), str) and len(d[k].strip()) >= n)

# diff confined: removing the 11 added fields reproduces pre exactly
added = {"workshop-sign-linked": ["known_bad"],
         "emphasis-on-word": ["known_bad", "pattern"],
         "exit-shrink-14f": ["known_bad", "pattern"],
         "text-face-constraint": ["known_bad", "pattern"],
         "leader-rig-ends": ["known_bad"],
         "z-axis-not-introduced": ["pattern"],
         "leader-only-when-needed": ["pattern"],
         "bead-on-arrow": ["pattern"]}
stripped = copy.deepcopy(live)
for d in stripped["differences"]:
    for k in added.get(d["id"], []):
        d.pop(k, None)
check("diff confined to 11 added fields", stripped == pre)
check("11 fields added", sum(len(v) for v in added.values()) == 11)

# pins: every recorded input + script SHA matches live
for name, p in [("unit", "draft/u3/compare.json")] + \
               [(f"c0{i}", f"draft/u3/c0{i}/compare.json") for i in range(1, 7)]:
    pin = json.load(open(os.path.join(PROJ, p)))
    bad = []
    for rel, h in pin["inputs_sha256"].items():
        live_h = hashlib.sha256(open(os.path.join(PROJ, rel), "rb").read()).hexdigest()
        if live_h != h:
            bad.append(rel)
    script_h = hashlib.sha256(open(os.path.join(PROJ, pin["script"]), "rb").read()).hexdigest()
    if script_h != pin["script_sha256"]:
        bad.append(pin["script"] + " (script)")
    check(f"pin {name} inputs+script match live", not bad, f"stale {bad}")
    check(f"pin {name} pinned_by", pin.get("pinned_by") == "U3-INTENDED-DIFF-FIELDS",
          str(pin.get("pinned_by")))

# hostile: check_skeleton intended rule refuses each plant by name.
# Build a minimal spec dict carrying only intended-differences; other rules
# will also fire, so assert the named intended problem is present.
import glob
_U2 = sorted(os.path.basename(p) for p in glob.glob(os.path.join(C.U2, "*.json")))
_MAN = C.manifest_paths()
_BASE = C.load()
def intended_problems(doc):
    spec = copy.deepcopy(_BASE)
    spec["intended-differences.json"] = doc
    return [p for p in C.check(spec, _U2, _MAN)
            if "missing" in p and ("known_bad" in p or "pattern" in p or "proof" in p or "span" in p)
            or "intended" in p or "duplicate intended" in p
            or "non-object difference" in p or "compare not" in p]

check("live intended problems none", intended_problems(live) == [],
      str(intended_problems(live)))
plants = []
d = copy.deepcopy(live); d["differences"][7].pop("known_bad"); plants.append(("known_bad removed", d, "workshop-sign-linked: known_bad missing"))
d = copy.deepcopy(live); d["differences"][8]["pattern"] = ""; plants.append(("pattern emptied", d, "emphasis-on-word: pattern missing"))
d = copy.deepcopy(live); d["differences"][9]["known_bad"] = "  "; plants.append(("known_bad blank", d, "exit-shrink-14f: known_bad missing"))
d = copy.deepcopy(live); d["differences"][14]["pattern"] = None; plants.append(("pattern null", d, "bead-on-arrow: pattern missing"))
d = copy.deepcopy(live); d["differences"][10]["known_bad"] = []; plants.append(("known_bad falsy list", d, "text-face-constraint: known_bad missing"))
d = copy.deepcopy(live); d["differences"] = []; plants.append(("empty differences", d, "no differences list"))
d = copy.deepcopy(live); del d["differences"]; plants.append(("differences missing", d, "no differences list"))
for name, doc, want in plants:
    probs = intended_problems(doc)
    check(f"hostile {name} refused by name", any(want in p for p in probs), str(probs[:3]))

print("PROBE", "ALL PASS" if not fails else f"FAILURES {fails}")
sys.exit(1 if fails else 0)
