#!/usr/bin/env python3
"""Reviewer census + plants for U4-DASHED-LINE-AUDIT (read-only)."""
import csv, json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.expanduser(
    "~/workspace/projects/section-zero-blender/work/u4-dashed-line-audit"))
import audit as A

PROJ = A.PROJ
meta, mw, pres, ch = A.load_dump(os.path.join(PROJ, "unit4-build/dump"), "v3")
keys, types = meta["keys"], meta["types"]
geom = json.load(open(os.path.join(PROJ, "unit4-build/dump/geom-v3.json")))["meshes"]
rows = list(csv.DictReader(open(os.path.join(
    PROJ, "work/u4-dashed-line-audit/lines.csv"))))
by = {r["object"]: r for r in rows}
print("csv rows", len(rows), "keys", len(keys),
      "keyset equal", set(by) == set(keys))

# spelling census: broad-token keys outside anchored patterns
outside = [k for k in keys if A.BROAD.search(k)
           and not any(p.match(k) for _, p in A.PATTERNS)]
print("broad-token count_outside", len(outside), outside[:10])
# line-ish tokens the broad set does not carry
TOK = re.compile(r"axis|axes|grid|spindle|principal|ring|tick|rail|"
                 r"\bline\b|highlight|filament|thread", re.I)
sus = [(k, by[k]["class"], by[k]["verdict"]) for k in keys
       if TOK.search(k) and by[k]["class"] in ("other", "near-miss-line-like")]
print("line-token in other/near-miss", len(sus))
for s in sus:
    print("  ", s)

# unseen-spelling plants through classify()+judge together
plants = [
    ("B037 | Parallel to speed", "MESH", [0.01, 4.0, 0]),
    ("Parallel to size", "MESH", [0.01, 4.0, 0]),
    ("Leader threads | canoe", "MESH", [0.01, 0.01, 0.3]),
    ("B039 | Drop speed-boat", "MESH", [0.01, 0.01, 0.04]),
    ("B037 | Parallel  to size", "MESH", [0.01, 4.0, 0]),
    ("Size divisions", "MESH", [0.01, 4.0, 0]),
    ("Major axes", "MESH", [0.01, 4.0, 0]),
    ("Grid line | size", "MESH", [0.01, 4.0, 0]),
    ("Spindle | inlay#2", "MESH", [0.01, 4.0, 0]),
    ("Principal measure#2", "MESH", [0.01, 4.0, 0]),
    ("B039 | Drop canoe#2", "MESH", [0.01, 0.01, 0.04]),
    ("Filament | trireme.001", "MESH", [0.01, 0.01, 0.3]),
    ("drop_warm_core", "MESH", [0.01, 0.01, 0.3]),
]
for name, typ, dims in plants:
    print("plant %-28s -> %s" % (name, A.classify(name, typ, dims)))

# non-finite judge plants
print("judge_width NaN plant:", A.judge_width(np.array([2.0, np.nan])))
print("judge_width inf plant:", A.judge_width(np.array([np.inf])))
print("judge_dash NaN plant:",
      A.judge_dash(np.array([12.0, 12.0, np.nan]), np.array([12.0, 12.0])))

# live nonfinite among judged objects' matrices
cam_inv, fpx = A.camera(meta, mw, ch)
dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
bevel = {o["name"]: o["data"]["bevel_depth"]
         for o in dump["objects"] if o["type"] == "CURVE"}
nonfinite = 0
rest_thin = []
for i, k in enumerate(keys):
    r = by[k]
    if r["class"] not in ("grid-line", "leader-thread", "named-line",
                          "drop-dash", "curve-stroke") or not r["verdict"]:
        continue
    m = np.asarray(mw[:, i], dtype=np.float64)
    drawn = np.asarray(pres[:, i]) > 0
    if drawn.any() and not np.isfinite(m[drawn]).all():
        nonfinite += 1
    # settled-band hole: PASS objects thin on many drawn front frames
    # below the 90% scale band (resting below max, not entrance)
    if r["verdict"] != "PASS":
        continue
    if r["class"] == "curve-stroke":
        cross, axis = 2 * bevel.get(re.sub(r"#\d+$", "", k), 0.0), None
        if cross <= 0:
            continue
    else:
        dims = geom[k]["evaluated"]["dims"]
        axis = int(np.argsort(dims)[1]); cross = dims[axis]
    dr, front, settled, w, depth = A.widths(meta, mw, pres, cam_inv, fpx,
                                            i, cross, axis)
    norms = np.linalg.norm(m[:, :, :3], axis=1)
    scale = norms.mean(axis=1) if axis is None else norms[:, axis]
    smax = scale[dr].max() if dr.any() else 0
    band = front & (scale >= 0.5 * smax) & (scale < 0.9 * smax)
    thin_band = int((band & (w < A.FLOOR_PX)).sum())
    if thin_band >= 30:
        rest_thin.append((k, thin_band, int(band.sum()),
                          round(float(np.nanmin(w[band])), 2)))
print("judged live nonfinite matrices", nonfinite)
print("PASS objects thin >=30f in 50-90% scale band", len(rest_thin))
for t in rest_thin[:15]:
    print("  ", t)

# boundary PASS rows near floor
near = sorted((float(r["settled_min_px"]), r["object"], r["class"])
              for r in rows if r["verdict"] == "PASS"
              and r["settled_min_px"] != "")[:8]
print("lowest settled-min PASS:", near)

# drop-dash at full scale only (norm >= 99% max): ratio artefact check
groups = {}
for i, k in enumerate(keys):
    if by[k]["class"] == "drop-dash":
        boat = re.match(r"^B039 \| Drop (\w+)", k, re.I).group(1).lower()
        groups.setdefault(boat, []).append(i)
for boat, idxs in sorted(groups.items()):
    dash_all = []
    seg_max = {}
    for i in idxs:
        m = np.asarray(mw[:, i], dtype=np.float64)
        ax0 = int(np.argmax(geom[keys[i]]["evaluated"]["dims"]))
        seg_max[i] = np.linalg.norm(m[:, :, :3], axis=1)[:, ax0].max()
    for f in range(len(pres)):
        dash = []
        for i in idxs:
            m = np.asarray(mw[f, i], dtype=np.float64)
            norms = np.linalg.norm(m[:, :3], axis=0)
            ax0 = int(np.argmax(geom[keys[i]]["evaluated"]["dims"]))
            if pres[f, i] == 0 or norms[ax0] < 0.99 * seg_max[i]:
                continue
            dims = geom[keys[i]]["evaluated"]["dims"]
            half = m[:, ax0] * (dims[ax0] / 2)
            pa, _ = A.project(cam_inv[f:f+1], fpx[f:f+1],
                              (m[:, 3] - half)[None, :])
            pb, _ = A.project(cam_inv[f:f+1], fpx[f:f+1],
                              (m[:, 3] + half)[None, :])
            dash.append(float(np.linalg.norm(pa - pb)))
        if len(dash) >= 2:
            dash_all.append(float(np.median(dash)))
    if dash_all:
        print("drop full-scale %-10s frames %d dash %.2f..%.2f ratio %.3f"
              % (boat, len(dash_all), min(dash_all), max(dash_all),
                 max(dash_all) / min(dash_all)))
