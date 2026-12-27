#!/usr/bin/env python3
"""Rig-definition proof (U4-C1-G11-FIX-REDO2 must-fix 1): the declared head_z
rig, simulated exactly as geometry.DEFINITION states, on the filled spec-copy
+ basis anim. Schema exact, channel disposition census, q from Head location[0]
vs GEN radial q, builder LINEAR quat/x keys (sign continuity, _aim_quat roll)
built Head origin within 5e-5 u of H(t) every integer frame f1-1962, leader
roll pinned, hostile shapes refused by name. Run AFTER make_fill."""
import copy, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geometry as GEO
import arrow_layer as AL

cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, bboxes = GEO.load()
_, arrows, items, bmap, plans = GEO.plan()
render = json.load(open(os.path.join(GEO.SPEC_BASIS, "render.json")))
span = (render["frame_start"], render["frame_end"])
print("builder span", span)
assert span == (1, 1962), span
filled = json.load(open(os.path.join(GEO.SPEC_COPY, "arrows.json")))
fill = json.load(open(os.path.join(GEO.ROOT, "unit4-build/spec-g11-fill.json")))
assert fill["geometry"] == GEO.DEFINITION, "fill geometry != geometry.DEFINITION (single source)"
print("fill geometry == geometry.DEFINITION verbatim")
anim = json.load(open(os.path.join(GEO.SPEC_BASIS, "anim.json")))
channels = anim["channels"] + anim.get("static", [])
hub = np.array(cfg["hub"], dtype=np.float64)
frames = np.arange(span[0], span[1] + 1)

# q from GEN dump (C1) for cross-check against q-source channel evaluation
qinfo = GEO.q_of(mw, d, cfg, items, bmap, plans)
worst = (0.0, None)
for item in filled["map_arrows"]["items"]:
    b = item["id"]
    keys = GEO.validate_head_z(item["head_z"], span, where="%s head_z" % b)
    assert set(item["head_z"]) == {"interpolation", "keys"}
    assert all(isinstance(k[0], int) for k in item["head_z"]["keys"])
    disp = GEO.rig_channel_disposition(channels, b, span)
    assert disp["census"] == {"rig_channels": 5, "input_only": 2, "scale_sources": 1, "static_rest": 2}, disp["census"]
    assert disp["s_root"](613) == 1.0 and disp["head_scale"](613) == 1.0
    denom = items[b]["length"] - plans[b]["head_len"]
    assert denom > 0, b
    q = np.array([disp["s_root"](int(f)) * AL._eval_tip_curve(disp["q_curve"], int(f)) / denom
                  for f in frames])
    q_gen = qinfo[b][0]
    q_diff = float(np.abs(q[:GEO.NF] - q_gen).max())
    assert q_diff < 1e-6, (b, q_diff)
    assert float(np.abs(q[625:] - 1.0).max()) < 1e-7, (b, float(np.abs(q[625:] - 1.0).max()))
    hz = GEO.interp_keys(keys, frames.astype(np.float64))
    ang = math.radians(bmap[b]["angle_deg"])
    pos = np.column_stack([hub[0] + math.cos(ang) * q * denom,
                           hub[1] + math.sin(ang) * q * denom, hz])
    seed = [k[0] for k in keys] + [int(round(k[0])) for k in disp["q_curve"]]
    bkeys, max_err, worst_f = GEO.builder_keys(
        hub, lambda f, pos=pos: pos[f - span[0]], disp["s_root"], span, seed)
    assert max_err <= GEO.TOL_BUILT, (b, max_err, worst_f)
    # sign continuity + LINEAR key frames integral, span ends keyed
    assert bkeys[0][0] == span[0] and bkeys[-1][0] == span[1]
    assert all(sum(a[1][i] * c[1][i] for i in range(4)) >= 0
               for a, c in zip(bkeys, bkeys[1:])), b
    print("rig", b, "head_z keys", len(keys), "q vs GEN max diff %.3g" % q_diff,
          "pair max err %.3g" % disp["pair_max_err"],
          "builder keys", len(bkeys), "built Head max err %.3g u at f%d" % (max_err, worst_f))
    if max_err > worst[0]:
        worst = (max_err, b)
print("rig census per boat: rig_channels 5 input_only 2 scale_sources 1 static_rest 2 "
      "(s_root absent = 1, head_scale static x = 1)")
print("built Head max err overall %.3g u (%s) tol %.3g" % (worst[0], worst[1], GEO.TOL_BUILT))

# leader roll pinned: Head-local leader starts under _aim_quat at f613 vs 90-degree roll
leaders = json.load(open(os.path.join(GEO.SPEC_BASIS, "leaders.json")))
for it in leaders["items"]:
    frm = it["from"]
    if not frm["obj"].startswith("Head | "):
        continue
    b = frm["obj"].split(" | ", 1)[1]
    keys = GEO.validate_head_z(
        [i for i in filled["map_arrows"]["items"] if i["id"] == b][0]["head_z"], span)
    hz613 = float(GEO.interp_keys(keys, np.array([613.0]))[0])
    ang = math.radians(bmap[b]["angle_deg"])
    r = items[b]["length"] - plans[b]["head_len"]          # q(613) = 1
    H = np.array([hub[0] + math.cos(ang) * r, hub[1] + math.sin(ang) * r, hz613])
    u = (H - hub) / np.linalg.norm(H - hub)
    q = AL._aim_quat(tuple(u))
    # R(q) columns from local axes
    def rot(q, v):
        w, x, y, z = q
        return np.array([
            (1 - 2 * (y * y + z * z)) * v[0] + 2 * (x * y - w * z) * v[1] + 2 * (x * z + w * y) * v[2],
            2 * (x * y + w * z) * v[0] + (1 - 2 * (x * x + z * z)) * v[1] + 2 * (y * z - w * x) * v[2],
            2 * (x * z - w * y) * v[0] + 2 * (y * z + w * x) * v[1] + (1 - 2 * (x * x + y * y)) * v[2]])
    off = np.asarray(frm["local"], dtype=np.float64)
    start = H + rot(q, off)
    # 90-degree roll about u: rotate offset's perpendicular part
    perp = rot(q, off) - u * float(u @ rot(q, off))
    rolled = H + u * float(u @ rot(q, off)) + np.cross(u, perp)
    print("leader roll", it["id"], "start f613", np.round(start, 6),
          "90deg roll would move %.4f u" % float(np.linalg.norm(rolled - start)))

# hostile shapes: refused by name
good = [i for i in filled["map_arrows"]["items"] if i["id"] == "houseboat"][0]["head_z"]
def refuse(label, fn):
    try:
        fn()
    except ValueError as e:
        print("KNOWN-BAD refused by name:", label, "-", str(e)[:110])
        return
    raise AssertionError("hostile shape accepted: " + label)

v = copy.deepcopy(good); v["source"] = "x"
refuse("head_z extra subkey source", lambda: GEO.validate_head_z(v, span))
v = copy.deepcopy(good); v["keys"][0][0] = 1.0
refuse("head_z float frame", lambda: GEO.validate_head_z(v, span))
v = copy.deepcopy(good); v["interpolation"] = "bezier"
refuse("head_z non-linear", lambda: GEO.validate_head_z(v, span))
v = copy.deepcopy(good); v["keys"] = v["keys"][:-1]
refuse("head_z uncovered span", lambda: GEO.validate_head_z(v, span))
v = copy.deepcopy(good); v["keys"][1][0] = v["keys"][0][0]
refuse("head_z duplicate frame", lambda: GEO.validate_head_z(v, span))
refuse("missing q source", lambda: GEO.rig_channel_disposition(
    [c for c in channels if not (c["owner"] == "Head | houseboat" and c["path"] == "location")],
    "houseboat", span))
bad = copy.deepcopy(channels)
for c in bad:
    if c["owner"] == "Length | houseboat":
        c["keys"][5]["co"][1] += 0.01
refuse("Length != Head evaluated", lambda: GEO.rig_channel_disposition(bad, "houseboat", span))
bad = channels + [{"owner": "Vector | houseboat", "path": "rotation_euler", "index": 2,
                   "keys": [{"co": [1.0, 0.0], "ipo": "LINEAR"}]}]
refuse("root rotation_euler anim", lambda: GEO.rig_channel_disposition(bad, "houseboat", span))
bad = channels + [{"owner": "Vector | houseboat", "path": "scale", "index": 0,
                   "keys": [{"co": [1.0, 0.5], "ipo": "LINEAR"}, {"co": [10.0, 1.0], "ipo": "LINEAR"}]}]
refuse("non-uniform root scale", lambda: GEO.rig_channel_disposition(bad, "houseboat", span))
bad = [c for c in channels if not (c["owner"] == "Head | houseboat" and c["path"] == "scale")] + \
      [{"owner": "Head | houseboat", "path": "scale", "index": idx,
        "keys": [{"co": [1.0, 0.0], "ipo": "LINEAR"}]} for idx in (0, 1, 2)]
refuse("zero head_scale", lambda: GEO.rig_channel_disposition(bad, "houseboat", span))
bad = channels + [{"owner": "Head | houseboat", "path": "location", "index": 1,
                   "keys": [{"co": [1.0, 0.0], "ipo": "LINEAR"}]}]
refuse("duplicate/keyed Head location[1]", lambda: GEO.rig_channel_disposition(bad, "houseboat", span))
print("RIG OK")
