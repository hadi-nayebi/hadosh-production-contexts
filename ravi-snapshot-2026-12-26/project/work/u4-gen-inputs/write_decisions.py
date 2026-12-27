import json, sys, os, importlib
sys.path.insert(0, os.path.dirname(__file__))
OUT = os.path.expanduser("~/workspace/projects/section-zero-blender/unit4-build/")
items = []
for m in ["items_c1", "items_taste", "items_c23"]:
    try:
        mod = importlib.import_module(m)
    except ModuleNotFoundError:
        continue
    for name in ("C1", "TASTE", "C23"):
        items += getattr(mod, name, [])
ids = [i["id"] for i in items]
dup = {x for x in ids if ids.count(x) > 1}
assert not dup, dup
for i in items:
    for k in ("id", "chunk", "finding", "decision", "apply", "evidence"):
        assert i.get(k), (i.get("id"), k)
    assert i["chunk"] in ("C1", "C2", "C3"), i["id"]
    i.setdefault("taste", False)
    i.setdefault("scope", "chunk")
    if i["taste"]:
        assert i.get("question"), i["id"]
order = {"C1": 0, "C2": 1, "C3": 2}
items.sort(key=lambda i: order[i["chunk"]])
status = sys.argv[1] if len(sys.argv) > 1 else "C1 decided"
doc = {"job": "U4-GEN-INPUTS-2", "redo_of": "U4-GEN-INPUTS", "status": status,
       "basis": "frames on accepted dump basis unit4-build/dump (1962 f, B036 f1 ... B048 f1842); chunks C1 1-680, C2 681-1298, C3 1299-1962; build+compare on this basis, then GEN edit list [[119,-9],[1290,-3]] (new 1962-basis edits only) via kit/retime_scene.py on chunk copies -> unit 1950 f, chunks C1 1-671, C2 672-1286, C3 1287-1950",
       "counts": {c: sum(1 for i in items if i["chunk"] == c) for c in order} | {"taste": sum(i["taste"] for i in items), "total": len(items)},
       "items": items}
json.dump(doc, open(OUT + "gen-inputs-decisions.json", "w"), indent=1, ensure_ascii=False)
L = ["# Unit 4 GEN inputs: decisions for every audit finding", "",
     f"U4-GEN-INPUTS-2 (redo of U4-GEN-INPUTS after REV-U4-GEN-INPUTS), Dec 26 2026. Status: **{status}**. Machine-readable twin: `gen-inputs-decisions.json` (same ids).",
     "Frames are on the accepted dump basis (unit4-build/dump, 1962 frames, markers B036 f1 ... B048 f1842). Chunks: C1 1-680, C2 681-1298, C3 1299-1962 (build + compare basis). Retime after compare: GEN edit list [[119,-9],[1290,-3]] (PA-1, PA-3; new 1962-basis edits only, old 1908-basis edits are already baked in) applied by kit/retime_scene.py to chunk-blend copies -> unit 1950 frames, chunks C1 1-671, C2 672-1286, C3 1287-1950.",
     "Criterion: the common-sense, objectively correct choice (section_zero_standards). Story order: nothing on screen before narration introduces it.",
     "Taste items: the recommended option is APPLIED in the build; the full-context question for Hadi is under the item.",
     "Pipeline freeze: where an audit asks for a new 'GEN check re-proves ...', no new gate goes in front of the film mid-unit; existing Unit 3 film checks run on the built picture; new checks are a between-units job (DB-* rows).", "",
     "Round-one audits superseded by their redos (STORY-ORDER 1/2 by -3, PAUSE-RETIME by -2, NAMING-EMPHASIS by -2, EXIT by -2, ARROW-STANDARD by -2, VIEWLAYER/ARMATURE/WORKSPACE corrections by -2) are decided through the redo rows.", "", "Counts: " + ", ".join(f"{k} {v}" for k, v in doc["counts"].items()), ""]
cur = None
for i in items:
    if i["chunk"] != cur:
        cur = i["chunk"]; L += ["", f"## {cur}", ""]
    tag = " (TASTE, recommended applied)" if i["taste"] else ""
    sc = " [unit-wide]" if i["scope"] == "unit-wide" else ""
    L += [f"### {i['id']}{sc}{tag}", f"- Source: {i.get('source','')}", f"- Finding: {i['finding']}",
          f"- **Decision:** {i['decision']}", f"- Apply: {i['apply']}", f"- Evidence: {i['evidence']}"]
    if i.get("question"):
        L += [f"- Question for Hadi{' (already answered, do not send)' if i.get('already_answered') else ''}: {i['question']}"]
open(OUT + "GEN-INPUTS-DECISIONS.md", "w").write("\n".join(L) + "\n")
print(doc["counts"])
