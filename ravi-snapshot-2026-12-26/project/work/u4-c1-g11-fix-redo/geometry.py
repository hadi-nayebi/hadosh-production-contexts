#!/usr/bin/env python3
"""ONE geometry + rig definition for the G11 head_z fill (head-origin datum),
shared by proof, C2/C3 extrapolation, rig check and make_fill so all judge /
build the same thing. DEFINITION below is the single source: make_fill embeds
it verbatim in the fill `geometry` field; validate_head_z /
rig_channel_disposition / builder_keys are its executable form (the kit job
implements the same rules in kit/arrow_layer.py + build_unit L4_anim).
"""
import json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("unit4-build", "kit", "unit3-build", "work/u4-c1-g11-fix"):
    sys.path.insert(0, os.path.join(ROOT, p))
import gate_u4_gen as G
import arrow_layer as AL
import prove_g11 as P

NF = 680
SPEC_COPY = os.path.join(HERE, "spec-copy")
SPEC_BASIS = os.path.join(HERE, "spec-basis")
BLENDS = [os.path.join(ROOT, "unit4-build/Picture-04-GEN-c01.blend"),
          os.path.join(ROOT, "unit4-build/assets/u4_props.blend")]
CARDS = ["houseboat", "speedboat"]
TOL_BUILT = 5e-5        # built Head origin vs H(t), every integer frame (TIP_TOL precedent)
TOL_PAIR = 1e-6         # Length scale[0] vs Head location[0] evaluated equality

DEFINITION = (
    "ONE geometry, head-origin datum (work/u4-c1-g11-fix-redo/geometry.py DEFINITION, "
    "embedded verbatim by make_fill): hub = plan tail (grid origin); dir = (cos angle_deg, "
    "sin angle_deg) from boats_map; length = item length; head_len = plan_arrows head_len "
    "(kit standard_head x static overlap shrink where declared: houseboat/speedboat/cutter "
    "factor 0.627, canoe/kayak 0.826, else none; per-boat values in derived). "
    "Builder span = [render.frame_start, render.frame_end] (Unit 4 f1-1962), always the full "
    "unit span regardless of chunk --range scope; all evaluations at integer frames in the span. "
    "head_z schema EXACT: a map_arrows item field head_z = {interpolation, keys} and no other "
    "subkey (provenance settled/fit/source lives in the fill derived table, never in the spec item); "
    "interpolation exactly the string 'linear'; keys a non-empty list of [frame, z] pairs, frame a "
    "JSON integer >= 1 (bool and float frames refused by name, even integral floats: kit _frame "
    "grammar), z a finite non-bool number, frames strictly increasing, first key frame <= span start "
    "and last key frame >= span end (uncovered span refused by name, no silent extrapolation); "
    "head_z(t) = piecewise LINEAR interpolation of keys, constant outside the key range; keys are an "
    "RDP fit (tol 0.01 u) to v3 evaluated Head world z f1-1962. head_z on a history/tip item, or any "
    "unknown item key, refused by name; plan_arrows strips head_z before arrow_seat.plan_arrow / "
    "arrow_pair.spec_problems (hub-strip precedent), plan['spec'] is the entry without head_z, "
    "plan['head_z'] the validated keys; head_z present but anim channels or frame span not supplied "
    "to the plan refused by name (plan_layer passes anim.json channels+static and render span). "
    "q source and channel disposition (anim.json channels+static, owners Vector/Length/Shaft/Head/"
    "Arrowhead | <boat>): Head location[0] is REQUIRED exactly once, keyed (static refused), and is "
    "the q source READ-NOT-KEYED: q(t) = s_root(t)*HeadLocX_anim(t)/(length-head_len), HeadLocX_anim "
    "evaluated as an F-curve at integer frames (key co/hl/hr/ipo, ipo LINEAR/BEZIER/CONSTANT default "
    "BEZIER, handles default co, arrow_layer._eval_tip_curve semantics, CONSTANT extrapolation outside "
    "first/last key; Unit 4 LINEAR f1-626 then constant, q within 4e-8 of 1 after f626; in the GEN dump q equals Head "
    "XY radial distance from hub/(length-head_len)); Length scale[0] is REQUIRED exactly once, keyed, "
    "cross-checked evaluated-equal to Head location[0] within 1e-6 u at every integer frame in the span "
    "(mismatch refused by name). Both channels are INPUT-ONLY: they stay in anim.json (never deleted by "
    "fill or apply), anim_problems exempts exactly these two from double-keying/rest checks and applies "
    "the q rules instead, plan exposes them as input_only_anim {(owner,path,index)}, and build_unit "
    "L4_anim SKIPS exactly them (replaced_by precedent) because the builder writes replacement "
    "Length scale[0] / Head location[0] keys; a chunk scope that drops either channel for a kept "
    "head_z arrow is refused by name as missing q source. Vector scale[0..2] optional, at most once "
    "each, is the s_root source and is keyed as-is by L4_anim (builder never writes root scale); "
    "Head scale[0..2] optional, at most once each, is the head_scale source and is keyed as-is "
    "(builder never writes Head scale); an absent scale index = 1, a static scale channel = its value, "
    "a keyed scale channel evaluated like q; s_root(t) and head_scale(t) must each be uniform "
    "(x=y=z within 1e-9), finite and > 0 at every integer frame in the span, else refused by name "
    "(Unit 4 census channels+static per boat: Head location[0] + Length scale[0] keyed, "
    "Head location[1,2] static 0, Head scale[0] static 1, nothing else; so s_root = head_scale = 1 "
    "on every frame). A STATIC channel (no keys, finite value) at exactly its rest value is allowed "
    "and applied/proven as-is by L4_anim for Head location[1,2] = 0 and Length scale[1,2] = 1 only; "
    "a keyed or non-rest version of those, and every other anim channel on the five rig objects "
    "(Vector location/rotation_euler/rotation_quaternion, any Shaft/Arrowhead channel incl. "
    "color/hide_render), is refused by name for a head_z arrow; presence stays in the hide layer and "
    "colour in look/materials as now. length-head_len > 0 and |H(t)-hub| > 0 at every integer frame "
    "in the span, else refused by name (u undefined). "
    "Head origin H(t) = (hub.x+dir.x*q(t)*(length-head_len), hub.y+dir.y*q(t)*(length-head_len), "
    "head_z(t)); axis u(t) = normalize(H(t)-hub); shaft hub->H; cone base at H, axis u, cone length "
    "head_len, tip T(t) = H(t) + s_root(t)*head_scale(t)*head_len*u(t), so settled tip_z = head_z + "
    "head_len*u.z (tip is not the datum; Head origin is: XY inset datum + speed height). "
    "Rig keying (builder, tip-arrow precedent): Vector root location = hub unkeyed (tail at hub, G9 "
    "unchanged), rotation_mode QUATERNION, root quaternion = arrow_layer._aim_quat(u(t)): local +X -> u, "
    "roll pinned by up reference world +Z when |u.z| < 0.9 else world +Y, local Y = normalize(up x u), "
    "local Z = u x Y (local Z as close to world +Z as u allows; leader Head-local offsets rotate with "
    "exactly this roll, world offset = s_root*head_scale*R*offset); Length scale[0] = Head location[0] "
    "= |H(t)-hub|/s_root(t) (identical builder keys on both); Head location[1,2] = 0, Length scale[1,2] "
    "= 1, root/Head scale rest 1. Builder keys are LINEAR (handles at co, F-curve extrapolation "
    "CONSTANT) at integer frames: seed = span ends + head_z key frames + q-source key frames + "
    "s_root/head_scale key frames (all inside the span), then repeatedly insert the midpoint "
    "floor((a+b)/2) of any segment [a,b] whose built Head origin (hub + s_root(t)*x_interp(t)*"
    "R(q_interp(t))*+X, x LINEAR-interpolated, quaternion components LINEAR-interpolated then "
    "normalised) deviates from H(t) by > 5e-5 u at any integer frame inside the segment, until every "
    "integer frame in the span is within 5e-5 u; quaternion sign continuity in frame order (flip q if "
    "dot(q, previous key q) < 0, first key sign as _aim_quat returns). Rest pose = state at span end: "
    "root quat _aim_quat(u(span end)), Length scale[0] = Head location[0] = |H(span end)-hub|/"
    "s_root(span end), other rest values as above; verify/geometry judged at that rest state, tray-seat "
    "gate does not apply to a head_z arrow (its axis_z is H(span end).z). Units/items without head_z "
    "build byte-identically to before.")


def _finite_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def validate_head_z(value, span, where="head_z"):
    """Declared schema, executable: -> [(frame int, z float)] or ValueError by name."""
    if not isinstance(value, dict):
        raise ValueError("%s: must be an object {interpolation, keys}, got %r" % (where, value))
    if set(value) != {"interpolation", "keys"}:
        raise ValueError("%s: subkeys %s != exactly ['interpolation', 'keys'] "
                         "(provenance belongs in the fill derived table, not the spec item)"
                         % (where, sorted(str(k) for k in value)))
    if value["interpolation"] != "linear":
        raise ValueError("%s.interpolation %r != 'linear'" % (where, value["interpolation"]))
    keys = value["keys"]
    if not isinstance(keys, list) or not keys:
        raise ValueError("%s.keys: must be a non-empty list of [frame, z], got %r" % (where, keys))
    out = []
    for j, kv in enumerate(keys):
        w = "%s.keys[%d]" % (where, j)
        if not isinstance(kv, list) or len(kv) != 2:
            raise ValueError("%s: key must be [frame, z], got %r" % (w, kv))
        f, z = kv
        if isinstance(f, bool) or not isinstance(f, int) or f < 1:
            raise ValueError("%s: frame must be a JSON integer >= 1 (float/bool refused), got %r" % (w, f))
        if not _finite_num(z):
            raise ValueError("%s: z must be a finite number, got %r" % (w, z))
        if out and f <= out[-1][0]:
            raise ValueError("%s: key frames must strictly increase (%d then %d)" % (where, out[-1][0], f))
        out.append((f, float(z)))
    if out[0][0] > span[0] or out[-1][0] < span[1]:
        raise ValueError("%s: keys [%d, %d] do not cover builder span [%d, %d] "
                         "(no silent extrapolation)" % (where, out[0][0], out[-1][0], span[0], span[1]))
    return out


def _curve(ch, where):
    """Keyed anim channel -> _eval_tip_curve tuples, validated by name."""
    keys = ch.get("keys")
    if not isinstance(keys, list) or not keys:
        raise ValueError("%s: must be a keyed channel with non-empty keys, got %r" % (where, keys))
    out = []
    for j, k in enumerate(keys):
        w = "%s.keys[%d]" % (where, j)
        if not isinstance(k, dict) or "co" not in k:
            raise ValueError("%s: key must carry co, got %r" % (w, k))
        co = k["co"]
        if not (isinstance(co, list) and len(co) == 2 and all(_finite_num(c) for c in co)):
            raise ValueError("%s.co: must be [frame, value] finite numbers, got %r" % (w, co))
        hl, hr = k.get("hl", co), k.get("hr", co)
        for nm, h in (("hl", hl), ("hr", hr)):
            if not (isinstance(h, list) and len(h) == 2 and all(_finite_num(c) for c in h)):
                raise ValueError("%s.%s: must be [frame, value] finite numbers, got %r" % (w, nm, h))
        ipo = k.get("ipo", "BEZIER")
        if ipo not in ("LINEAR", "BEZIER", "CONSTANT"):
            raise ValueError("%s.ipo %r not LINEAR/BEZIER/CONSTANT" % (w, ipo))
        if out and co[0] <= out[-1][0]:
            raise ValueError("%s: key frames must strictly increase (%g then %g)" % (where, out[-1][0], co[0]))
        out.append((float(co[0]), float(co[1]), [float(hl[0]), float(hl[1])],
                    [float(hr[0]), float(hr[1])], ipo))
    return out


def rig_channel_disposition(channels, boat, span):
    """Declared channel disposition, executable. channels = anim channels+static.
    -> dict with q/length curves, scale evaluators, input_only set, census counts.
    Raises ValueError by name on any refused/missing/duplicate channel."""
    rig = {"Vector | %s" % boat: "root", "Length | %s" % boat: "length",
           "Shaft | %s" % boat: "shaft", "Head | %s" % boat: "headpivot",
           "Arrowhead | %s" % boat: "head"}
    mine = [c for c in channels if isinstance(c, dict) and c.get("owner") in rig]
    seen = {}
    for c in mine:
        key = (c["owner"], c.get("path"), c.get("index"))
        if key in seen:
            raise ValueError("%s: duplicate anim channel %s %s[%s]" % (boat, key[0], key[1], key[2]))
        seen[key] = c
    q_key = ("Head | %s" % boat, "location", 0)
    l_key = ("Length | %s" % boat, "scale", 0)
    for key, what in ((q_key, "q source Head location[0]"), (l_key, "Length scale[0] cross-check")):
        if key not in seen:
            raise ValueError("%s: missing %s channel %s %s[%s] (head_z q is read from it; "
                             "a scope dropping it refuses)" % (boat, what, key[0], key[1], key[2]))
    scale_src = {}
    static_rest = []
    for c in mine:
        key = (c["owner"], c.get("path"), c.get("index"))
        if key in (q_key, l_key):
            continue
        role = rig[c["owner"]]
        if role in ("root", "headpivot") and c.get("path") == "scale" and c.get("index") in (0, 1, 2):
            scale_src[key] = c
            continue
        rest_static = {("Head | %s" % boat, "location", 1): 0.0,
                       ("Head | %s" % boat, "location", 2): 0.0,
                       ("Length | %s" % boat, "scale", 1): 1.0,
                       ("Length | %s" % boat, "scale", 2): 1.0}
        if key in rest_static and not c.get("keys") and c.get("value") == rest_static[key]:
            static_rest.append(key)
            continue
        raise ValueError("%s: anim channel %s %s[%s] refused on a head_z arrow "
                         "(only q-source pair input-only + Vector/Head scale keyed as-is; "
                         "presence in hide layer, colour in look/materials)"
                         % (boat, key[0], key[1], key[2]))
    q_curve = _curve(seen[q_key], "%s Head location[0]" % boat)
    l_curve = _curve(seen[l_key], "%s Length scale[0]" % boat)
    pair_err = max(abs(AL._eval_tip_curve(q_curve, f) - AL._eval_tip_curve(l_curve, f))
                   for f in range(span[0], span[1] + 1))
    if pair_err > TOL_PAIR:
        raise ValueError("%s: Length scale[0] != Head location[0] evaluated "
                         "(max diff %.6g u > %.6g; head off the shaft end)" % (boat, pair_err, TOL_PAIR))

    def scale_eval(owner):
        curves = {}
        for idx in (0, 1, 2):
            c = scale_src.get((owner, "scale", idx))
            if c is None:
                curves[idx] = None
            elif c.get("keys"):
                curves[idx] = _curve(c, "%s scale[%d]" % (owner, idx))
            elif _finite_num(c.get("value")):
                curves[idx] = float(c["value"])
            else:
                raise ValueError("%s scale[%d]: neither keyed nor finite static value %r"
                                 % (owner, idx, c.get("value")))

        def at(f):
            vals = []
            for idx in (0, 1, 2):
                cv = curves[idx]
                vals.append(1.0 if cv is None else cv if isinstance(cv, float)
                            else AL._eval_tip_curve(cv, f))
            if not all(math.isfinite(v) and v > 0 for v in vals) or max(vals) - min(vals) > 1e-9:
                raise ValueError("%s: scale %s at f%d not uniform finite > 0 "
                                 "(s_root/head_scale is one scalar)" % (owner, vals, f))
            return vals[0]
        return at, curves
    s_root, s_curves = scale_eval("Vector | %s" % boat)
    head_scale, h_curves = scale_eval("Head | %s" % boat)
    # validate scale uniformity/positivity over the whole span now, by name
    for f in range(span[0], span[1] + 1):
        s_root(f); head_scale(f)
    return {"q_curve": q_curve, "length_curve": l_curve, "pair_max_err": pair_err,
            "s_root": s_root, "head_scale": head_scale,
            "input_only": {q_key, l_key},
            "keyed_as_is": sorted(scale_src),
            "static_rest": sorted(static_rest),
            "census": {"rig_channels": len(mine), "input_only": 2,
                       "scale_sources": len(scale_src), "static_rest": len(static_rest)}}


def builder_keys(hub, head_at, s_root, span, seed_frames):
    """Declared builder keying, executable: -> [(frame, quat, x)] LINEAR keys,
    sign-continuous, adaptively subdivided until built Head within TOL_BUILT
    of head_at(f) at every integer frame in span. head_at(f) -> H (3-seq)."""
    hub = np.asarray(hub, dtype=np.float64)

    def state(f):
        H = np.asarray(head_at(f), dtype=np.float64)
        v = H - hub
        dist = float(np.linalg.norm(v))
        if not math.isfinite(dist) or dist <= 0:
            raise ValueError("head_z: |H-hub| = %r at f%d (u undefined)" % (dist, f))
        return H, AL._aim_quat(tuple(v / dist)), dist / s_root(f)

    frames = sorted({span[0], span[1]} | {int(f) for f in seed_frames if span[0] <= f <= span[1]})
    st = {f: state(f) for f in frames}

    def built(fa, fb, f):
        _Ha, qa, xa = st[fa]
        _Hb, qb, xb = st[fb]
        if sum(qa[i] * qb[i] for i in range(4)) < 0:
            qb = tuple(-c for c in qb)
        t = (f - fa) / (fb - fa)
        q = [qa[i] + t * (qb[i] - qa[i]) for i in range(4)]
        n = math.sqrt(sum(c * c for c in q)) or 1.0
        q = [c / n for c in q]
        d = (1 - 2 * (q[2] ** 2 + q[3] ** 2), 2 * (q[1] * q[2] + q[0] * q[3]),
             2 * (q[1] * q[3] - q[0] * q[2]))          # R(q) * +X
        x = xa + t * (xb - xa)
        return hub + s_root(f) * x * np.asarray(d)

    stack = list(zip(frames, frames[1:]))
    while stack:
        fa, fb = stack.pop()
        if fb - fa <= 1:
            continue
        if any(float(np.linalg.norm(built(fa, fb, f) - state(f)[0])) > TOL_BUILT
               for f in range(fa + 1, fb)):
            fm = (fa + fb) // 2
            st[fm] = state(fm)
            stack += [(fa, fm), (fm, fb)]
    out, prev_q = [], None
    for f in sorted(st):
        _H, q, x = st[f]
        if prev_q is not None and sum(q[i] * prev_q[i] for i in range(4)) < 0:
            q = tuple(-c for c in q)
        prev_q = q
        out.append((f, q, x))
    # prove every integer frame with the final key list (sign flips included)
    max_err, worst_f = 0.0, span[0]
    for (fa, qa, xa), (fb, qb, xb) in zip(out, out[1:]):
        st[fa], st[fb] = (state(fa)[0], qa, xa), (state(fb)[0], qb, xb)
        for f in range(fa, fb + 1):
            err = float(np.linalg.norm(built(fa, fb, f) - state(f)[0])) if fb > fa else 0.0
            if err > max_err:
                max_err, worst_f = err, f
    return out, max_err, worst_f


def load():
    # Basis (unfilled) spec: proof stays re-runnable after make_fill fills spec-copy.
    cfg = G.config(SPEC_BASIS)
    meta, mw, pres, col, ch = G.load_dump(os.path.join(ROOT, "unit4-build/dump-gen-c01"), "gen")
    vmeta, vmw, vpres, vcol, vch = G.load_dump(os.path.join(ROOT, "unit4-build/dump-gen-c01"), "v3")
    d, vd = G.Dump(meta, mw, pres, col, ch), G.Dump(vmeta, vmw, vpres, vcol, vch)
    names = [n for n in meta["keys"] if n.startswith("Rim | ")
             and n.split(" | ", 1)[1] in cfg["boats"] and d.drawn(n)[:NF].any()]
    return cfg, meta, mw, pres, col, ch, d, vmeta, vmw, vd, G.bboxes_from_blends(BLENDS, names)


def plan():
    # Plan from spec-basis (no head_z): current kit refuses head_z, and the proof
    # must reproduce at the code-done state after make_fill has filled spec-copy.
    arrows = json.load(open(os.path.join(SPEC_BASIS, "arrows.json")))
    boats_map = json.load(open(os.path.join(SPEC_BASIS, "boats_map.json")))
    cfg = G.config(SPEC_BASIS)
    plans = {p["id"]: p for p in AL.plan_arrows(arrows, boats_map, cfg["hub"])}
    items = {i["id"]: i for i in arrows["map_arrows"]["items"]}
    bmap = {r["boat"]: r for r in boats_map["boats"]}
    return cfg, arrows, items, bmap, plans


def rdp(frames, vals, tol=0.01):
    keep = [0, len(frames) - 1]
    stack = [(0, len(frames) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        fa, fb, va, vb = frames[a], frames[b], vals[a], vals[b]
        pred = va + (vb - va) * (frames[a:b + 1] - fa) / (fb - fa)
        err = np.abs(vals[a:b + 1] - pred)
        i = int(np.argmax(err))
        if err[i] > tol:
            keep.append(a + i)
            stack += [(a, a + i), (a + i, b)]
    keep = sorted(set(keep))
    return [[int(frames[i]), round(float(vals[i]), 6)] for i in keep]   # int frames: schema exact


def head_z_keys(vmw, vd, boat):
    """RDP keys + fit error for v3 evaluated Head z, f1-1962."""
    z = np.asarray(vmw[:, vd.idx[f"Head | {boat}"], 2, 3], dtype=np.float64)
    frames = np.arange(1, len(z) + 1, dtype=np.float64)
    keys = rdp(frames, z)
    pred = np.interp(frames, [k[0] for k in keys], [k[1] for k in keys])
    return keys, float(np.abs(pred - z).max()), z


def interp_keys(keys, frames):
    """Piecewise linear, constant outside (np.interp semantics, stated)."""
    return np.interp(frames, [k[0] for k in keys], [k[1] for k in keys])


def q_of(mw, d, cfg, items, bmap, plans, nf=NF):
    """q(t) per boat from GEN Head XY radial distance / (length-head_len)."""
    hub = np.array(cfg["hub"], dtype=np.float64)
    out = {}
    for b in cfg["boats"]:
        gen = np.asarray(mw[:nf, d.idx[f"Head | {b}"], :3, 3], dtype=np.float64)
        ang = math.radians(bmap[b]["angle_deg"])
        dirxy = np.array([math.cos(ang), math.sin(ang)])
        rel = gen[:, :2] - hub[:2]
        radial = rel @ dirxy
        perp = rel @ np.array([-dirxy[1], dirxy[0]])
        out[b] = (radial / (items[b]["length"] - plans[b]["head_len"]), radial, perp)
    return out


def head_pos(cfg, items, bmap, plans, qs, head_z, nf=NF):
    """H(t) per boat: XY inset datum at q, z = head_z(t)."""
    hub = np.array(cfg["hub"], dtype=np.float64)
    out = {}
    for b in cfg["boats"]:
        ang = math.radians(bmap[b]["angle_deg"])
        dirxy = np.array([math.cos(ang), math.sin(ang)])
        r = qs[b] * (items[b]["length"] - plans[b]["head_len"])
        pos = np.zeros((nf, 3))
        pos[:, 0] = hub[0] + dirxy[0] * r
        pos[:, 1] = hub[1] + dirxy[1] * r
        pos[:, 2] = head_z[b]
        out[b] = pos
    return out


def tilt_pos(cfg, items, bmap, plans, qs, tip_z, nf=NF):
    """Known-bad old declared geometry: tip=(hub.xy+dir*length, tip_z),
    Head origin inset head_len along hub->tip at q."""
    hub = np.array(cfg["hub"], dtype=np.float64)
    out = {}
    for b in cfg["boats"]:
        ang = math.radians(bmap[b]["angle_deg"])
        dirxy = np.array([math.cos(ang), math.sin(ang)])
        tip = np.zeros((nf, 3))
        tip[:, 0] = hub[0] + dirxy[0] * items[b]["length"]
        tip[:, 1] = hub[1] + dirxy[1] * items[b]["length"]
        tip[:, 2] = tip_z[b]
        v = tip - hub
        L = np.linalg.norm(v, axis=1)
        out[b] = hub + (qs[b] * (L - plans[b]["head_len"]))[:, None] * (v / L[:, None])
    return out
