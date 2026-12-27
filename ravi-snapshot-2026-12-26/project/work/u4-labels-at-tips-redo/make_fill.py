#!/usr/bin/env python3
"""U4-LABELS-AT-TIPS-REDO fill builder (placements stand, re-proved exact).

Writes unit4-build/spec-rows-labels-tips-fill.json (fill only; live spec/
untouched) and applies G11 fill + this fill to spec-copy/ here, then
censuses spec-copy vs (live+G11): only declared paths may differ.

Design (design.py/design.json): each boat label centre moves from the
front label plane to its arrow tip anchor (pin XY, z=max(pin,risen head)),
centre in the anchor depth plane, scale x depth-ratio so screen size /
cap px is preserved; houseboat below its anchor. Ramp: 11 static boats
step at f21 (hidden), houseboat/speedboat linear f526-613 (their existing
settle segment). Fine leaders (13) removed: label at tip + shaft hub->tip
carries the association; early threads/copper line (f1-17) kept.
Apply AFTER spec-g11-fill.json G11 redo (houseboat/speedboat was_sha binds
the G11-shifted channels). Basis: fresh live copy at redo start."""
import copy, hashlib, json, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "work/u4-labels-at-tips"))
import labels_common as C

ROOT = C.ROOT
HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = os.path.join(ROOT, "unit4-build/spec")
COPY = os.path.join(HERE, "spec-copy")


def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def ramp_at(boat, frame):
    if boat in ("houseboat", "speedboat"):
        return min(1.0, max(0.0, (frame - 526) / (613 - 526)))
    return 1.0 if frame >= 21 else 0.0


def apply_g11(spec_dir):
    """Apply spec-g11-fill.json entries to a spec dir (in memory dicts)."""
    g11 = json.load(open(os.path.join(ROOT, "unit4-build/spec-g11-fill.json")))
    files = {}
    for name in ("arrows.json", "anim.json", "layout.json"):
        files[name] = json.load(open(os.path.join(spec_dir, name)))
    for e in g11["entries"]:
        tgt = files[e["target"]]
        if e["op"] == "set_arrows_item_field":
            item = [i for i in tgt["map_arrows"]["items"] if i["id"] == e["select"]["id"]]
            assert len(item) == 1 and item[0].get(e["field"]) == e["was"], e["select"]
            item[0][e["field"]] = e["value"]
        elif e["op"] == "replace_channel":
            sel = [c for c in tgt["channels"] if c["owner"] == e["select"]["owner"]
                   and c["path"] == e["select"]["path"] and c["index"] == e["select"]["index"]]
            assert len(sel) == 1 and sha(sel[0]) == e["was_sha256"], e["select"]
            tgt["channels"][tgt["channels"].index(sel[0])] = copy.deepcopy(e["value"])
        elif e["op"] == "set_layout_loc_xy":
            obj = tgt["objects"][e["select"]["object"]]
            assert obj["loc"] == e["was"], e["select"]
            obj["loc"] = list(e["value"])
        else:
            raise AssertionError("unknown G11 op " + e["op"])
    return files


def main():
    design = json.load(open(os.path.join(ROOT, "work/u4-labels-at-tips/design.json")))
    # fresh spec copy from live, then G11 applied (declared apply order)
    if os.path.exists(COPY):
        shutil.rmtree(COPY)
    shutil.copytree(SPEC, COPY, ignore=shutil.ignore_patterns("__pycache__"))
    g11_files = apply_g11(COPY)
    for name, data in g11_files.items():
        json.dump(data, open(os.path.join(COPY, name), "w"), indent=1)
    # baseline snapshot (live+G11) for census diff
    baseline = {}
    for name in sorted(os.listdir(COPY)):
        if name.endswith(".json"):
            baseline[name] = json.load(open(os.path.join(COPY, name)))

    anim = json.load(open(os.path.join(COPY, "anim.json")))
    layout = json.load(open(os.path.join(COPY, "layout.json")))
    leaders = json.load(open(os.path.join(COPY, "leaders.json")))
    idiff = json.load(open(os.path.join(COPY, "intended-differences.json")))
    entries = []

    for boat in C.BOATS:
        off, s = design[boat]["off"], design[boat]["s"]
        for path, index in ([("location", i) for i in range(3)]
                            + [("scale", i) for i in range(3)]):
            sel = [c for c in anim["channels"] if c["owner"] == f"Word | {boat}"
                   and c["path"] == path and c["index"] == index]
            assert len(sel) == 1, (boat, path, index, len(sel))
            old = sel[0]
            assert old.get("keys"), (boat, path, index, "no keys")
            new = copy.deepcopy(old)
            for k in new["keys"]:
                r = ramp_at(boat, k["co"][0])
                if path == "location":
                    delta = r * off[index]
                    k["co"][1] += delta; k["hl"][1] += delta; k["hr"][1] += delta
                else:
                    f = 1.0 + r * (s - 1.0)
                    k["co"][1] *= f; k["hl"][1] *= f; k["hr"][1] *= f
            new["source"] = "U4-LABELS-AT-TIPS-REDO"
            new["fix"] = (f"U4-LABELS-AT-TIPS-REDO label at tip {boat}: off "
                          f"{[round(v,3) for v in off]} scale x{s:.3f} "
                          f"ramp {'f526-613' if boat in ('houseboat','speedboat') else 'step f21'}")
            entries.append({"row": "LT-" + boat, "op": "replace_channel",
                            "target": "anim.json",
                            "select": {"owner": f"Word | {boat}", "path": path, "index": index},
                            "was_sha256": sha(old), "value": new})
            anim["channels"][anim["channels"].index(old)] = new
        obj = layout["objects"][f"Word | {boat}"]
        was = list(obj["loc"])
        value = [was[i] + off[i] for i in range(3)]
        entries.append({"row": "LT-" + boat, "op": "set_layout_loc_xy",
                        "target": "layout.json",
                        "select": {"object": f"Word | {boat}"},
                        "was": was, "value": value})
        obj["loc"] = value

    fine = [i for i in leaders["more_items"] if i["id"].startswith("B039 | Fine leader")]
    assert len(fine) == 13, len(fine)
    for item in fine:
        entries.append({"row": "LT-leaders", "op": "remove_leaders_item",
                        "target": "leaders.json",
                        "select": {"list": "more_items", "id": item["id"]},
                        "was": copy.deepcopy(item), "value": None,
                        "reason": "label sits at its arrow tip; shaft hub->tip carries "
                                  "the association, fine leader pin->front-plane label "
                                  "is the centre fan Hadi rejected 2026-12-26 18:38"})
        leaders["more_items"].remove(item)
    assert leaders["more_items"] == [], leaders["more_items"]
    assert len(leaders["items"]) == 3

    diff_row = {
        "id": "labels-at-tips-no-fine-leaders", "pattern": "leader only when needed",
        "status": "declared U4-LABELS-AT-TIPS-REDO Dec 26 2026 (Hadi 18:38; re-proved on G11 redo exact geometry)",
        "what": "13 boat labels sit at their arrow tips (centre in tip depth plane, "
                "scale x depth-ratio, houseboat below its tip); 13 B039 fine leaders "
                "removed, early threads/copper line f1-17 kept",
        "span": "574-1962",
        "objects": [f"Word | {b}" for b in C.BOATS]
                   + [f"B039 | Fine leader {b}" for b in C.BOATS],
        "proof": "work/u4-labels-at-tips-redo/prove.py: exact head-origin geometry clearance >=8px settled every "
                 "card vs every Head/Map pin, own-anchor gap table, leader census "
                 "13->0 fine leaders f619-1962",
        "known_bad": "front-plane labels 83-549px from own pin + 13 fine leaders "
                     "fanning pin cluster to front plane (mean 145px at f1501); "
                     "longship label over own pin -0.6px settled",
        "compare": "judged, never exempted"}
    assert all(r["id"] != diff_row["id"] for r in idiff["differences"])
    entries.append({"row": "LT-diff", "op": "add_difference",
                    "target": "intended-differences.json", "select": None,
                    "value": diff_row, "reason": ""})
    idiff["differences"].append(diff_row)

    for name, data in (("anim.json", anim), ("layout.json", layout),
                       ("leaders.json", leaders),
                       ("intended-differences.json", idiff)):
        json.dump(data, open(os.path.join(COPY, name), "w"), indent=1)

    fill = {
        "job": "U4-LABELS-AT-TIPS-REDO",
        "basis": "fresh copy of live unit4-build/spec/ at redo start (sha256 list work/u4-labels-at-tips-redo/live-spec-sha-before.txt) + G11 redo fill applied first; 1962-frame build basis",
        "redo_of": "U4-LABELS-AT-TIPS", "method_source": "REV-U4-LABELS-AT-TIPS",
        "status": "fill only; live unit4-build/spec/ untouched; placements unchanged from U4-LABELS-AT-TIPS, re-proved on G11 redo exact head-origin geometry (work/u4-labels-at-tips-redo/prove.log); apply after spec-g11-fill.json + its kit head_z change, then re-draft + gate + stills",
        "design": "labels at arrow tips (design.json): centre in tip depth plane, "
                  "own-anchor gap <=24px (houseboat <=32 below its tip), clearance "
                  ">=10px settled at f680 to every Head/Map pin, scale x depth-ratio "
                  "preserves screen size/cap px; ramp step f21 (11 boats, hidden) / "
                  "linear f526-613 (houseboat/speedboat settle segment); 13 fine "
                  "leaders removed, early threads kept",
        "apply": {
            "order": "apply unit4-build/spec-g11-fill.json first (G11 redo head-origin geometry + its kit head_z change), then this fill; was_sha256 binds post-G11 channels on the fresh live basis",
            "replace_channel": "anim.json channels entry owner/path/index == select "
                               "replaced by value; refuse if sha256 of current "
                               "(sort_keys json) != was_sha256",
            "set_layout_loc_xy": "layout.json objects[select.object].loc = value "
                                 "(full xyz); refuse if current != was",
            "remove_leaders_item": "leaders.json[select.list] item id == select.id "
                                   "removed; refuse if absent or != was",
            "add_difference": "intended-differences.json differences append value; "
                              "refuse if id already present",
            "promote": "back up live spec first (dated copy + sha list); hash-compare "
                       "live spec against work/u4-labels-at-tips-redo/live-spec-sha-before.txt "
                       "and refuse on drift (rerun make_fill.py on a fresh copy instead); "
                       "after apply, census diff vs live+G11 must show only declared paths"},
        "kit_changes_needed": [
            "none beyond G11 redo kit head_z change: Word location/scale channels and "
            "leaders.json more_items are existing builder routes (anim L4, "
            "arrow_layer plan_leaders items+more_items)"],
        "derived": {b: {"off": [round(v, 6) for v in design[b]["off"]],
                        "scale": round(design[b]["s"], 6),
                        "anchor": [round(v, 6) for v in design[b]["anchor"]],
                        "centre": [round(v, 6) for v in design[b]["centre"]],
                        "dist_px_f680": round(design[b]["dist_px"], 1),
                        "own_gap_px_f680": round(design[b]["own_gap680"], 1),
                        "min_clear_px_f680": round(design[b]["min_clear680"], 1)}
                    for b in C.BOATS},
        "entries": entries}
    out = os.path.join(ROOT, "unit4-build/spec-rows-labels-tips-fill.json")
    old_fill = json.load(open(out)) if os.path.exists(out) else None
    json.dump(fill, open(out, "w"), indent=1)
    print("fill written", out, "entries", len(entries))
    if old_fill:
        print("previous fill job", old_fill.get("job"), "entries", len(old_fill["entries"]))
        same = sum(1 for a, b in zip(old_fill["entries"], entries) if a == b)
        print("entries byte-identical to previous fill", same, "of", len(entries),
              "(differences are fresh-basis was_sha/was + REDO source/fix strings; placements off/scale unchanged)")

    # census diff spec-copy vs baseline (live+G11): declared paths only
    declared = set()
    for e in entries:
        if e["op"] == "replace_channel":
            declared.add((e["target"], "channels", e["select"]["owner"],
                          e["select"]["path"], e["select"]["index"]))
        elif e["op"] == "set_layout_loc_xy":
            declared.add((e["target"], "objects", e["select"]["object"], "loc"))
        elif e["op"] == "remove_leaders_item":
            declared.add((e["target"], "more_items"))
        elif e["op"] == "add_difference":
            declared.add((e["target"], "differences"))
    changed, undeclared = [], []
    def walk(name, path, a, b):
        if a == b:
            return
        if isinstance(a, dict) and isinstance(b, dict) and set(a) == set(b):
            for k in a:
                walk(name, path + (k,), a[k], b[k])
            return
        changed.append((name, path))
    for name, base in baseline.items():
        now = json.load(open(os.path.join(COPY, name)))
        if name == "anim.json":
            bch = {(c["owner"], c["path"], c["index"]): c for c in base["channels"]}
            nch = {(c["owner"], c["path"], c["index"]): c for c in now["channels"]}
            assert set(bch) == set(nch)
            for key in bch:
                if bch[key] != nch[key]:
                    changed.append((name, ("channels",) + key))
                    if (name, "channels") + key not in declared:
                        undeclared.append((name, key))
            rest_b = {k: v for k, v in base.items() if k != "channels"}
            rest_n = {k: v for k, v in now.items() if k != "channels"}
            walk(name, (), rest_b, rest_n)
        else:
            walk(name, (), base, now)
    for name, path in changed:
        if name == "anim.json" and path and path[0] == "channels":
            continue
        key = (name,) + tuple(path[:1])
        if key not in declared and (name,) + tuple(path) not in declared:
            # layout loc path is objects/<name>/loc
            if not (name == "layout.json" and len(path) == 3 and path[2] == "loc"
                    and (name, "objects", path[1], "loc") in declared):
                undeclared.append((name, path))
    print("census changed paths", len(changed))
    from collections import Counter
    print("by file", dict(Counter(n for n, _ in changed)))
    print("undeclared paths", undeclared)
    assert not undeclared
    json.dump({"changed": [[n, list(map(str, p))] for n, p in changed],
               "undeclared": []},
              open(os.path.join(HERE, "spec-census-diff.json"), "w"), indent=1)
    print("MAKE-FILL OK")


if __name__ == "__main__":
    main()
