import importlib.util, json, os, re, sys
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit", os.path.join(PROJ, "work/u4-arrow-standard-audit-2/audit.py"))
a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
keys = meta["keys"]
broad = [k for k in keys if a.BROAD.search(k)]
unclassified = [k for k in broad if a.classify(k) is None]
syn = re.compile(r"cone|pointer|needle|spike|barb|dart|wedge|tip", re.I)
outside = [k for k in keys if syn.search(k) and not a.BROAD.search(k)]
print("keys", len(keys), "broad", len(broad), "unclassified_broad", unclassified)
print("synonym_outside_broad", outside, "count_outside", len(outside))
plants = ["Arrowhead.001 ", "Arrowhead..001", "B045 | Highlight.01x",
          "Shaft | Canoe", "Size | arrow", "Cone | canoe",
          "Pointer | canoe", "Arrowhead.0999", "B045 | Highlight.099",
          "Indicator | size", "Major axes", "Panel rails"]
for p in plants:
    cls = a.classify(p)
    probs = []
    if cls in ("head", "shaft"):
        probs = a.completeness({p: cls}, [], {})
    print("plant", repr(p), "classify", cls, "completeness", probs)
# judge boundaries
print("judge ratio at 7.65", a.judge(0.1377, 0.11, 0.018, "ROUND", "ROUND"))
print("judge ratio under", a.judge(0.1376, 0.11, 0.018, "ROUND", "ROUND"))
print("judge base/len at 0.72", a.judge(0.154, 0.11088, 0.018, "ROUND", "ROUND"))
print("judge base/len under", a.judge(0.154, 0.1108, 0.018, "ROUND", "ROUND"))
print("judge inf shaft", a.judge(0.154, 0.124, float("inf"), "ROUND", "ROUND"))
print("judge zero base", a.judge(0.154, 0.0, 0.018, "ROUND", "ROUND"))
print("shape inf dims", a.shape_class([0.154, 0.124, float("inf")]))
print("shape neg dims", a.shape_class([0.154, -0.124, 0.124]))
# completeness extra shapes
print("named_unpaired rig", a.completeness(
    {"Vector | canoe": "rig"}, [], {"Vector | canoe": "x"}))
print("paired_and_named", a.completeness(
    {"Arrowhead": "head", "Spindle | inlay": "shaft"},
    [("speed axis", "Arrowhead", "Spindle | inlay")],
    {"Arrowhead": "x"}))
print("pair_member_missing", a.completeness(
    {"Arrowhead": "head"}, [("x", "Arrowhead", "Shaft | canoe")], {}))
