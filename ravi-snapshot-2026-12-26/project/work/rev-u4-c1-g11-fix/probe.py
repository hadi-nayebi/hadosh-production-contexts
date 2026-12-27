#!/usr/bin/env python3
"""REV-U4-C1-G11-FIX independent probe. Gate G11 via gate_u4_gen.check on
translated dump matrices; variants the builder proof did not judge:
 fitted tip_z (linear interp of fill keys) as head z;
 declared kit geometry (tip=(hub.xy+dir*length, tip_z), Head origin inset
 head_len along hub->tip, q from GEN head radius);
 corrected tip_z so Head origin z == fitted v3 head z.
Plus census/fit/parent/channel/live-sha checks. Read-only."""
import hashlib, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ("unit4-build", "kit", "unit3-build"):
    sys.path.insert(0, os.path.join(ROOT, p))
import gate_u4_gen as G
import arrow_seat as S
import arrow_layer as AL

NF = 680
SPEC = os.path.join(ROOT, "unit4-build/spec")
COPY = os.path.join(ROOT, "work/u4-c1-g11-fix/spec-copy")
cfg = G.config(COPY)
meta, mw, pres, col, ch = G.load_dump(os.path.join(ROOT, "unit4-build/dump-gen-c01"), "gen")
vmeta, vmw, vpres, vcol, vch = G.load_dump(os.path.join(ROOT, "unit4-build/dump-gen-c01"), "v3")
d, vd = G.Dump(meta, mw, pres, col, ch), G.Dump(vmeta, vmw, vpres, vcol, vch)
boats = cfg["boats"]
names = [n for n in meta["keys"] if n.startswith("Rim | ")
         and n.split(" | ", 1)[1] in boats and d.drawn(n)[:NF].any()]
bboxes = G.bboxes_from_blends(
    [os.path.join(ROOT, "unit4-build/Picture-04-GEN-c01.blend"),
     os.path.join(ROOT, "unit4-build/assets/u4_props.blend")], names)
fill = json.load(open(os.path.join(ROOT, "unit4-build/spec-g11-fill.json")))
offsets = {"houseboat": (0.0, -0.011), "speedboat": (0.211, -0.093)}
frames = np.arange(1, 1963, dtype=np.float64)

# --- fill census ---
from collections import Counter
print("entries", len(fill["entries"]), Counter(e["op"] for e in fill["entries"]),
      Counter(e["row"] for e in fill["entries"]))
tipz = {}
for e in fill["entries"]:
    if e["op"] == "set_arrows_item_field":
        assert e["field"] == "tip_z" and e["was"] is None
        tipz[e["select"]["id"]] = e["value"]
print("tip_z boats", sorted(tipz), "== cfg boats:", sorted(tipz) == sorted(boats))

# --- fit vs v3 evaluated head z, all frames ---
worst = []
for b in boats:
    z = np.asarray(vmw[:, vd.idx[f"Head | {b}"], 2, 3], dtype=np.float64)
    k = tipz[b]["keys"]
    pred = np.interp(frames, [x[0] for x in k], [x[1] for x in k])
    err = np.abs(pred - z)
    worst.append((float(err.max()), b, int(err.argmax()) + 1, len(k),
                  float(z[0]), float(z[612]), float(z.max())))
    assert abs(tipz[b]["fit_max_err_u"] - float(err.max())) < 2e-6, b
for w in sorted(worst, reverse=True)[:4]:
    print("fit max err %.6f %s @f%d keys %d z_f1 %.3f z_f613 %.3f z_max %.3f" % w)
print("fit all <=0.01:", all(w[0] <= 0.01 for w in worst))

# --- GEN tray heads, v3 vs GEN head XY, pin z ---
gz = {b: np.unique(np.round(mw[:NF, d.idx[f"Head | {b}"], 2, 3], 4)) for b in boats}
print("GEN head z unique C1 (all boats):", sorted({float(x) for v in gz.values() for x in v}))
for b in ("houseboat", "speedboat", "longship"):
    g = mw[612, d.idx[f"Head | {b}"], :2, 3]; v = vmw[612, vd.idx[f"Head | {b}"], :2, 3]
    print("f613 head XY GEN", b, np.round(g, 3), "v3", np.round(v, 3),
          "v3 z %.3f" % vmw[612, vd.idx[f"Head | {b}"], 2, 3])
for b in ("houseboat", "speedboat"):
    for src, mm, dd in (("GEN", mw, d), ("v3", vmw, vd)):
        pz = mm[:NF, dd.idx[f"Map pin | {b}"], 2, 3]
        print("pin z", src, b, "f1 %.3f f613 %.3f min %.3f max %.3f"
              % (pz[0], pz[612], pz.min(), pz.max()))

# --- card channels: XY only, parent chain, channel end frames ---
anim = json.load(open(os.path.join(SPEC, "anim.json")))
layout = json.load(open(os.path.join(SPEC, "layout.json")))
for b, off in offsets.items():
    for idx in (0, 1, 2):
        sel = [c for c in anim["channels"] if c["owner"] == f"Word | {b}"
               and c["path"] == "location" and c["index"] == idx]
        print("Word chan", b, idx, len(sel),
              "keys", len(sel[0]["keys"]) if sel else None,
              "last frame", max(k["co"][0] for k in sel[0]["keys"]) if sel else None)
    par = layout["objects"][f"Word | {b}"]["parent"]
    po = layout["objects"].get(par, {})
    print("Word parent", b, par, "loc", po.get("loc"), "scale", po.get("scale"),
          "rot", po.get("rot"), "parent-of-parent", po.get("parent"))
    print(" Rim/Glaze parents", layout["objects"][f"Rim | {b}"]["parent"],
          layout["objects"][f"Glaze | {b}"]["parent"])
# fill channel entries: only x/y, delta == offset on co/hl/hr, z untouched
for e in fill["entries"]:
    if e["op"] == "replace_channel":
        b = e["select"]["owner"].split(" | ")[1]; idx = e["select"]["index"]
        old = [c for c in anim["channels"] if c["owner"] == e["select"]["owner"]
               and c["path"] == "location" and c["index"] == idx][0]
        sha = hashlib.sha256(json.dumps(old, sort_keys=True).encode()).hexdigest()
        deltas = {round(k2[t][1] - k1[t][1], 9) for k1, k2 in zip(old["keys"], e["value"]["keys"])
                  for t in ("co", "hl", "hr")}
        xdel = {round(k2[t][0] - k1[t][0], 9) for k1, k2 in zip(old["keys"], e["value"]["keys"])
                for t in ("co", "hl", "hr")}
        print("fill chan", b, idx, "was_sha matches live:", sha == e["was_sha256"],
              "value deltas", deltas, "frame deltas", xdel, "offset", offsets[b][idx])
    if e["op"] == "set_layout_loc_xy":
        print("fill layout", e["select"]["object"], "was==live:",
              e["was"] == layout["objects"][e["select"]["object"]]["loc"],
              "delta", [round(e["value"][i] - e["was"][i], 9) for i in range(3)])

# spec channels end frames (C2/C3 static claim)
for pat in ("Word | ", "Head | ", "Map pin | "):
    ends = [max(k["co"][0] for k in c["keys"]) for c in anim["channels"]
            if c["owner"].startswith(pat) and c.get("keys")]
    print("anim channels", pat, "count", len(ends), "max last-key frame", max(ends) if ends else None)

# --- exact spec-copy census, classified by entry ---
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
for name in sorted(os.listdir(COPY)):
    if name.endswith(".json") and os.path.exists(os.path.join(SPEC, name)):
        live = json.load(open(os.path.join(SPEC, name)))
        cp = json.load(open(os.path.join(COPY, name)))
        changed += [f"{name}:{p}" for p in diff_paths(live, cp)]
import re
cls = Counter()
for c in changed:
    if re.fullmatch(r"arrows\.json:map_arrows\.items\[\d+\]\.tip_z(\..*)?", c): cls["arrows tip_z"] += 1
    elif re.fullmatch(r"anim\.json:channels\[\d+\]\.(fix|source)", c): cls["anim fix/source"] += 1
    elif re.fullmatch(r"anim\.json:channels\[\d+\]\.keys\[\d+\]\.(co|hl|hr)\[1\]", c): cls["anim key value"] += 1
    elif re.fullmatch(r"layout\.json:objects\.Word \| (houseboat|speedboat)\.loc\[\d\]", c): cls["layout loc"] += 1
    else: cls["OTHER " + c] += 1
print("spec-copy census total", len(changed), dict(cls))
chan_idx = sorted({int(re.search(r"channels\[(\d+)\]", c).group(1))
                   for c in changed if c.startswith("anim.json")})
print("anim channels touched", [(i, anim["channels"][i]["owner"], anim["channels"][i]["path"],
                                 anim["channels"][i]["index"]) for i in chan_idx])
item_idx = sorted({int(re.search(r"items\[(\d+)\]", c).group(1))
                   for c in changed if c.startswith("arrows.json")})
arrows = json.load(open(os.path.join(SPEC, "arrows.json")))
print("arrows items touched", [arrows["map_arrows"]["items"][i]["id"] for i in item_idx])

# live spec vs builder sha-before (drift since?)
before = {}
for line in open(os.path.join(ROOT, "work/u4-c1-g11-fix/live-spec-sha-before.txt")):
    h, p = line.split(); before[os.path.basename(p)] = h
drift = []
for name, h in sorted(before.items()):
    now = hashlib.sha256(open(os.path.join(SPEC, name), "rb").read()).hexdigest()
    if now != h: drift.append(name)
print("live spec drift vs sha-before:", drift)

# --- gate variants ---
def gate(label, head_pos, offs):
    mw2 = np.array(mw[:NF], dtype=np.float64)
    if head_pos is not None:
        for b, pos in head_pos.items():
            mw2[:, d.idx[f"Head | {b}"], :3, 3] = pos
    for b, off in offs.items():
        for nm in (f"Word | {b}", f"Rim | {b}", f"Glaze | {b}"):
            mw2[:, d.idx[nm], 0, 3] += off[0]
            mw2[:, d.idx[nm], 1, 3] += off[1]
    meta2 = dict(meta, frames=[1, NF],
                 shapes=dict(meta["shapes"], **{"pres.u8": [NF, len(meta["keys"])]}))
    rows, flags, g11 = G.check(meta2, mw2, pres[:NF], col[:NF], ch[:NF], cfg,
                               rng=(1, NF), bboxes=bboxes)
    row = [r for r in rows if r[0] == "G11"][0]
    print(label, "G11", "PASS" if row[1] else "FAIL",
          "failing", len(g11["failing"]), "flagged", len(g11["flagged"]))
    for f in g11["failing"][:14]:
        print("   ", f["card"], "vs", f["point"], f.get("settled"), f.get("moving"))
    for f in g11["flagged"][:6]:
        print("    flag", f)
    return row[1], g11

gen_pos = {b: np.array(mw[:NF, d.idx[f"Head | {b}"], :3, 3], dtype=np.float64) for b in boats}
exact_z = {b: np.asarray(vmw[:NF, vd.idx[f"Head | {b}"], 2, 3], dtype=np.float64) for b in boats}
fit_z = {}
for b in boats:
    k = tipz[b]["keys"]
    fit_z[b] = np.interp(np.arange(1, NF + 1), [x[0] for x in k], [x[1] for x in k])
def with_z(zmap):
    out = {}
    for b in boats:
        p = gen_pos[b].copy(); p[:, 2] = zmap[b]; out[b] = p
    return out

zero = {b: (0.0, 0.0) for b in offsets}
half = {b: (o[0] / 2, o[1] / 2) for b, o in offsets.items()}
gate("BASELINE", None, zero)
gate("DESIGN exact-v3-z + offsets", with_z(exact_z), offsets)
gate("DESIGN fitted-z as head z + offsets", with_z(fit_z), offsets)
gate("KNOWN-BAD rise-only", with_z(exact_z), zero)
gate("KNOWN-BAD offset-only tray", None, offsets)
gate("KNOWN-BAD half offset", with_z(exact_z), half)

# declared kit geometry
sets = json.load(open(os.path.join(SPEC, "sets.json")))
print("sets grid origin candidates:", json.dumps(sets)[:400])
bmap = {r["boat"]: r for r in json.load(open(os.path.join(SPEC, "boats_map.json")))["boats"]}
items = {i["id"]: i for i in arrows["map_arrows"]["items"]}
# hub: Vector root world pos at f613 GEN (tail at hub)
hubs = {b: mw[612, d.idx[f"Vector | {b}"], :3, 3] if f"Vector | {b}" in d.idx else None
        for b in boats}
print("Vector f613 pos sample", {b: (np.round(hubs[b], 4).tolist() if hubs[b] is not None else None)
                                 for b in ("houseboat", "speedboat")})
PLAN = {p["id"]: p for p in AL.plan_arrows(arrows, json.load(open(os.path.join(SPEC, "boats_map.json"))), [0.1, -0.58, 0.1442])}
def kit_pos(tip_z_map):
    out, diag = {}, {}
    for b in boats:
        hub = np.array(mw[:NF, d.idx[f"Vector | {b}"], :3, 3], dtype=np.float64)
        ang = math.radians(bmap[b]["angle_deg"]); length = items[b]["length"]
        hl = PLAN[b]["head_len"]
        dirxy = np.array([math.cos(ang), math.sin(ang)])
        tip = np.zeros((NF, 3))
        tip[:, 0] = hub[:, 0] + dirxy[0] * length
        tip[:, 1] = hub[:, 1] + dirxy[1] * length
        tip[:, 2] = tip_z_map[b]
        v = tip - hub; L = np.linalg.norm(v, axis=1)
        # q from GEN head radius along tray dir
        rel = gen_pos[b] - hub
        q = (rel[:, 0] * dirxy[0] + rel[:, 1] * dirxy[1]) / (length - hl)
        q = np.clip(q, 0.0, 1.5)
        pos = hub + (q * (L - hl))[:, None] * (v / L[:, None])
        out[b] = pos
        diag[b] = (hl, float(q[612]), float(pos[612, 2]), float(exact_z[b][612]),
                   float(np.linalg.norm(pos[612, :2] - gen_pos[b][612, :2])))
    return out, diag
kp, diag = kit_pos(fit_z)
for b in ("houseboat", "speedboat", "longship", "galleon"):
    print("kit-geom f613", b, "head_len %.4f q %.3f head_z %.3f v3_head_z %.3f headXY shift vs GEN %.4f u"
          % diag[b])
gate("DECLARED-KIT-GEOM fitted tip_z + offsets", kp, offsets)
# corrected tip_z: head origin z == fitted v3 head z (iterate)
corr = {}
for b in boats:
    hub_z = float(mw[612, d.idx[f"Vector | {b}"], 2, 3]); length = items[b]["length"]
    hl = PLAN[b]["head_len"]
    tz = fit_z[b].copy()
    for _ in range(8):
        L = np.sqrt(length ** 2 + (tz - hub_z) ** 2)
        tz = hub_z + (fit_z[b] - hub_z) * L / np.maximum(L - hl, 1e-9)
    corr[b] = tz
    print("corrected tip_z f613", b, "%.3f (fill %.3f)" % (tz[612], fit_z[b][612]))
kp2, diag2 = kit_pos(corr)
gate("KIT-GEOM corrected tip_z + offsets", kp2, offsets)
print("PROBE DONE")
