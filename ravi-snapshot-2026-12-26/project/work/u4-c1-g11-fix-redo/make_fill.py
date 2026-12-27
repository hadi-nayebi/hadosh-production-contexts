#!/usr/bin/env python3
"""U4-C1-G11-FIX-REDO2 fill builder (definition + schema exact; geometry unchanged). Writes unit4-build/spec-g11-fill.json
(fill only, live spec/ untouched) and applies it to spec-copy/ here, then
censuses spec-copy vs spec-basis/ (fresh live copy, sha in
live-spec-sha-before.txt): only the declared entries may differ, classified
exactly. Geometry: geometry.py head-origin datum (ONE geometry, proved)."""
import copy, hashlib, json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geometry as GEO
import gate_u4_gen as G

HERE = GEO.HERE
ROOT = GEO.ROOT


def main():
    offsets = {k: tuple(v) for k, v in json.load(open(os.path.join(HERE, "offsets.json"))).items()}
    spec_copy = os.path.join(HERE, "spec-copy")
    spec_basis = os.path.join(HERE, "spec-basis")
    arrows = json.load(open(os.path.join(spec_copy, "arrows.json")))
    anim = json.load(open(os.path.join(spec_copy, "anim.json")))
    layout = json.load(open(os.path.join(spec_copy, "layout.json")))
    cfg, _, items, bmap, plans = GEO.plan()
    vmeta, vmw, vpres, vcol, vch = G.load_dump(os.path.join(ROOT, "unit4-build/dump-gen-c01"), "v3")
    vd = G.Dump(vmeta, vmw, vpres, vcol, vch)

    assert all("head_z" not in i and "tip_z" not in i for i in arrows["map_arrows"]["items"]), \
        "spec-copy already filled; refresh spec-copy from spec-basis first"
    for name in ("arrows.json", "anim.json", "layout.json"):
        assert json.load(open(os.path.join(spec_copy, name))) == \
            json.load(open(os.path.join(spec_basis, name))), \
            "spec-copy %s != spec-basis; refresh spec-copy from spec-basis first" % name
    entries, derived = [], {}
    for item in arrows["map_arrows"]["items"]:
        b = item["id"]
        keys, err, z = GEO.head_z_keys(vmw, vd, b)
        assert err <= 0.011, (b, err)
        value = {"interpolation": "linear", "keys": keys}
        GEO.validate_head_z(value, (1, 1962), where="%s head_z" % b)
        entries.append({"row": "G11-RISE", "op": "set_arrows_item_field",
                        "target": "arrows.json", "select": {"id": b},
                        "field": "head_z", "was": item.get("head_z"), "value": value})
        derived[b] = {"head_z_keys": len(keys), "settled_head_z_f613": round(float(z[612]), 6),
                      "fit_tol_u": 0.01, "fit_max_err_u": round(err, 6),
                      "source": "unit4-build/dump-gen-c01 v3 Head | %s world z, f1-1962" % b,
                      "head_len": round(plans[b]["head_len"], 6),
                      "length": round(items[b]["length"], 6),
                      "z_f1": round(float(z[0]), 4), "z_max": round(float(z.max()), 4)}
        item["head_z"] = value
    print("head_z derived", json.dumps(derived))

    for boat, off in offsets.items():
        for index in (0, 1):
            if off[index] == 0.0:
                print(boat, "offset index", index, "zero: no channel entry")
                continue
            sel = [c for c in anim["channels"] if c["owner"] == f"Word | {boat}"
                   and c["path"] == "location" and c["index"] == index]
            assert len(sel) == 1, (boat, index, len(sel))
            old = sel[0]
            new = copy.deepcopy(old)
            for k in new["keys"]:
                k["co"][1] += off[index]
                k["hl"][1] += off[index]
                k["hr"][1] += off[index]
            new["source"] = "U4-C1-G11-FIX-REDO"
            new["fix"] = "U4-C1-G11-FIX-REDO CC-1/CC-2 card offset %s" % (off,)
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

    geometry = GEO.DEFINITION   # single source, embedded verbatim
    fill = {
        "job": "U4-C1-G11-FIX-REDO2",
        "redo_of": "U4-C1-G11-FIX-REDO",
        "method_source": "REV-U4-C1-G11-FIX-REDO",
        "basis": "fresh copy of live unit4-build/spec/ at redo start "
                 "(work/u4-c1-g11-fix-redo/spec-basis/, sha256 list "
                 "live-spec-sha-before.txt; live had drifted DOF/camera/decisions "
                 "since the first fill); 1962-frame build basis, C1 f1-680 judged, "
                 "head_z keys f1-1962",
        "status": "fill only; live unit4-build/spec/ untouched; apply with the kit "
                  "change below (U4-KIT-TIPZ repointed to this head_z geometry, "
                  "gated on REV-U4-C1-G11-FIX-REDO2), then C1 re-draft + gate",
        "design": "restore head rise on the head-origin datum + CC-1/CC-2 card "
                  "offsets clearance-searched on that exact geometry "
                  "(prove_g11.py): houseboat %s speedboat %s (XY only; card z = "
                  "speed height, never moved). The first fill's declared tilt "
                  "geometry (tip XY datum, tip_z = v3 head z) FAILs G11 5 pairs "
                  "and no constant houseboat offset within 0.60 u clears it "
                  "(smallest clearing constant offset 0.82 u); head-origin "
                  "geometry clears with the offsets above, worst settled/moving "
                  "in prove.log." % (offsets["houseboat"], offsets["speedboat"]),
        "geometry": geometry,
        "apply": {
            "set_arrows_item_field": "arrows.json map_arrows.items[id==select.id][field] = value; refuse if current != was",
            "replace_channel": "anim.json channels entry owner/path/index == select replaced by value; refuse if sha256 of current (sort_keys json) != was_sha256",
            "set_layout_loc_xy": "layout.json objects[select.object].loc = value; refuse if current != was",
            "promote": "back up live spec first (dated copy plus sha256 list of every "
                       "spec JSON); hash-compare live spec against "
                       "work/u4-c1-g11-fix-redo/live-spec-sha-before.txt and REFUSE "
                       "on any drift (rerun make_fill.py on a fresh copy instead of "
                       "promoting); after apply, verify by identity: live JSON diff "
                       "against work/u4-c1-g11-fix-redo/spec-copy/ must be zero "
                       "paths, plus the chunk dry run; a stale-but-buildable spec "
                       "passing a dry run is not verification",
        },
        "kit_changes_needed": [
            "kit/arrow_layer.py + kit/build_unit.py L4_anim: map_arrows item field "
            "head_z built EXACTLY as the geometry field above (geometry.DEFINITION, "
            "executable form geometry.validate_head_z / rig_channel_disposition / "
            "builder_keys in work/u4-c1-g11-fix-redo/geometry.py; proof check_rig.py): "
            "schema exact {interpolation: 'linear', keys [[int frame, z]...]} covering "
            "the builder span render.frame_start..frame_end, every other subkey/frame "
            "shape refused by name; plan_arrows strips head_z before plan_arrow/"
            "spec_problems (plan['spec'] without it, plan['head_z'] validated keys), "
            "plan_layer passes anim channels+static and render span (head_z without "
            "them refused by name). Channel disposition: Head location[0] q source "
            "READ-NOT-KEYED + Length scale[0] evaluated-equal cross-check, both "
            "INPUT-ONLY (stay in anim.json, anim_problems exempts exactly them from "
            "double-keying/rest and applies the q rules, plan input_only_anim, "
            "L4_anim skips exactly them, builder writes replacement Length/Head x); "
            "Vector scale = s_root source and Head scale = head_scale source, keyed "
            "as-is by L4_anim, absent index = 1, uniform finite > 0 every integer "
            "frame else refused; every other rig anim channel refused by name. "
            "Builder: root at hub rotation_mode QUATERNION, _aim_quat(u) roll/up "
            "(+Z ref |u.z|<0.9 else +Y, Y=normalize(up x u), Z=u x Y), sign "
            "continuity, LINEAR quat components normalised + Length/Head x = "
            "|H-hub|/s_root, seed+midpoint adaptive subdivision to built Head "
            "within 5e-5 u of H(t) every integer frame in span, CONSTANT "
            "extrapolation; rest pose = span-end state; tray-seat gate N/A to "
            "head_z (axis_z = H(span end).z); shaft tail at hub (G9 unchanged); "
            "leaders ride Head with the pinned roll; frozen Units 1-3 / items "
            "without head_z byte-identical. Kit tests land the check_rig.py "
            "hostile shapes (extra subkey, float frame, non-linear, uncovered "
            "span, missing q source, Length!=Head, rotation_euler anim, "
            "non-uniform/zero scale) in kit/test_arrow_layer.py.",
            "intended-differences.json: boat-head-lift row rewritten (Head origin "
            "at XY inset datum + head_z(t) linear keys, proof: built Head origin "
            "within 5e-5 u of H(t), tail == hub every drawn frame).",
            "compare_gen_u4.py: Head/Shaft expected positions from H(t) formula, "
            "not tray and not tilt tip datum.",
        ],
        "derived": derived,
        "entries": entries,
    }
    out = os.path.join(ROOT, "unit4-build/spec-g11-fill.json")
    json.dump(fill, open(out, "w"), indent=1)
    print("fill", out, "entries", len(entries))

    for name, data in (("arrows.json", arrows), ("anim.json", anim), ("layout.json", layout)):
        json.dump(data, open(os.path.join(spec_copy, name), "w"), indent=1)

    # exact census: spec-copy vs spec-basis, classified by declared entry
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
    for name in sorted(os.listdir(spec_basis)):
        if not name.endswith(".json"):
            continue
        basis = json.load(open(os.path.join(spec_basis, name)))
        copy_ = json.load(open(os.path.join(spec_copy, name)))
        changed += [f"{name}:{p}" for p in diff_paths(basis, copy_)]
    from collections import Counter
    cls = Counter()
    for c in changed:
        if re.fullmatch(r"arrows\.json:map_arrows\.items\[\d+\]\.head_z(\..*)?", c):
            cls["arrows head_z"] += 1
        elif re.fullmatch(r"anim\.json:channels\[\d+\]\.(fix|source)", c):
            cls["anim fix/source"] += 1
        elif re.fullmatch(r"anim\.json:channels\[\d+\]\.keys\[\d+\]\.(co|hl|hr)\[1\]", c):
            cls["anim key value"] += 1
        elif re.fullmatch(r"layout\.json:objects\.Word \| (houseboat|speedboat)\.loc\[\d\]", c):
            cls["layout loc"] += 1
        else:
            cls["OTHER " + c] += 1
    print("spec census changed paths", len(changed), dict(cls))
    chan_idx = sorted({int(re.search(r"channels\[(\d+)\]", c).group(1))
                       for c in changed if c.startswith("anim.json")})
    basis_anim = json.load(open(os.path.join(spec_basis, "anim.json")))
    print("anim channels touched", [(i, basis_anim["channels"][i]["owner"],
                                     basis_anim["channels"][i]["path"],
                                     basis_anim["channels"][i]["index"]) for i in chan_idx])
    item_idx = sorted({int(re.search(r"items\[(\d+)\]", c).group(1))
                       for c in changed if c.startswith("arrows.json")})
    basis_arrows = json.load(open(os.path.join(spec_basis, "arrows.json")))
    print("arrows items touched", [basis_arrows["map_arrows"]["items"][i]["id"] for i in item_idx])
    other = [c for c in changed if cls.get("OTHER " + c)]
    print("undeclared changed paths", other)
    assert not other
    assert cls["arrows head_z"] == 13, cls
    json.dump(changed, open(os.path.join(HERE, "spec-census-diff.json"), "w"), indent=1)

    # live drift since basis (information; promote rule refuses on drift)
    before = {}
    for line in open(os.path.join(HERE, "live-spec-sha-before.txt")):
        h, p = line.split()
        before[os.path.basename(p)] = h
    drift = [name for name, h in sorted(before.items())
             if hashlib.sha256(open(os.path.join(ROOT, "unit4-build/spec", name), "rb").read()).hexdigest() != h]
    print("live spec drift vs basis:", drift)
    print("FILL OK entries", len(entries))


if __name__ == "__main__":
    main()
