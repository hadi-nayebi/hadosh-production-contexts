#!/usr/bin/env python3
"""Unit 4 text-card orientation audit (read-only prep).

Rules (section_zero_standards, Hadi Dec 24 15:18): every object at
its real 3D location, only the camera moves; text cards may face the
camera by rotation only, never pinned in front of the lens or
camera-derived in position/size.

Census universe: every key in unit4-build/dump v3. Drawn FONT keys
(drawn = pres>0 and max world basis norm > 1e-3, the story-order
definition) are row-judged; non-FONT keys and never-drawn FONT keys
are named unjudged, texty-named non-FONT counted apart as near-miss
so a text member cannot hide behind a mesh/empty type. Class from
the font audit's anchored classify() (same code path, imported).

Measurement, per drawn FONT key over its drawn span:
  facing angle = angle between the text normal (world matrix column
  2, the FONT plane normal) and the direction to the camera.
  0 = square to camera, 90 = edge-on, >90 = back of the card.
  depth = signed distance along camera forward; depth<=0.1 is
  behind the camera plane (camera-framing audit rule), not visible.
  Readability tiers judge SETTLED frames only: drawn frames whose
  x-basis norm is at least half its drawn maximum (entrance grow-
  from-dot / exit shrink frames are reported as all-drawn extremes,
  never judged; the window is disclosed here and probed by a
  known-bad plant that is edge-on only while tiny).
  Card classes (axis/boat/readout) tiers on visible settled frames:
  PASS <=25 deg (locked Unit 3 GEN c01 card maximum, measured in
  --known-bad), SKEW-25, SKEW-45, EDGE-ON-60, BACK-VISIBLE-90.
  Fixed lettering (prop/terminal/title/sign) is physical print: its
  facing angle is reported, not tiered; it must stay fixed in the
  world (normal variation <=1 deg settled) and never track.
  Every class: PINNED (camera-space offset constant while the
  camera and the card both move in the world), SIZE-CAMERA-DERIVED
  (world scale proportional to depth over a large depth range),
  SQUASH (x/y basis ratio outside 0.9-1.1 settled), SHEAR
  (|dot(x,y) unit basis| > 0.05 settled), NONFINITE, DEGENERATE.
  Mode reported: FIXED / ROTATES (normal variation settled) with
  the rotation span; roll = text up vs camera up, reported.

  audit.py --known-bad  plants through classify+measure+judge, plus
                        locked Unit 3 GEN c01 drawn FONT reference
  audit.py --u4         census + cards.csv
"""
import argparse, csv, json, os, re, sys
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
import importlib.util
_spec = importlib.util.spec_from_file_location(
    "u4_font_audit", os.path.join(PROJ, "work/u4-font-audit/audit.py"))
_font = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_font)
classify = _font.classify  # anchored class patterns, one home

CARD = {"axis", "boat", "readout"}
FIXED_LETTERING = {"prop", "terminal", "title", "sign"}
DEPTH_MIN = 0.1


def spans(frames):
    if not len(frames):
        return "never"
    out, s, p = [], frames[0], frames[0]
    for f in frames[1:]:
        if f == p + 1:
            p = f
        else:
            out.append((s, p)); s = p = f
    out.append((s, p))
    return ",".join("f%d" % a if a == b else "f%d-%d" % (a, b)
                    for a, b in out)


def measure(m, pres_row, cam):
    """m, cam: (nf,3,4) world matrices. Returns metrics dict or
    {'drawn_frames': 0}. All angles degrees."""
    m = np.asarray(m, dtype=np.float64)
    cam = np.asarray(cam, dtype=np.float64)
    colnorm = np.linalg.norm(m[:, :, :3], axis=1)      # (nf,3)
    smax = colnorm.max(axis=1)
    drawn = np.where((np.asarray(pres_row) > 0) & (smax > 1e-3))[0]
    if not len(drawn):
        return {"drawn_frames": 0}
    settled = drawn[colnorm[drawn, 0] >=
                    0.5 * np.nanmax(colnorm[drawn, 0])]
    if not len(settled):
        settled = drawn
    campos = cam[:, :, 3]
    cam_basis = cam[:, :, :3]
    cam_norm = np.linalg.norm(cam_basis, axis=1)
    cam_unit = cam_basis / np.maximum(cam_norm[:, None, :], 1e-12)
    normal = m[:, :, 2] / np.maximum(colnorm[:, 2:3], 1e-12)
    tocam = campos - m[:, :, 3]
    dist = np.linalg.norm(tocam, axis=1)
    ang = np.degrees(np.arccos(np.clip(
        np.einsum("fj,fj->f", normal,
                  tocam / np.maximum(dist[:, None], 1e-12)), -1, 1)))
    depth = np.einsum("fj,fj->f", m[:, :, 3] - campos,
                      -cam_unit[:, :, 2])
    up = m[:, :, 1] / np.maximum(colnorm[:, 1:2], 1e-12)
    roll = np.degrees(np.arccos(np.clip(
        np.einsum("fj,fj->f", up, cam_unit[:, :, 1]), -1, 1)))
    vis = settled[depth[settled] > DEPTH_MIN]
    behind = settled[depth[settled] <= DEPTH_MIN]
    # camera-space offset (right, up, depth)
    rel = m[:, :, 3] - campos
    cs = np.stack([np.einsum("fj,fj->f", rel, cam_unit[:, :, 0]),
                   np.einsum("fj,fj->f", rel, cam_unit[:, :, 1]),
                   depth], axis=1)
    csvar = float(np.linalg.norm(
        cs[settled] - np.median(cs[settled], axis=0), axis=1).max())
    cammove = float(np.linalg.norm(
        campos[settled] - campos[settled[0]], axis=1).max())
    posmove = float(np.linalg.norm(
        m[settled, :, 3] - m[settled[0], :, 3], axis=1).max())
    nvar = float(np.degrees(np.arccos(np.clip(
        normal[settled] @ normal[settled[0]], -1, 1))).max())
    dstep = np.degrees(np.arccos(np.clip(
        np.einsum("fj,fj->f", normal[1:], normal[:-1]), -1, 1)))
    rot_frames = [int(f) + 2 for f in drawn
                  if f + 1 < len(m) and dstep[f] > 0.1]
    scale = colnorm[:, 0]
    ratio = colnorm[settled, 0] / np.maximum(colnorm[settled, 1],
                                             1e-12)
    ux = m[:, :, 0] / np.maximum(colnorm[:, 0:1], 1e-12)
    shear = float(np.abs(np.einsum("fj,fj->f", ux, up))[settled]
                  .max())
    sd = scale[settled] / np.maximum(dist[settled], 1e-12)
    out = dict(
        drawn_frames=int(len(drawn)),
        drawn_span=spans([int(f) + 1 for f in drawn]),
        settled_frames=int(len(settled)),
        ang_all_max=float(ang[drawn].max()),
        ang_vis_max=float(ang[vis].max()) if len(vis) else -1.0,
        ang_vis_median=float(np.median(ang[vis])) if len(vis)
        else -1.0,
        vis25=int((ang[vis] > 25).sum()) if len(vis) else 0,
        vis45=int((ang[vis] > 45).sum()) if len(vis) else 0,
        vis60=int((ang[vis] > 60).sum()) if len(vis) else 0,
        vis90=int((ang[vis] > 90).sum()) if len(vis) else 0,
        vis45_span=spans([int(f) + 1 for f in vis[ang[vis] > 45]])
        if len(vis) else "never",
        behind_frames=int(len(behind)),
        behind_span=spans([int(f) + 1 for f in behind]),
        back_frames=int((ang[settled] > 90).sum()),
        roll_vis_max=float(roll[vis].max()) if len(vis) else -1.0,
        normal_var=nvar,
        rotation_span=spans(rot_frames),
        cammove=cammove, posmove=posmove, csvar=csvar,
        depth_median=float(np.median(depth[settled])),
        dist_min=float(dist[settled].min()),
        dist_max=float(dist[settled].max()),
        scale_min=float(scale[settled].min()),
        scale_max=float(scale[settled].max()),
        scale_depth_cv=float(sd.std() / sd.mean()) if sd.mean()
        else 0.0,
        ratio_min=float(ratio.min()), ratio_max=float(ratio.max()),
        shear_max=shear,
        basis_min=float(colnorm[settled].min()),
        finite=bool(np.isfinite(m[np.asarray(pres_row) > 0]).all()
                    and np.isfinite(
                        cam[np.asarray(pres_row) > 0]).all()),
    )
    return out


def judge(cls, x):
    """Returns (verdict, flags). x from measure()."""
    if cls == "near-miss":
        return "NEAR-MISS", ["no anchored class pattern"]
    flags = []
    if not x["finite"]:
        flags.append("NONFINITE")
    if x["basis_min"] <= 1e-6:
        flags.append("DEGENERATE")
    if (x["cammove"] > 0.5 and x["posmove"] > 0.5
            and x["csvar"] < 0.01 * max(x["depth_median"], 0.1)):
        flags.append("PINNED")
    if (x["dist_max"] > 1.5 * x["dist_min"]
            and x["scale_max"] > 1.5 * x["scale_min"]
            and x["scale_depth_cv"] < 0.02):
        flags.append("SIZE-CAMERA-DERIVED")
    # squash/shear judged on cards only: fixed lettering may carry
    # a designed non-uniform scale (locked Unit 3 sign ratio 0.737)
    if cls in CARD and (x["ratio_min"] < 0.9
                        or x["ratio_max"] > 1.1):
        flags.append("SQUASH")
    if cls in CARD and x["shear_max"] > 0.05:
        flags.append("SHEAR")
    if cls in FIXED_LETTERING and x["normal_var"] > 1.0:
        flags.append("FIXED-LETTERING-ROTATES")
    if flags:
        return flags[0], flags
    if cls in CARD:
        if x["vis90"]:
            return "BACK-VISIBLE-90", flags
        if x["vis60"]:
            return "EDGE-ON-60", flags
        if x["vis45"]:
            return "SKEW-45", flags
        if x["vis25"]:
            return "SKEW-25", flags
        return "PASS", flags
    if x["vis90"]:
        return "BACK-VISIBLE-90", flags
    return "FIXED-PASS", flags


def load(dump, label):
    meta = json.load(open(os.path.join(dump, label + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dump, label + ".mw.f32"),
                   dtype="<f4", mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dump, label + ".pres.u8"),
                     dtype="u1", mode="r").reshape(nf, nk)
    return meta, mw, pres


def mat(pos, cols):
    m = np.zeros((3, 4))
    for j, c in enumerate(cols):
        m[:, j] = c
    m[:, 3] = pos
    return m


def known_bad():
    nf = 20
    # camera at origin looking -Y? Use Blender-like: forward -Z of
    # camera basis; camera basis identity, pos moves +X 0->2.
    cam = np.stack([mat([2.0 * f / (nf - 1), 0, 0],
                        [(1, 0, 0), (0, 1, 0), (0, 0, 1)])
                    for f in range(nf)])
    pres = np.ones(nf, dtype=np.uint8)
    ident = [(0.1, 0, 0), (0, 0.1, 0), (0, 0, 0.1)]
    rows = []
    def add(label, name, body, m, want_cls, want, cam_use=None):
        cls, _ = classify(name, body)
        x = measure(m, pres, cam if cam_use is None else cam_use)
        verdict, flags = judge(cls, x)
        rows.append((label, cls, verdict, want_cls, want, x))
    # fixed card facing camera start pose, world-fixed at (1,0,-3),
    # normal +Z toward camera plane: ang grows as camera moves
    add("reference fixed card", "Ink | CANOE.001", "canoe",
        np.stack([mat([1, 0, -3], ident)] * nf), "boat", "PASS")
    # pinned in front of lens: follows camera exactly
    add("planted pinned card", "Ink | CANOE.001", "canoe",
        np.stack([mat([2.0 * f / (nf - 1), 0, -3], ident)
                  for f in range(nf)]), "boat", "PINNED")
    # edge-on: normal +X, camera direction roughly +Z from card
    add("planted edge-on card", "Ink | SPEED", "SPEED",
        np.stack([mat([0, 0, -3],
                      [(0, 0, -0.1), (0, 0.1, 0), (0.1, 0, 0)])]
                 * nf), "axis", "EDGE-ON-60",
        cam_use=np.stack([mat([0, 0, 0],
                              [(1, 0, 0), (0, 1, 0),
                               (0, 0, 1)])] * nf))
    # back-facing visible: normal -Z away from camera
    add("planted back-facing card", "Ink | SPEED", "SPEED",
        np.stack([mat([1, 0, -3],
                      [(-0.1, 0, 0), (0, 0.1, 0), (0, 0, -0.1)])]
                 * nf), "axis", "BACK-VISIBLE-90")
    # tracking card: rotates to face camera, position world-fixed
    ms = []
    for f in range(nf):
        cx = 2.0 * f / (nf - 1)
        n = np.array([cx - 1, 0, 3.0]); n = n / np.linalg.norm(n)
        x = np.cross([0, 1, 0], n); x = x / np.linalg.norm(x)
        y = np.cross(n, x)
        ms.append(mat([1, 0, -3], [0.1 * x, 0.1 * y, 0.1 * n]))
    track_ms = np.stack(ms)
    add("tracking card rotation only", "Ink | CANOE.001", "canoe",
        track_ms, "boat", "PASS")
    # size camera-derived: scale proportional to distance
    ms = []
    for f in range(nf):
        cx = 2.0 * f / (nf - 1)
        d = np.hypot(cx - 1, 3.0)
        s = 0.05 * d
        ms.append(mat([1, 0, -3],
                      [(s, 0, 0), (0, s, 0), (0, 0, s)]))
    # distance range too small (3->3.16): use depth plant instead
    cam2 = np.stack([mat([0, 0, 3.0 * f / (nf - 1)],
                         [(1, 0, 0), (0, 1, 0), (0, 0, 1)])
                     for f in range(nf)])
    ms = []
    for f in range(nf):
        d = 3.0 + 3.0 * f / (nf - 1)
        s = 0.03 * d
        ms.append(mat([0, 0, -3], [(s, 0, 0), (0, s, 0),
                                   (0, 0, s)]))
    cls, _ = classify("Ink | CANOE.001", "canoe")
    x = measure(np.stack(ms), pres, cam2)
    rows.append(("planted size-derived card", cls, judge(cls, x)[0],
                 "boat", "SIZE-CAMERA-DERIVED", x))
    # squash + shear + NaN
    add("planted squash", "Ink | CANOE.001", "canoe",
        np.stack([mat([1, 0, -3],
                      [(0.2, 0, 0), (0, 0.1, 0), (0, 0, 0.1)])]
                 * nf), "boat", "SQUASH")
    add("planted shear", "Ink | CANOE.001", "canoe",
        np.stack([mat([1, 0, -3],
                      [(0.1, 0, 0), (0.03, 0.095, 0),
                       (0, 0, 0.1)])] * nf), "boat", "SHEAR")
    bad = np.stack([mat([1, 0, -3], ident)] * nf).astype(float)
    bad[5, 0, 0] = np.nan
    add("planted NaN", "Ink | CANOE.001", "canoe", bad,
        "boat", "NONFINITE")
    # prop lettering fixed but skewed: physical print, passes
    add("reference prop skewed fixed", "Print | A", "A",
        np.stack([mat([1, 0, -3],
                      [(0.1, 0, 0), (0, 0.05, 0.087),
                       (0, -0.087, 0.05)])] * nf),
        "prop", "FIXED-PASS")
    # prop rotating to track: defect
    add("planted prop rotates", "Print | A", "A", track_ms,
        "prop", "FIXED-LETTERING-ROTATES")
    # synonym near-miss named; extra member judged
    add("unseen synonym label", "Label | canoe", "canoe",
        np.stack([mat([1, 0, -3], ident)] * nf),
        "near-miss", "NEAR-MISS")
    add("extra axis member", "Ink | SPEED.099", "SPEED",
        np.stack([mat([1, 0, -3], ident)] * nf), "axis", "PASS")
    # settled-window probe: edge-on only while tiny (entrance dot)
    ms = []
    for f in range(nf):
        if f < 5:
            ms.append(mat([1, 0, -3],
                          [(0, 0, -0.01), (0, 0.01, 0),
                           (0.01, 0, 0)]))
        else:
            ms.append(mat([1, 0, -3], ident))
    add("edge-on only while tiny", "Ink | CANOE.001", "canoe",
        np.stack(ms), "boat", "PASS")
    # back-facing but behind camera: not BACK-VISIBLE
    add("back behind camera", "Ink | CANOE.001", "canoe",
        np.stack([mat([1, 0, 3],
                      [(-0.1, 0, 0), (0, 0.1, 0),
                       (0, 0, -0.1)])] * nf), "boat", "PASS")
    ok = True
    for label, cls, verdict, want_cls, want, x in rows:
        good = cls == want_cls and verdict == want
        ok &= good
        print("%s: class %s verdict %s (want %s/%s) ang_vis_max %.1f "
              "ang_all_max %.1f behind %d nvar %.1f"
              % (label, cls, verdict, want_cls, want,
                 x["ang_vis_max"], x["ang_all_max"],
                 x["behind_frames"], x["normal_var"]))
    # locked Unit 3 GEN c01 reference, drawn FONT
    meta, mw, pres3 = load(os.path.join(PROJ, "unit3-build/dump-gen"),
                           "gen")
    keys, types = meta["keys"], meta["types"]
    cam3 = np.asarray(mw[:, keys.index(meta["camera_key_exact"])],
                      dtype=np.float64)
    ref = []
    for name in keys:
        if types[name] != "FONT":
            continue
        i = keys.index(name)
        x = measure(np.asarray(mw[:, i], dtype=np.float64),
                    np.asarray(pres3[:, i]), cam3)
        if not x["drawn_frames"]:
            continue
        base = re.sub(r"#\d+$", "", name)
        body = re.sub(r".*\| ", "", base)
        cls, _ = classify(name, body)
        if cls == "near-miss":
            cls, _ = classify(name, body.lower())
        verdict, _ = judge(cls, x)
        ref.append((name, cls, verdict, x))
    print("reference locked Unit 3 GEN c01 drawn FONT", len(ref),
          dict(Counter(c for _, c, _, _ in ref)))
    print("reference verdicts",
          dict(Counter(v for _, _, v, _ in ref)))
    for cls in sorted(set(c for _, c, _, _ in ref)):
        c = [x for _, cc, _, x in ref if cc == cls]
        print("reference", cls, len(c), "ang_vis_max %.1f"
              % max(x["ang_vis_max"] for x in c),
              "roll_vis_max %.1f" % max(x["roll_vis_max"] for x in c),
              "normal_var_max %.1f" % max(x["normal_var"] for x in c))
    card_ref = [x for _, c, _, x in ref if c in CARD]
    print("reference card ang_vis_max %.1f over %d cards"
          % (max(x["ang_vis_max"] for x in card_ref), len(card_ref)))
    ok &= all(v == "PASS" for _, c, v, _ in ref if c in CARD)
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def u4(out_csv):
    dump = os.path.join(PROJ, "unit4-build/dump")
    meta, mw, pres = load(dump, "v3")
    dumpv3 = json.load(open(os.path.join(dump, "dump-v3.json")))
    src = {o["name"]: o for o in dumpv3["objects"]}
    keys, types = meta["keys"], meta["types"]
    cam = np.asarray(mw[:, keys.index(meta["camera_key_exact"])],
                     dtype=np.float64)
    texty = re.compile(r"(?i)\b(ink|print|label|text|sign|cover|"
                       r"letter|word|title|caption)\b")
    near_nonfont = [k for k in keys if types[k] != "FONT"
                    and texty.search(k)]
    rows, never = [], []
    for name in keys:
        if types[name] != "FONT":
            continue
        i = keys.index(name)
        base = re.sub(r"#\d+$", "", name)
        if base not in src or src[base]["type"] != "FONT":
            raise SystemExit("REFUSED by name: no FONT source for %s"
                             % name)
        body = src[base]["data"]["body"]
        cls, why = classify(name, body)
        x = measure(np.asarray(mw[:, i], dtype=np.float64),
                    np.asarray(pres[:, i]), cam)
        if not x["drawn_frames"]:
            never.append((name, cls))
            continue
        verdict, flags = judge(cls, x)
        if x["normal_var"] <= 1.0:
            mode = "FIXED"
        elif x["rotation_span"] != "never":
            mode = "ROTATES-ON-SCREEN"
        else:
            mode = "REAIMED-WHILE-ABSENT"
        rows.append(dict(object=name, body=body, cls=cls,
                         verdict=verdict, mode=mode,
                         flags=";".join(flags), **x))
    with open(out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    nonfont = len(keys) - sum(1 for k in keys if types[k] == "FONT")
    print("census keys", len(keys), "judged drawn FONT", len(rows),
          "named unjudged", nonfont + len(never),
          "sum check", len(rows) + nonfont + len(never))
    print("named unjudged split non-FONT", nonfont,
          "never-drawn FONT", len(never),
          dict(Counter(c for _, c in never)))
    print("texty non-FONT near-miss named", len(near_nonfont),
          dict(Counter(types[k] for k in near_nonfont)))
    print("classes", dict(Counter(r["cls"] for r in rows)))
    print("verdicts", dict(Counter(r["verdict"] for r in rows)))
    print("modes", dict(Counter((r["cls"], r["mode"])
                                for r in rows)))
    for cls in sorted(set(r["cls"] for r in rows)):
        c = [r for r in rows if r["cls"] == cls]
        print(cls, len(c), "ang_vis_max %.1f"
              % max(r["ang_vis_max"] for r in c),
              "ang_vis_median_max %.1f"
              % max(r["ang_vis_median"] for r in c),
              "roll_vis_max %.1f" % max(r["roll_vis_max"] for r in c),
              "normal_var_max %.1f"
              % max(r["normal_var"] for r in c),
              "behind_max %d" % max(r["behind_frames"] for r in c),
              "back_max %d" % max(r["back_frames"] for r in c))
    for r in rows:
        if r["verdict"] not in ("PASS", "FIXED-PASS"):
            print(r["verdict"], r["object"], repr(r["body"]),
                  r["cls"], "ang_vis_max %.1f" % r["ang_vis_max"],
                  "vis45", r["vis45"], r["vis45_span"],
                  "behind", r["behind_frames"], r["behind_span"],
                  "mode", r["mode"], r["rotation_span"])
    skew25 = [r for r in rows if r["verdict"] == "SKEW-25"]
    print("SKEW-25 rows", len(skew25),
          dict(Counter(r["cls"] for r in skew25)))
    print("flags any", sum(1 for r in rows if r["flags"]))
    print("verdicts by class", dict(Counter(
        (r["cls"], r["verdict"]) for r in rows)))
    cards = [r for r in rows if r["cls"] in CARD]
    print("cards", len(cards), "ratio range %.3f-%.3f"
          % (min(r["ratio_min"] for r in cards),
             max(r["ratio_max"] for r in cards)),
          "shear_max %.4f" % max(r["shear_max"] for r in cards),
          "roll_vis_max %.1f" % max(r["roll_vis_max"]
                                    for r in cards))
    print("csvar min %.4f" % min(r["csvar"] for r in rows),
          "pinned threshold max %.4f"
          % max(0.01 * max(r["depth_median"], 0.1) for r in rows))
    deep = [r for r in rows
            if r["dist_max"] > 1.5 * r["dist_min"]
            and r["scale_max"] > 1.5 * r["scale_min"]]
    print("depth+scale range rows", len(deep),
          "scale_depth_cv min %.4f"
          % min(r["scale_depth_cv"] for r in deep))
    print("boat behind frames range %d-%d back range %d-%d"
          % (min(r["behind_frames"] for r in rows
                 if r["cls"] == "boat"),
             max(r["behind_frames"] for r in rows
                 if r["cls"] == "boat"),
             min(r["back_frames"] for r in rows
                 if r["cls"] == "boat"),
             max(r["back_frames"] for r in rows
                 if r["cls"] == "boat")))
    print("rotation spans boat", dict(Counter(
        r["rotation_span"] for r in rows if r["cls"] == "boat")))
    print("rotation spans readout", dict(Counter(
        r["rotation_span"] for r in rows
        if r["cls"] == "readout")))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    if a.known_bad:
        sys.exit(known_bad())
    if a.u4:
        sys.exit(u4(os.path.join(here, "cards.csv")))
    ap.print_help(); sys.exit(2)
