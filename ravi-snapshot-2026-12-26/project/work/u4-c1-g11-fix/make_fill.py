#!/usr/bin/env python3
"""U4-C1-G11-FIX fill builder. Writes unit4-build/spec-g11-fill.json (fill only,
live spec/ untouched) and applies it to work/u4-c1-g11-fix/spec-copy, then
censuses spec-copy vs live spec: only declared paths may differ.
Design: restore head rise (tip_z per boat from v3 evaluated dump) + CC-1/CC-2
card offsets from offsets.json (prove_g11.py search)."""
import copy, hashlib, json, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "unit4-build"))
import gate_u4_gen as G

def rdp(frames, vals, tol=0.01):
    """Sparse keys approximating vals[frames] within tol (max vertical error)."""
    keep = [0, len(frames) - 1]
    stack = [(0, len(frames) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        fa, fb, va, vb = frames[a], frames[b], vals[a], vals[b]
        pred = va + (vb - va) * (frames[a:b+1] - fa) / (fb - fa)
        err = np.abs(vals[a:b+1] - pred)
        i = int(np.argmax(err))
        if err[i] > tol:
            keep.append(a + i)
            stack += [(a, a + i), (a + i, b)]
    keep = sorted(set(keep))
    return [[float(frames[i]), round(float(vals[i]), 6)] for i in keep]

def main():
    offsets = {k: tuple(v) for k, v in json.load(open(os.path.join(HERE, "offsets.json"))).items()}
    spec_copy = os.path.join(HERE, "spec-copy")
    arrows = json.load(open(os.path.join(spec_copy, "arrows.json")))
    anim = json.load(open(os.path.join(spec_copy, "anim.json")))
    layout = json.load(open(os.path.join(spec_copy, "layout.json")))
    boats = [r["boat"] for r in json.load(open(os.path.join(spec_copy, "boats_map.json")))["boats"]]
    vmeta, vmw, vpres, vcol, vch = G.load_dump(os.path.join(ROOT, "unit4-build/dump-gen-c01"), "v3")
    vd = G.Dump(vmeta, vmw, vpres, vcol, vch)
    frames = np.arange(1, 1963, dtype=np.float64)

    assert all("tip_z" not in i for i in arrows["map_arrows"]["items"]), \
        "spec-copy already filled; refresh it from live spec first"
    entries, derived = [], {}
    for item in arrows["map_arrows"]["items"]:
        b = item["id"]
        z = np.asarray(vmw[:, vd.idx[f"Head | {b}"], 2, 3], dtype=np.float64)
        keys = rdp(frames, z)
        # verify sparse fit
        pred = np.interp(frames, [k[0] for k in keys], [k[1] for k in keys])
        err = float(np.abs(pred - z).max())
        assert err <= 0.011, (b, err)
        value = {"settled_z_f613": round(float(z[612]), 6),
                 "keys": keys, "fit_tol_u": 0.01, "fit_max_err_u": round(err, 6),
                 "source": "unit4-build/dump-gen-c01 v3 Head | %s world z, f1-1962" % b}
        entries.append({"row": "G11-RISE", "op": "set_arrows_item_field",
                        "target": "arrows.json", "select": {"id": b},
                        "field": "tip_z", "was": item.get("tip_z"), "value": value})
        derived[b] = {"tip_z_keys": len(keys), "settled_z_f613": value["settled_z_f613"],
                      "z_f1": round(float(z[0]), 4), "z_max": round(float(z.max()), 4)}
        item["tip_z"] = value
    print("tip_z derived", json.dumps(derived))

    for boat, off in offsets.items():
        for index in (0, 1):
            sel = [c for c in anim["channels"] if c["owner"] == f"Word | {boat}"
                   and c["path"] == "location" and c["index"] == index]
            assert len(sel) == 1, (boat, index, len(sel))
            old = sel[0]
            new = copy.deepcopy(old)
            for k in new["keys"]:
                k["co"][1] += off[index]
                k["hl"][1] += off[index]
                k["hr"][1] += off[index]
            new["source"] = "U4-C1-G11-FIX"
            new["fix"] = "U4-C1-G11-FIX CC-1/CC-2 card offset %s" % (off,)
            entries.append({"row": "CC-1" if boat == "speedboat" else "CC-2",
                            "op": "replace_channel", "target": "anim.json",
                            "select": {"owner": f"Word | {boat}", "path": "location",
                                       "index": index},
                            "was_sha256": hashlib.sha256(json.dumps(
                                old, sort_keys=True).encode()).hexdigest(),
                            "value": new})
            anim["channels"][anim["channels"].index(old)] = new
        loc = layout["objects"][f"Word | {boat}"]["loc"]
        entries.append({"row": "CC-1" if boat == "speedboat" else "CC-2",
                        "op": "set_layout_loc_xy", "target": "layout.json",
                        "select": {"object": f"Word | {boat}"},
                        "was": list(loc), "value": [loc[0] + off[0], loc[1] + off[1], loc[2]]})
        layout["objects"][f"Word | {boat}"]["loc"] = entries[-1]["value"]
        print(boat, "offset", off, "layout loc", entries[-1]["value"])

    fill = {
        "job": "U4-C1-G11-FIX",
        "basis": "1962-frame build basis; C1 f1-680 judged, tip_z keys f1-1962",
        "status": "fill only; live unit4-build/spec/ untouched (C2 build running); "
                  "apply after C2 with kit change below, then C1 re-draft + gate",
        "design": "restore head rise: each map arrow tip rises to its speed height "
                  "(tip_z from v3 evaluated dump; tip XY stays hub+dir*length, the "
                  "size/history datum; arrow length grows hub->tip). Tray arrows "
                  "make G11 geometrically impossible for the houseboat card "
                  "(README.md). Card offsets CC-1/CC-2 clearance-searched on the "
                  "risen design (prove_g11.py): houseboat %s speedboat %s (XY only; "
                  "card z = speed height, never moved)." % (offsets["houseboat"], offsets["speedboat"]),
        "apply": {
            "set_arrows_item_field": "arrows.json map_arrows.items[id==select.id][field] = value; refuse if current != was",
            "replace_channel": "anim.json channels entry owner/path/index == select replaced by value; refuse if sha256 of current (sort_keys json) != was_sha256",
            "set_layout_loc_xy": "layout.json objects[select.object].loc = value; refuse if current != was",
            "promote": "back up live spec first (dated copy + sha list); hash-compare live spec against work/u4-c1-g11-fix/live-spec-sha-before.txt and refuse on drift (rerun make_fill.py on a fresh copy instead); after apply, census diff live vs spec-copy must show only the declared paths below",
        },
        "kit_changes_needed": [
            "kit/arrow_layer.py: map_arrows item field tip_z {keys [[frame,z]...]}: "
            "Vector root direction = normalize(tip-hub) with tip=(hub.xy+dir*length, "
            "tip_z(t)) (quaternion root, as tip arrows already carry in root_matrix); "
            "Length scale x and Head location x = draw-on fraction q(t) from existing "
            "keys (q = key/rest_tray) times (|tip-hub|-head_len); head cone axis along "
            "hub->tip. ANIM_ALLOWED/rest_pose/anim_problems updated to the risen rest "
            "pose; shaft tail stays at hub (G9 unchanged); leaders already ride Head.",
            "intended-differences.json: boat-head-lift row rewritten (seated tray -> "
            "tip at speed height, proof: tip z == tip_z keys +-0.01, tip XY == "
            "hub+dir*length, tail == hub every drawn frame).",
            "compare_gen_u4.py: Head/Shaft expected positions from risen plan, not tray.",
        ],
        "derived": derived,
        "entries": entries,
    }
    out = os.path.join(ROOT, "unit4-build/spec-g11-fill.json")
    json.dump(fill, open(out, "w"), indent=1)
    print("fill", out, "entries", len(entries))

    for name, data in (("arrows.json", arrows), ("anim.json", anim), ("layout.json", layout)):
        json.dump(data, open(os.path.join(spec_copy, name), "w"), indent=1)

    # census: spec-copy vs live spec, declared paths only
    def diff_paths(a, b, path=""):
        if type(a) is not type(b):
            yield path
        elif isinstance(a, dict):
            for k in sorted(set(a) | set(b)):
                yield from diff_paths(a.get(k), b.get(k), f"{path}.{k}" if path else k)
        elif isinstance(a, list):
            if len(a) != len(b):
                yield path + "[len]"
            for i, (x, y) in enumerate(zip(a, b)):
                yield from diff_paths(x, y, f"{path}[{i}]")
        elif a != b:
            yield path
    changed = []
    for name in sorted(os.listdir(spec_copy)):
        if not name.endswith(".json"):
            continue
        live = json.load(open(os.path.join(ROOT, "unit4-build/spec", name)))
        copy_ = json.load(open(os.path.join(spec_copy, name)))
        for p in diff_paths(live, copy_):
            changed.append(f"{name}:{p}")
    print("spec census changed paths", len(changed))
    for c in changed[:60]:
        print(" ", c)
    allowed = ("arrows.json:map_arrows.items", "anim.json:channels", "layout.json:objects.Word")
    bad = [c for c in changed if not c.startswith(allowed)]
    print("undeclared changed paths", bad)
    assert not bad
    json.dump(changed, open(os.path.join(HERE, "spec-census-diff.json"), "w"), indent=1)
    print("FILL OK")

if __name__ == "__main__":
    main()
