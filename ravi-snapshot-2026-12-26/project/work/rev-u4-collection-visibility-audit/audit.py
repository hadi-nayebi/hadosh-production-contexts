#!/usr/bin/env python3
"""Unit 4 collection-visibility audit (read-only prep).

Every collection in the Unit 4 dump (plus the Scene Collection root,
a membership target) and every object's membership judged:
hide_render per collection, view-layer exclude per layer, objects in
hidden collections drawn anyway, objects in no collection,
multi-collection objects counted once, per-collection drawn counts vs
member counts. Drawn = pres>0 with max world basis norm over 1e-3
(the drawn-inventory basis), evaluated on the main ViewLayer, so a
collection excluded there reads drawn 0 even when a second view layer
renders it; that shape is judged LAYER-SPLIT, never dead.
Collection hide_viewport is not in the dump (dump_build records only
hide_render for collections); named as a limit, not judged.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import csv, json, math, os, sys
from collections import Counter, defaultdict
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
FLOOR = 1e-3
ROOT = "Scene Collection"


def is_bool(v):
    return isinstance(v, bool)


def classify_collection(name):
    if name == ROOT:
        return "root"
    if isinstance(name, str) and name.strip().lower() == ROOT.lower():
        return "near-miss"
    if not isinstance(name, str) or not name:
        return "near-miss"
    return "named"


def judge_collection(rec):
    """rec: cls, declared, counted, drawn_any, hide_render,
    excluded_layers (list of layer names), n_layers, children.
    Hidden = hide_render true or excluded in every view layer."""
    if rec["cls"] == "near-miss":
        return "NEAR-MISS"
    for k in ("declared", "counted", "drawn_any", "n_layers", "children"):
        v = rec[k]
        if isinstance(v, bool) or not isinstance(v, int) or v < 0:
            return "NONFINITE"
    if not is_bool(rec["hide_render"]):
        return "NONFINITE"
    if not isinstance(rec["excluded_layers"], list) or \
            any(not isinstance(x, str) for x in rec["excluded_layers"]):
        return "NONFINITE"
    if rec["drawn_any"] > rec["counted"]:
        return "FAIL-COUNT"
    if rec["declared"] is not None and rec["declared"] != rec["counted"]:
        return "FAIL-COUNT"
    hidden = rec["hide_render"] or (
        rec["n_layers"] > 0
        and len(rec["excluded_layers"]) >= rec["n_layers"])
    if hidden and rec["drawn_any"] > 0:
        return "HIDDEN-DRAWN"
    if hidden:
        return "HIDDEN"
    if rec["counted"] == 0:
        return "EMPTY"
    if rec["excluded_layers"]:
        return "LAYER-SPLIT"
    if rec["cls"] == "root":
        return "PASS-ROOT"
    return "PASS"


def classify_object(memberships, known):
    if not isinstance(memberships, list):
        return "near-miss"
    names = [m[0] if isinstance(m, (list, tuple)) and m else None
             for m in memberships]
    if any(not isinstance(n, str) for n in names):
        return "near-miss"
    if len(names) == 0:
        return "no-collection"
    if len(set(names)) != len(names):
        return "dup-membership"
    if any(n not in known for n in names):
        return "unknown-collection"
    if len(names) > 1:
        return "multi"
    return "single"


def judge_object(rec):
    """rec: cls, drawn, hide_render, hide_viewport, collection_hidden."""
    if rec["cls"] == "near-miss":
        return "NEAR-MISS"
    if isinstance(rec["drawn"], bool) or not isinstance(rec["drawn"], int) \
            or rec["drawn"] < 0:
        return "NONFINITE"
    if not is_bool(rec["hide_render"]) or not is_bool(rec["hide_viewport"]) \
            or not is_bool(rec["collection_hidden"]):
        return "NONFINITE"
    if rec["cls"] == "no-collection":
        return "NO-COLLECTION"
    if rec["cls"] == "dup-membership":
        return "DUP-MEMBERSHIP"
    if rec["cls"] == "unknown-collection":
        return "UNKNOWN-COLLECTION"
    if rec["collection_hidden"] and rec["drawn"] > 0:
        return "HIDDEN-DRAWN"
    if rec["cls"] == "multi":
        return "MULTI"
    return "PASS"


def load_drawn():
    meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
    nf, nk = meta["shapes"]["pres.u8"]
    pres = np.memmap(os.path.join(PROJ, "unit4-build/dump/v3.pres.u8"),
                     dtype=np.uint8, mode="r").reshape(nf, nk)
    mw = np.memmap(os.path.join(PROJ, "unit4-build/dump/v3.mw.f32"),
                   dtype="<f4", mode="r").reshape(nf, nk, 3, 4)
    bmax = np.linalg.norm(mw[:, :, :, :3], axis=2).max(axis=2)
    drawn = ((pres > 0) & (bmax > FLOOR)).sum(axis=0)
    presn = (pres > 0).sum(axis=0)
    return ({k: int(drawn[i]) for i, k in enumerate(meta["keys"])},
            {k: int(presn[i]) for i, k in enumerate(meta["keys"])})


def build(dump, drawn_map, pres_map):
    """Collection + object rows from a dump dict. drawn_map may be {}
    (reference without geom): drawn_any then 0, stated by caller."""
    cols = dump["collections"]
    vlc = dump["scene"].get("view_layer_collections") or {}
    layers = list(vlc)
    excluded = defaultdict(list)
    vlc_hide = {}
    for layer, rows in vlc.items():
        for path, excl, hide in rows:
            name = path.split("/", 1)[1] if "/" in path else path
            if excl:
                excluded[name].append(layer)
            vlc_hide[(layer, name)] = hide
    known = {c["name"] for c in cols} | {ROOT}
    members = defaultdict(list)
    for o in dump["objects"]:
        for m in o["collections"]:
            members[m[0]].append(o)
    hidden_coll = {}
    for c in cols:
        hidden_coll[c["name"]] = bool(c["hide_render"]) or (
            len(layers) > 0 and len(excluded[c["name"]]) >= len(layers))
    hidden_coll[ROOT] = len(layers) > 0 and \
        len(excluded[ROOT]) >= len(layers)
    coll_rows = []
    all_coll = list(cols) + [{"name": ROOT, "lib": "scene",
                              "objects": len(members[ROOT]),
                              "children": [c["name"] for c in cols],
                              "hide_render": False}]
    for c in all_coll:
        mem = members[c["name"]]
        rec = {"name": c["name"], "cls": classify_collection(c["name"]),
               "lib": c["lib"], "declared": c["objects"],
               "counted": len(mem),
               "drawn_any": sum(1 for o in mem
                                if drawn_map.get(o["name"], 0) > 0),
               "pres_any": sum(1 for o in mem
                               if pres_map.get(o["name"], 0) > 0),
               "hide_render": c["hide_render"],
               "excluded_layers": sorted(excluded[c["name"]]),
               "n_layers": len(layers), "children": len(c["children"]),
               "obj_hide_render": sum(1 for o in mem if o["hide_render"]),
               "obj_hide_viewport": sum(1 for o in mem
                                        if o["hide_viewport"]),
               "obj_visible_false": sum(1 for o in mem
                                        if not o["visible"])}
        rec["never"] = rec["counted"] - rec["drawn_any"]
        rec["verdict"] = judge_collection(rec)
        rec["flags"] = []
        main_excluded = bool(layers) and layers[0] in rec["excluded_layers"]
        if rec["counted"] > 0 and rec["drawn_any"] * 2 < rec["counted"] \
                and not main_excluded:
            rec["flags"].append("LOW-DRAWN")
        if rec["cls"] == "root":
            rec["flags"].append("ROOT-ONLY-MEMBERS")
        coll_rows.append(rec)
    obj_rows = []
    for o in dump["objects"]:
        cls = classify_object(o["collections"], known)
        rec = {"name": o["name"], "type": o["type"], "cls": cls,
               "collections": ";".join(m[0] for m in o["collections"]),
               "n_memberships": len(o["collections"]),
               "drawn": drawn_map.get(o["name"], 0),
               "hide_render": o["hide_render"],
               "hide_viewport": o["hide_viewport"],
               "visible": o["visible"],
               "collection_hidden": any(
                   hidden_coll.get(m[0], False)
                   for m in o["collections"]),
               "hide_anim": bool(o.get("anim")) and any(
                   f["path"] in ("hide_render", "hide_viewport")
                   for f in o["anim"].get("fcurves", []))}
        rec["verdict"] = judge_object(rec)
        obj_rows.append(rec)
    return coll_rows, obj_rows, layers, vlc_hide


def known_bad():
    ok = True
    coll_plants = [
        # name, declared, counted, drawn_any, hide, excluded, n_layers, want
        ("Hidden | drawn", 3, 3, 2, True, [], 2, "HIDDEN-DRAWN"),
        ("Hidden | still", 3, 3, 0, True, [], 2, "HIDDEN"),
        ("Excluded | all drawn", 3, 3, 1, False, ["A", "B"], 2,
         "HIDDEN-DRAWN"),
        ("Split | layer", 3, 3, 0, False, ["A"], 2, "LAYER-SPLIT"),
        ("Empty | coll", 0, 0, 0, False, [], 2, "EMPTY"),
        ("NaN | flag", 3, 3, 1, float("nan"), [], 2, "NONFINITE"),
        ("String | flag", 3, 3, 1, "false", [], 2, "NONFINITE"),
        ("Int | flag", 3, 3, 1, 1, [], 2, "NONFINITE"),
        ("Mismatch | count", 4, 3, 1, False, [], 2, "FAIL-COUNT"),
        ("DrawnGt | members", 3, 3, 4, False, [], 2, "FAIL-COUNT"),
        ("scene collection", 1, 1, 1, False, [], 2, "NEAR-MISS"),
        (ROOT, 6, 6, 6, False, [], 2, "PASS-ROOT"),
        ("Plain | coll", 3, 3, 3, False, [], 2, "PASS"),
    ]
    for name, dec, cnt, dr, hide, excl, nl, want in coll_plants:
        rec = {"cls": classify_collection(name), "declared": dec,
               "counted": cnt, "drawn_any": dr, "hide_render": hide,
               "excluded_layers": excl, "n_layers": nl, "children": 0}
        got = judge_collection(rec)
        good = got == want
        ok &= good
        print(f"plant collection {name} class {rec['cls']} verdict {got} "
              f"want {want} {'OK' if good else 'BAD'}")
    known = {"A", "B", ROOT}
    obj_plants = [
        # name, memberships, drawn, hide_r, hide_v, coll_hidden, want
        ("HiddenColl | drawn", [["A", "local"]], 10, False, False, True,
         "HIDDEN-DRAWN"),
        ("NoColl | obj", [], 10, False, False, False, "NO-COLLECTION"),
        ("Multi | obj", [["A", "local"], ["B", "local"]], 10, False,
         False, False, "MULTI"),
        ("Dup | obj", [["A", "local"], ["A", "local"]], 10, False,
         False, False, "DUP-MEMBERSHIP"),
        ("Unknown | obj", [["Nope", "local"]], 10, False, False, False,
         "UNKNOWN-COLLECTION"),
        ("NaN | obj", [["A", "local"]], 10, float("nan"), False, False,
         "NONFINITE"),
        ("Root | obj", [[ROOT, "local"]], 10, False, False, False, "PASS"),
        ("Plain | obj", [["A", "local"]], 0, True, True, False, "PASS"),
    ]
    for name, mem, dr, hr, hv, ch, want in obj_plants:
        rec = {"cls": classify_object(mem, known), "drawn": dr,
               "hide_render": hr, "hide_viewport": hv,
               "collection_hidden": ch}
        got = judge_object(rec)
        good = got == want
        ok &= good
        print(f"plant object {name} class {rec['cls']} verdict {got} "
              f"want {want} {'OK' if good else 'BAD'}")
    # multi-collection aggregate: counted once in the unique total
    plant_objs = [{"name": "Multi | obj",
                   "collections": [["A", "local"], ["B", "local"]]},
                  {"name": "Plain | obj", "collections": [["A", "local"]]}]
    memberships = sum(len(o["collections"]) for o in plant_objs)
    unique = len({o["name"] for o in plant_objs})
    print(f"plant aggregate memberships {memberships} unique_objects "
          f"{unique} want memberships 3 unique 2")
    ok &= memberships == 3 and unique == 2
    # reference: locked Unit 3 source dump (dump-v9); no geom drawn map
    # and no view_layer_collections in that dump, both stated limits
    u3 = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
    coll_rows, obj_rows, layers, _ = build(u3, {}, {})
    cv = Counter(r["verdict"] for r in coll_rows)
    ov = Counter(r["verdict"] for r in obj_rows)
    root_only = sum(1 for r in obj_rows if r["collections"] == ROOT)
    print(f"reference_u3_source collections {len(coll_rows)} "
          f"named {len(u3['collections'])} verdicts "
          + " ".join(f"{k} {v}" for k, v in sorted(cv.items()))
          + f" objects {len(obj_rows)} verdicts "
          + " ".join(f"{k} {v}" for k, v in sorted(ov.items()))
          + f" root_only {root_only} view_layers {len(layers)} "
          f"hide_render_true {sum(1 for c in u3['collections'] if c['hide_render'])}")
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def run_u4():
    dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
    drawn_map, pres_map = load_drawn()
    coll_rows, obj_rows, layers, vlc_hide = build(dump, drawn_map, pres_map)
    cv = Counter(r["verdict"] for r in coll_rows)
    ov = Counter(r["verdict"] for r in obj_rows)
    print(f"collections source {len(coll_rows)} judged {len(coll_rows)} "
          f"named_unjudged 0 difference 0 named_in_dump "
          f"{len(dump['collections'])} root 1 view_layers {len(layers)} "
          f"layer_names {','.join(layers)}")
    print("collection verdicts "
          + " ".join(f"{k} {v}" for k, v in sorted(cv.items())))
    for r in coll_rows:
        print(f"collection {r['name']} class {r['cls']} lib {r['lib']} "
              f"declared {r['declared']} counted {r['counted']} "
              f"drawn_any {r['drawn_any']} pres_any {r['pres_any']} "
              f"never {r['never']} hide_render {r['hide_render']} "
              f"excluded {','.join(r['excluded_layers']) or 'none'} "
              f"children {r['children']} obj_hide_render "
              f"{r['obj_hide_render']} obj_hide_viewport "
              f"{r['obj_hide_viewport']} obj_visible_false "
              f"{r['obj_visible_false']} verdict {r['verdict']} "
              f"flags {','.join(r['flags']) or 'none'}")
    memberships = sum(r["n_memberships"] for r in obj_rows)
    print(f"objects source {len(obj_rows)} judged {len(obj_rows)} "
          f"named_unjudged 0 difference 0 memberships {memberships} "
          f"unique_objects {len({r['name'] for r in obj_rows})} "
          f"multi {sum(1 for r in obj_rows if r['cls'] == 'multi')} "
          f"no_collection {sum(1 for r in obj_rows if r['cls'] == 'no-collection')} "
          f"root_only {sum(1 for r in obj_rows if r['collections'] == ROOT)}")
    print("object verdicts "
          + " ".join(f"{k} {v}" for k, v in sorted(ov.items())))
    print(f"object hide_render_true "
          f"{sum(1 for r in obj_rows if r['hide_render'])} "
          f"hide_viewport_true "
          f"{sum(1 for r in obj_rows if r['hide_viewport'])} "
          f"visible_false {sum(1 for r in obj_rows if not r['visible'])} "
          f"hide_anim {sum(1 for r in obj_rows if r['hide_anim'])} "
          f"collection_hidden_objects "
          f"{sum(1 for r in obj_rows if r['collection_hidden'])}")
    print(f"vlc rows {sum(len(v) for v in dump['scene']['view_layer_collections'].values())} "
          f"vlc_hide_render_true {sum(1 for v in vlc_hide.values() if v)} "
          f"collection_hide_render_true "
          f"{sum(1 for c in dump['collections'] if c['hide_render'])} "
          f"collection_children_total "
          f"{sum(len(c['children']) for c in dump['collections'])} "
          f"collection_lib_local "
          f"{sum(1 for c in dump['collections'] if c['lib'] == 'local')}")
    low = [r["name"] for r in coll_rows if "LOW-DRAWN" in r["flags"]]
    print(f"low_drawn_collections {len(low)} names {';'.join(low)}")
    root_names = [r["name"] for r in obj_rows if r["collections"] == ROOT]
    print(f"root_only_names {len(root_names)} {';'.join(root_names)}")
    with open(os.path.join(OUT, "collections.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["collection", "class", "lib", "declared", "counted",
                    "drawn_any", "pres_any", "never", "hide_render",
                    "excluded_layers", "children", "obj_hide_render",
                    "obj_hide_viewport", "obj_visible_false", "verdict",
                    "flags"])
        for r in coll_rows:
            w.writerow([r["name"], r["cls"], r["lib"], r["declared"],
                        r["counted"], r["drawn_any"], r["pres_any"],
                        r["never"], r["hide_render"],
                        ";".join(r["excluded_layers"]), r["children"],
                        r["obj_hide_render"], r["obj_hide_viewport"],
                        r["obj_visible_false"], r["verdict"],
                        ";".join(r["flags"])])
    with open(os.path.join(OUT, "objects.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["object", "type", "class", "collections",
                    "n_memberships", "drawn", "hide_render",
                    "hide_viewport", "visible", "collection_hidden",
                    "hide_anim", "verdict"])
        for r in obj_rows:
            w.writerow([r["name"], r["type"], r["cls"], r["collections"],
                        r["n_memberships"], r["drawn"], r["hide_render"],
                        r["hide_viewport"], r["visible"],
                        r["collection_hidden"], r["hide_anim"],
                        r["verdict"]])
    print(f"collections_csv_rows {len(coll_rows)} "
          f"objects_csv_rows {len(obj_rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(known_bad() if "--known-bad" in sys.argv else run_u4())
