"""KIT-CONSUMERS-ARROW-LAYER probe: known-good + known-bad for both halves.

Run from PROJ: python3 work/kit-consumers-arrow-layer/probe.py
1. consumers.consumed() sees boats_map / sets.grid / arrows defaults+placement+
   episodes / leaders more_items+defaults / hide-layer reads (before: none).
2. check_skeleton.consumer_problems on the live merged spec = [] with the new reads.
3. selftest _arrow_built on merged spec: 79 names, no problems; builder_resolution
   anim_owners/hide_carriers problems naming arrow-built objects: 130 before -> 0.
   (censuses via selftest's own layers assembly; heavy, run under cpulock)
4. Known-bads on temp copies / synthetic layers, each must fail by name:
   arrows entry without id; duplicate arrow id; leaders without arrows;
   built name already in layout; builder_resolution arrow_built malformed /
   duplicated / colliding with a created instancer; hide partition extra name
   not layout and not arrow-built.
"""
import copy, json, os, sys, tempfile
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
sys.path.insert(0, os.path.join(ROOT, "unit3-build", "spec"))
os.chdir(ROOT)
import consumers, check_expect as X, selftest_checks as ST

fails = []
def ok(name, cond, ev=""):
    print(("PASS " if cond else "FAIL ") + name, ev)
    if not cond:
        fails.append(name)

r = consumers.consumed()
ok("consumed count grew past 330", len(r) > 330, len(r))
for layer, path in [("boats_map", ("boats", "*", "angle_deg")),
                    ("sets", ("grid", "instance", "z_axis")),
                    ("sets", ("grid", "instance", "origin")),
                    ("arrows", ("map_arrows", "defaults", "seat", "hub_z")),
                    ("arrows", ("history_axis_placement", "*", "start")),
                    ("arrows", ("overlap_episodes",)),
                    ("arrows", ("map_arrows", "items", "*", "material", "shaft")),
                    ("leaders", ("more_items", "*", "enter", "mode")),
                    ("leaders", ("defaults", "constraint")),
                    ("u3-hide-render", ("objects",)),
                    ("u3-hide-render", ("always_visible",)),
                    ("SCOPE", ("range",))]:
    ok("read %s.%s" % (layer, ".".join(path)),
       any(l == layer and p == path for l, p, o in r))
ok("boats length guarded-optional",
   ("boats_map", ("boats", "*", "length"), True) in r
   and ("boats_map", ("boats", "*", "length"), False) not in r)
ok("hide objects.* schema-union optional",
   all(o for l, p, o in r if l == "u3-hide-render" and p[:2] == ("objects", "*")
       and len(p) > 2))

import check_skeleton as CS
spec = {f: json.load(open(os.path.join("unit3-build/spec", f)))
        for f in os.listdir("unit3-build/spec") if f.endswith(".json")}
bad = CS.consumer_problems(spec)
ok("check_skeleton consumer_problems live spec", bad == [], bad[:3])

S = ST._load("unit3-build/spec")
ok("arrow_built names", len(S["arrow_built"]) == 79, len(S["arrow_built"]))
ok("arrow_problems empty", S["arrow_problems"] == [], S["arrow_problems"])
layers, cens, cp = ST._resolution_layers_censuses(S)
probs, counts = X.builder_resolution(layers, cens)
arrow_probs = [p for p in probs if p.split(" ")[0] in ("anim_owners", "hide_carriers")]
ok("builder_resolution anim/hide problems 0 (was 63+67)", arrow_probs == [],
   arrow_probs[:3])
ok("builder_resolution total problems 0", probs == [] and cp == [], probs[:3])
ok("arrow_built counted", counts.get("arrow_built") == 79, counts.get("arrow_built"))
hide_ok, hide_ev = ST.chk_hide(S)
ok("chk_hide passes (partition layout+arrow-built)", hide_ok, hide_ev.get("bad"))

# ---- known-bads, temp dirs / synthetic layers only
def specdir(files):
    d = tempfile.mkdtemp(prefix="arrow-built-")
    for n, v in files.items():
        json.dump(v, open(os.path.join(d, n), "w"))
    return d

good_arrows = {"map_arrows": {"items": [{"id": "canoe"}]},
               "history_axis": [{"id": "B023 EARLIER"}]}
d = specdir({"arrows.json": good_arrows,
             "leaders.json": {"items": [{"id": "L1"}], "more_items": [{"id": "L2"}]}})
names, probs = ST._arrow_built(d, {"objects": {}})
ok("synthetic built names 5+5+3+3", len(names) == 16 and probs == [], (len(names), probs))

d = specdir({"arrows.json": {"map_arrows": {"items": [{"noid": 1}]}}})
names, probs = ST._arrow_built(d, {"objects": {}})
ok("entry without id refused by name", any("has no id" in p for p in probs), probs)

d = specdir({"arrows.json": {"map_arrows": {"items": [{"id": "canoe"}, {"id": "canoe"}]}}})
names, probs = ST._arrow_built(d, {"objects": {}})
ok("duplicate arrow id refused by name", any("builds" in p and "twice" in p for p in probs), probs)

d = specdir({"leaders.json": {"items": [{"id": "L1"}]}})
names, probs = ST._arrow_built(d, {"objects": {}})
ok("leaders without arrows refused by name",
   any("without arrows" in p for p in probs), probs)

d = specdir({"arrows.json": good_arrows})
names, probs = ST._arrow_built(d, {"objects": {"Shaft | canoe": {}}})
ok("built name in layout refused by name",
   any("already in layout" in p for p in probs), probs)

d = specdir({})
names, probs = ST._arrow_built(d, {"objects": {}})
ok("no arrows layer = empty, no problem (Unit 1/2)", names == set() and probs == [])

for label, ab, token in [("malformed arrow_built", "Shaft | canoe", "arrow_built"),
                         ("non-name arrow_built", [42], "arrow_built"),
                         ("duplicate arrow_built", ["A", "A"], "duplicate")]:
    L = copy.deepcopy(layers); L["arrow_built"] = ab
    p, _c = X.builder_resolution(L, cens)
    ok(label + " refused by name", any(token in x for x in p), p[:2])

# arrow-built name colliding with another created object (camera): refused by name
L = copy.deepcopy(layers)
L["arrow_built"] = list(layers["arrow_built"]) + [layers["camera"]["object"]]
p, _c = X.builder_resolution(L, cens)
ok("arrow_built colliding with created camera refused by name",
   any("also created elsewhere" in x for x in p), p[:3])

# hide partition: an extra hide name neither layout nor arrow-built still fails
S2 = copy.deepcopy(S)
S2["hide"] = copy.deepcopy(S["hide"])
S2["hide"]["objects"]["Nope | nowhere"] = {"runs": [[1, 10]], "group": "x"}
ok2, ev2 = ST.chk_hide(S2)
ok("hide partition extra unknown name fails", not ok2, ev2.get("bad"))

print("ALL PASS" if not fails else "FAILURES %s" % fails)
sys.exit(1 if fails else 0)
