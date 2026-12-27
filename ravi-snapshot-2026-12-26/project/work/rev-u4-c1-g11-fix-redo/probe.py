#!/usr/bin/env python3
"""REV-U4-C1-G11-FIX-REDO independent probe. Builds H(t) from the FILL's own
head_z keys + q from spec anim HeadLocX (not geometry.py's refit), judges with
gate_u4_gen.check; exact census; rig-keying simulation; tilt search."""
import hashlib, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REDO = os.path.join(ROOT, "work/u4-c1-g11-fix-redo")
for p in ("unit4-build", "kit", "unit3-build", "work/u4-c1-g11-fix"):
    sys.path.insert(0, os.path.join(ROOT, p))
import gate_u4_gen as G
import arrow_layer as AL
import prove_g11 as P
sys.path.insert(0, os.path.join(ROOT, "work/u4-c1-g11-fix-redo"))
import geometry as GEO

NF = 680
GEO.SPEC_COPY = os.path.join(REDO, "spec-basis")  # spec-copy now carries head_z; kit refuses it (see prove-rerun.log)
cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, bboxes = GEO.load()
_, arrows, items, bmap, plans = GEO.plan()
fill = json.load(open(os.path.join(ROOT, "unit4-build/spec-g11-fill.json")))
print("fill entries", len(fill["entries"]),
      [(e["op"], e["select"]) for e in fill["entries"] if e["op"] != "set_arrows_item_field"])
hz_fill = {e["select"]["id"]: e["value"] for e in fill["entries"] if e.get("field") == "head_z"}
print("head_z entries", len(hz_fill), "value subkeys", sorted(next(iter(hz_fill.values()))))
print("head_z key frame types", {type(k[0]).__name__ for v in hz_fill.values() for k in v["keys"]},
      "frames integral", all(float(k[0]).is_integer() for v in hz_fill.values() for k in v["keys"]),
      "strictly inc", all(all(b[0] > a[0] for a, b in zip(v["keys"], v["keys"][1:])) for v in hz_fill.values()),
      "interp", {v["interpolation"] for v in hz_fill.values()})

# --- q from spec anim (the definition's source), evaluated LINEAR, constant outside
anim = json.load(open(os.path.join(REDO, "spec-copy/anim.json")))
def chan(owner, path, idx):
    sel = [c for c in anim["channels"] if c["owner"] == owner and c["path"] == path and c["index"] == idx]
    return sel[0] if sel else None
def eval_chan(c, frames):
    ks = sorted(c["keys"], key=lambda k: k["co"][0])
    assert all(k.get("ipo") == "LINEAR" for k in ks), (c["owner"], {k.get("ipo") for k in ks})
    return np.interp(frames, [k["co"][0] for k in ks], [k["co"][1] for k in ks])
frames = np.arange(1, NF + 1, dtype=float)
q_anim, head_z = {}, {}
for b in cfg["boats"]:
    c = chan(f"Head | {b}", "location", 0)
    q_anim[b] = eval_chan(c, frames) / (items[b]["length"] - plans[b]["head_len"])
    head_z[b] = np.interp(frames, [k[0] for k in hz_fill[b]["keys"]], [k[1] for k in hz_fill[b]["keys"]])
    # fit vs v3 evaluated
    z = np.asarray(vmw[:1962, vd.idx[f"Head | {b}"], 2, 3], dtype=float)
    pred = np.interp(np.arange(1, 1963, dtype=float), [k[0] for k in hz_fill[b]["keys"]],
                     [k[1] for k in hz_fill[b]["keys"]])
    assert abs(np.abs(pred - z).max() - hz_fill[b]["fit_max_err_u"]) < 2e-6, b
print("fill head_z fit_max_err_u exact for 13 boats; max", max(v["fit_max_err_u"] for v in hz_fill.values()))
# q_anim vs GEN radial q (proof's q)
qinfo = GEO.q_of(mw, d, cfg, items, bmap, plans)
dq = max(float(np.abs(q_anim[b] - qinfo[b][0]).max()) for b in cfg["boats"])
print("q from anim HeadLocX vs GEN radial q: max diff %.3e" % dq)
# root/head scale + rotation channels census (s_root/head_scale sources)
for pat in ("Vector | ", "Head | ", "Length | ", "Arrowhead | "):
    cs = [(c["owner"], c["path"], c["index"]) for c in anim["channels"] if c["owner"].startswith(pat)]
    from collections import Counter
    print("anim census", pat, dict(Counter((p, i) for _, p, i in cs)), "n", len(cs))
# Length vs Head x equality on integer frames f1-1962
f1962 = np.arange(1, 1963, dtype=float)
for b in cfg["boats"]:
    hc = chan(f"Head | {b}", "location", 0)
    lc = chan(f"Length | {b}", "scale", 0)
    # Length has 2 BEZIER keys same value at 898/937; evaluate linear approx for equality check
    ks = sorted(lc["keys"], key=lambda k: k["co"][0])
    lv = np.interp(f1962, [k["co"][0] for k in ks], [k["co"][1] for k in ks])
    hv = np.interp(f1962, [k["co"][0] for k in sorted(hc["keys"], key=lambda k: k["co"][0])],
                   [k["co"][1] for k in sorted(hc["keys"], key=lambda k: k["co"][0])])
    assert np.abs(lv - hv).max() < 1e-9, b
print("Length scale x == Head location x on f1-1962 all boats (linear eval; Length BEZIER keys same value)")
print("q f681-1962 == 1 all boats:", all(
    abs(np.interp(f1962[680:], [k["co"][0] for k in sorted(chan(f'Head | {b}', 'location', 0)["keys"], key=lambda k: k["co"][0])],
                  [k["co"][1] for k in sorted(chan(f'Head | {b}', 'location', 0)["keys"], key=lambda k: k["co"][0])])
        / (items[b]["length"] - plans[b]["head_len"]) - 1).max() < 1e-9 for b in cfg["boats"]))

pos = GEO.head_pos(cfg, items, bmap, plans, q_anim, head_z)
offsets = {"houseboat": (0.0, -0.011), "speedboat": (0.211, -0.093)}

def gate(label, head_positions, offs):
    mw2 = np.array(mw[:NF], dtype=float)
    if head_positions is not None:
        for b, p in head_positions.items():
            mw2[:, d.idx[f"Head | {b}"], :3, 3] = p
    for boat, off in offs.items():
        for name in (f"Word | {boat}", f"Rim | {boat}", f"Glaze | {boat}"):
            if name in d.idx:
                mw2[:, d.idx[name], 0, 3] += off[0]
                mw2[:, d.idx[name], 1, 3] += off[1]
    meta2 = dict(meta, frames=[1, NF], shapes=dict(meta["shapes"], **{"pres.u8": [NF, len(meta["keys"])]}))
    rows, flags, g11 = G.check(meta2, mw2, pres[:NF], col[:NF], ch[:NF], cfg, rng=(1, NF), bboxes=bboxes)
    row = [r for r in rows if r[0] == "G11"][0]
    print(label, "G11", "PASS" if row[1] else "FAIL", "failing", len(g11["failing"]), "flagged", len(g11["flagged"]))
    for f in g11["failing"]:
        print("   ", f["card"], "vs", f["point"], f.get("settled"), f.get("moving"))
    return row[1], g11

zero = {b: (0.0, 0.0) for b in offsets}
half = {b: (o[0] / 2, o[1] / 2) for b, o in offsets.items()}
ok, g = gate("BASELINE", None, zero); assert not ok and len(g["failing"]) == 12 and len(g["flagged"]) == 1
ok, g = gate("DESIGN-from-fill", pos, offsets); assert ok and not g["failing"] and not g["flagged"]
tilt = GEO.tilt_pos(cfg, items, bmap, plans, q_anim, head_z)
for label, hp, offs, n in (("KB rise-only", pos, zero, 5), ("KB offset-only-tray", None, offsets, 8),
                           ("KB half-offset", pos, half, 2), ("KB old-declared-tilt", tilt, offsets, 5)):
    ok, g = gate(label, hp, offs); assert not ok and len(g["failing"]) == n, (label, len(g["failing"]))

# --- exact census spec-basis vs spec-copy, tied to declared entries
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
basis_dir, copy_dir = os.path.join(REDO, "spec-basis"), os.path.join(REDO, "spec-copy")
changed = []
for name in sorted(os.listdir(basis_dir)):
    if name.endswith(".json"):
        changed += [f"{name}:{p}" for p in diff_paths(json.load(open(os.path.join(basis_dir, name))),
                                                      json.load(open(os.path.join(copy_dir, name))))]
print("census changed paths", len(changed))
# declared: 13 head_z subtrees; 3 Word channels (houseboat y, speedboat x/y) key co/hl/hr[1]+fix/source; layout loc xy
basis_anim = json.load(open(os.path.join(basis_dir, "anim.json")))
declared_chan = {}
for e in fill["entries"]:
    if e["op"] == "replace_channel":
        idx = [i for i, c in enumerate(basis_anim["channels"])
               if (c["owner"], c["path"], c["index"]) == (e["select"]["owner"], e["select"]["path"], e["select"]["index"])]
        assert len(idx) == 1
        declared_chan[idx[0]] = e
        old = basis_anim["channels"][idx[0]]
        assert hashlib.sha256(json.dumps(old, sort_keys=True).encode()).hexdigest() == e["was_sha256"]
print("replace_channel was_sha256 exact, channels", sorted(declared_chan))
basis_arrows = json.load(open(os.path.join(basis_dir, "arrows.json")))
item_idx = {i: it["id"] for i, it in enumerate(basis_arrows["map_arrows"]["items"])}
outside = []
for c in changed:
    if c.startswith("arrows.json:map_arrows.items[") and c.endswith("].head_z"):
        i = int(c.split("[")[1].split("]")[0]); assert item_idx[i] in hz_fill
    elif c.startswith("anim.json:channels["):
        i = int(c.split("[")[1].split("]")[0])
        if i not in declared_chan:
            outside.append(c)
    elif c in ("layout.json:objects.Word | houseboat.loc[1]",
               "layout.json:objects.Word | speedboat.loc[0]",
               "layout.json:objects.Word | speedboat.loc[1]"):
        pass
    else:
        outside.append(c)
print("census count_outside declared entries", len(outside), outside[:5])
# unseen plant: classifier must flag a tip_z path / wrong channel
plant = ["arrows.json:map_arrows.items[0].tip_z", "anim.json:channels[0].keys[0].co[1]"]
def is_declared(c):
    if c.startswith("arrows.json:map_arrows.items[") and c.endswith("].head_z"):
        return True
    if c.startswith("anim.json:channels["):
        return int(c.split("[")[1].split("]")[0]) in declared_chan
    return c in ("layout.json:objects.Word | houseboat.loc[1]",
                 "layout.json:objects.Word | speedboat.loc[0]",
                 "layout.json:objects.Word | speedboat.loc[1]")
print("unseen plant flagged:", [c for c in plant if not is_declared(c)])
# card channel deltas == offsets, z untouched
for i, e in declared_chan.items():
    old, new = basis_anim["channels"][i], e["value"]
    off = offsets[e["select"]["owner"].split(" | ")[1]][e["select"]["index"]]
    assert all(abs((nk["co"][1] - ok_["co"][1]) - off) < 1e-12 and nk["co"][0] == ok_["co"][0]
               for nk, ok_ in zip(new["keys"], old["keys"]))
print("card channel deltas exact offsets, frames unchanged; no Word z channel entry:",
      not any(e["op"] == "replace_channel" and e["select"]["index"] == 2 for e in fill["entries"]))
# live drift now vs sha-before
before = {}
for line in open(os.path.join(REDO, "live-spec-sha-before.txt")):
    h, p = line.split(); before[os.path.basename(p)] = h
drift = [n for n, h in sorted(before.items())
         if hashlib.sha256(open(os.path.join(ROOT, "unit4-build/spec", n), "rb").read()).hexdigest() != h]
print("live spec drift vs basis NOW:", drift)
print("live head_z present:", any("head_z" in i for i in
      json.load(open(os.path.join(ROOT, "unit4-build/spec/arrows.json")))["map_arrows"]["items"]))

# --- rig-keying simulation: _aim_quat roll, LINEAR quat+length, adaptive subdivision
hub = np.array(cfg["hub"], dtype=float)
def quat_x(q):
    w, x, y, z = q
    return np.array([1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)])
def simulate(b, nf=1962):
    fr = np.arange(1, nf + 1, dtype=float)
    c = chan(f"Head | {b}", "location", 0)
    q = eval_chan(c, fr) / (items[b]["length"] - plans[b]["head_len"])
    hz = np.interp(fr, [k[0] for k in hz_fill[b]["keys"]], [k[1] for k in hz_fill[b]["keys"]])
    H = GEO.head_pos(cfg, items, bmap, plans, {b: q}, {b: hz}, nf=nf)[b] if False else None
    ang = math.radians(bmap[b]["angle_deg"]); dirxy = np.array([math.cos(ang), math.sin(ang)])
    r = q * (items[b]["length"] - plans[b]["head_len"])
    H = np.stack([hub[0] + dirxy[0] * r, hub[1] + dirxy[1] * r, hz], axis=1)
    V = H - hub; L = np.linalg.norm(V, axis=1); U = V / L[:, None]
    quats = [AL._aim_quat(tuple(u)) for u in U]
    # sign continuity
    for i in range(1, nf):
        if sum(quats[i][j] * quats[i - 1][j] for j in range(4)) < 0:
            quats[i] = tuple(-v for v in quats[i])
    keys = [0, nf - 1]
    # seed with head_z key frames + anim key frames
    seed = sorted({0, nf - 1} | {int(k[0]) - 1 for k in hz_fill[b]["keys"] if 1 <= k[0] <= nf}
                  | {int(k["co"][0]) - 1 for k in c["keys"] if 1 <= k["co"][0] <= nf})
    keys = seed
    def built(fa, fb, f):
        t = (f - fa) / (fb - fa)
        qq = np.array(quats[fa]) + t * (np.array(quats[fb]) - np.array(quats[fa]))
        qq = qq / np.linalg.norm(qq)
        return hub + (L[fa] + t * (L[fb] - L[fa])) * quat_x(qq)
    stack = list(zip(keys, keys[1:])); final = set(keys)
    while stack:
        fa, fb = stack.pop()
        if fb - fa <= 1:
            continue
        bad = any(np.linalg.norm(built(fa, fb, f) - H[f]) > 5e-5 for f in range(fa + 1, fb))
        if bad:
            fm = (fa + fb) // 2; final.add(fm); stack += [(fa, fm), (fm, fb)]
    ks = sorted(final)
    err = 0.0
    for fa, fb in zip(ks, ks[1:]):
        for f in range(fa, fb + 1):
            err = max(err, float(np.linalg.norm(built(fa, fb, f) - H[f])))
    return len(ks), err, H, U, quats
for b in cfg["boats"]:
    n, err, *_ = simulate(b)
    print("rig sim", b, "keys", n, "max built-H err %.2e" % err)
    assert err <= 5e-5
# leader local point roll sensitivity (houseboat leader local [0.096,0,0.013])
lead = json.load(open(os.path.join(REDO, "spec-copy/leaders.json")))
for it in lead["items"] + lead.get("more_items", []):
    if it["from"]["obj"].startswith("Head | "):
        b = it["from"]["obj"].split(" | ")[1]
        _, _, H, U, quats = simulate(b)
        loc = np.array(it["from"]["local"], dtype=float)
        # rotate loc by quat (aim, up=+Z) at f613
        def rot(q, v):
            w, x, y, z = q
            R = np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)],
                          [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)],
                          [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]])
            return R @ v
        p_aim = H[612] + rot(quats[612], loc)
        # alternative roll: rotate loc 90deg about u before aim
        u = U[612]; loc90 = u * (u @ loc) + np.cross(u, loc)  # loc rotated +90 about u (perp part)
        # point under a roll-90 root quat = H + R_aim @ R_x90 @ loc ; R_x90 loc = (x,-z,y)
        p_roll = H[612] + rot(quats[612], np.array([loc[0], -loc[2], loc[1]]))
        print("leader", it["id"], "local", loc, "f613 aim point", np.round(p_aim, 4),
              "roll90 point", np.round(p_roll, 4), "diff %.4f u" % np.linalg.norm(p_aim - p_roll))
print("PROBE OK")
