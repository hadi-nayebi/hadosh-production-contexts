#!/usr/bin/env python3
"""motion_check.py — MOTION CONTINUITY check (gate G9-motion). Video-agnostic: knows only muse-scene/2 + player v2.

Why (Hadi 2026-12-20 13:59): our reviews judged still frames and could not see that the U4->U5 zoom
"jumps in five locations ... left and right" and "introduces two images". A move can only be judged
frame by frame. This captures EVERY frame of a window from the real player and measures it.

usage (run with ~/workspace/tools/venv-capture/bin/python — needs playwright, cv2, numpy, PIL):
  motion_check.py ROOT_SCENE T0 T1 OUTDIR [--move A:B[:label]]... [--fps-step 1] [--scale 0.5]
                  [--track NODE_ID]... [--reuse]
  motion_check.py --selftest
ROOT_SCENE  root scene json inside a <tree>/system/scenes/ dir (live or staging tree)
--move      a film-second range DECLARED as one continuous camera/object move (repeatable). Inside it the
            checker FAILs on jumps, horizontal reversals, picture-asset swaps and double images. Outside a
            move only hard cuts are listed (info).

Per frame it records
  * global motion prev->frame: ORB + RANSAC similarity (dx, dy, scale, rot), phase-correlation fallback,
    and the motion-compensated residual (mean |warp(prev) - frame|): a high residual = the picture changed
    content (cut / swap / pop), not moved;
  * from the player DOM itself (not JSON inference): every visible image/video node (data-id, img src,
    on-screen box, effective opacity incl. ancestors) — the real visible asset set.
Fails inside a declared move (thresholds are constants below, calibrated on live U4->U5, Hadi = truth):
  J  jump       per-frame displacement or log-scale step > JUMP_K x local median (+ absolute floor), or
                residual spike > RES_K x local median (+ floor)  -> camera/picture jumped
  Z  zoom rev.  smoothed zoom velocity changes sign (zoom in then out = back and forth)
  J  also       the velocity itself steps (abrupt start/stop/oscillation): |v_i - v_i-1| > JERK_K x local median
  R  reversal   smoothed horizontal velocity of the picture changes sign with both sides > REV_PX px/frame
                ("left and right"), or a tracked/visible node's centre does the same
  S  swap       SUBJECT-scoped: the subject's picture asset changes inside the move (a different image replaces
                the object = object switch, incl. crossfades). Other nodes entering/leaving is layering, not a swap.
  D  double     SUBJECT-scoped: two different pictures OF THE SUBJECT (declared subject node ids, or pictures that
                overlap the subject's own box with IoU > DOUBLE_IOU) both visible > DOUBLE_A at once.
                Set/room/table/label layering never fires: only the subject can be doubled.
  Subject = --subject NODE_ID (repeatable) or MOVES.json "subject": [ids]; default = the largest picture node that
  is present for most of the move. Empty-src canvas nodes are never pictures.
Output in OUTDIR: motion.json (per frame + findings), report.md, plot.png (velocity / scale / residual /
asset-count with move bands and finding marks), strip-<t>.jpg around every finding.
Exit 0 = every declared move PASS, 1 = any FAIL, 2 = error.
"""
import argparse, json, math, os, pathlib, sys, time, fcntl, subprocess
from urllib.parse import urlparse, unquote

HOME = os.path.expanduser('~')
VB = f'{HOME}/workspace/section-zero/video_build'

# thresholds (calibrated 2026-12-20 on live 9eddaca997a U4->U5 window; see report in review_line/motion_calib/)
JUMP_K, JUMP_FLOOR_PX, JUMP_FLOOR_LS = 4.0, 6.0, 0.012   # displacement px (at analysis scale 1.0 = 1280 wide), log-scale
RES_K, RES_FLOOR = 4.0, 6.0                               # residual (0-255 mean abs) spike
REV_PX, REV_SMOOTH, CREV_PX, CREV_TRAVEL = 0.6, 5, 2.0, 150.0   # centroid reversal: velocity + real travel back                               # reversal: both sides > px/frame after smoothing over frames
VIS_A, MIN_AREA, DOUBLE_IOU, DOUBLE_A = 0.05, 0.004, 0.30, 0.15
LOCAL = 9                                                 # half-window (frames) for the local median
JERK_K, JERK_FLOOR = 4.0, 6.0                             # velocity change frame->frame (px; scale counted as frame-edge px)
ZREV = 0.0015                                             # zoom reversal: smoothed log-scale velocity both sides > this per frame


# ---------------------------------------------------------------- capture
DOM_PROBE = """() => {
  const W = innerWidth, H = innerHeight, out = [];
  for (const el of document.querySelectorAll('.n')) {
    const im = el.querySelector(':scope > img, :scope > video, :scope > canvas');
    if (!im) continue;
    if (!im.getClientRects().length) continue;
    let a = 1, e = im, hidden = false;
    while (e && e !== document.body) { const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden') { hidden = true; break; }
      a *= parseFloat(cs.opacity || '1'); e = e.parentElement; }
    if (hidden) continue;
    if (a < 0.01) continue;
    const r = im.getBoundingClientRect();
    const x0 = Math.max(0, r.left), y0 = Math.max(0, r.top), x1 = Math.min(W, r.right), y1 = Math.min(H, r.bottom);
    if (x1 <= x0 || y1 <= y0) continue;
    const src = (im.currentSrc || im.src || im.dataset.src || el.dataset.asset || '').split('/').slice(-2).join('/');
    out.push({id: el.dataset.id || '', src, a: +a.toFixed(3), box: [+(x0/W).toFixed(4), +(y0/H).toFixed(4), +(x1/W).toFixed(4), +(y1/H).toFixed(4)],
              full: [+(r.left/W).toFixed(4), +(r.top/H).toFixed(4), +(r.width/W).toFixed(4), +(r.height/H).toFixed(4)]});
  }
  return out; }"""


def capture(root, t0, t1, outdir, step=1, reuse=True):
    """Every frame of [t0,t1] from the real player (same page/route as capture2.py) + DOM visible-node probe."""
    root = pathlib.Path(root).resolve()
    sysdir = root.parent.parent
    fdir = pathlib.Path(outdir) / 'frames'; fdir.mkdir(parents=True, exist_ok=True)
    meta_p = pathlib.Path(outdir) / 'dom2.json'   # dom.json = pre-visibility-fix probe, ignore
    spec0 = json.load(open(root)); fps = spec0.get('fps', 30)
    frames = list(range(int(round(t0 * fps)), int(round(t1 * fps)) + 1, step))
    if reuse and meta_p.exists():
        dom = json.load(open(meta_p))
        if all((fdir / f'{f:05d}.jpg').exists() for f in frames) and all(str(f) in dom for f in frames):
            return fps, frames, dom
    sys.path.insert(0, VB); sys.path.insert(0, str(sysdir / 'capture'))
    import vb_slice, scene_include
    sp, _st = vb_slice.write_slice(str(root), 'motion', [frames[0], frames[-1]], pad_s=1.0)
    # vb_slice can prune a node an ab_region names (live 9eddaca: AB-U2-1 -> u2-twice-pulse-b013) and the player then
    # refuses the scene. The motion check judges the default (A) picture, which is the base film without regions, so the
    # slice drops ab_regions (B variants are checked by running on a tree with B applied).
    _sj = json.load(open(sp))
    if _sj.pop('ab_regions', None) is not None:
        json.dump(_sj, open(sp, 'w'), separators=(',', ':')); print('  slice: ab_regions dropped (judging default A)', flush=True)
    scene = pathlib.Path(sp).resolve()
    spec = scene_include.load(scene)
    allowed = set(scene_include.fragment_files(scene)) | {(scene.parent / v['src'].split('?')[0]).resolve()
               for v in (spec.get('assets') or {}).values() if isinstance(v, dict) and v.get('src')}
    scene_url = '/' + scene.relative_to(sysdir).as_posix()
    ORIGIN = 'https://scene.local'
    import mimetypes

    def serve(route):
        path = unquote(urlparse(route.request.url).path)
        f = (sysdir / path.lstrip('/')).resolve()
        if not ((sysdir in f.parents and f.is_file()) or f in allowed):
            f = pathlib.Path(path).resolve()
        if ((sysdir in f.parents) or f in allowed) and f.is_file():
            route.fulfill(status=200, body=f.read_bytes(), headers={'content-type': mimetypes.guess_type(str(f))[0] or 'application/octet-stream'})
        else:
            route.fulfill(status=404, body='not found')

    from playwright.sync_api import sync_playwright
    chrome = os.environ.get('CHROME_BIN') or ('/opt/hatch/bin/hatch-chromium-sandbox' if os.path.exists('/opt/hatch/bin/hatch-chromium-sandbox') else None)
    lk = open(os.path.join(VB, 'capture.lock'), 'w')
    w = time.time(); fcntl.flock(lk, fcntl.LOCK_EX); print(f'capture lock after {time.time()-w:.0f}s', flush=True)
    dom = json.load(open(meta_p)) if meta_p.exists() else {}
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=chrome, args=['--no-sandbox', '--disable-dev-shm-usage', '--force-color-profile=srgb', '--disable-gpu'])
            W, H = spec['size']
            page = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
            page.route(ORIGIN + '/**', serve)
            page.goto(f'{ORIGIN}/compiler/v2/player.html?capture=1&scene={scene_url}', timeout=180000)
            page.wait_for_function('window.museReady || window.museError', timeout=900000)
            if page.evaluate('window.museError || null'):
                raise SystemExit('scene error: ' + page.evaluate('window.museError'))
            BATCH = """async (fs) => { const out = {};
              for (const f of fs) { await window.museFilm.renderFrame(f); out[f] = (%s)(); } return out; }""" % DOM_PROBE
            todo = [f for f in frames if not (reuse and str(f) in dom and (fdir / f'{f:05d}.jpg').exists())]
            shots = [f for f in todo if not (reuse and (fdir / f'{f:05d}.jpg').exists())]
            probe_only = [f for f in todo if f not in shots]
            print(f'  capture: {len(frames)} frames, {len(shots)} to screenshot, {len(probe_only)} probe-only', flush=True)
            for k in range(0, len(probe_only), 60):
                chunk = probe_only[k:k + 60]
                dom.update(page.evaluate(BATCH, chunk)); json.dump(dom, open(meta_p, 'w'))
                print(f'  probed {chunk[-1]} ({k + len(chunk)}/{len(probe_only)})', flush=True)
            for i, f in enumerate(shots):
                fp = fdir / f'{f:05d}.jpg'
                page.evaluate('f => window.museFilm.renderFrame(f)', f)
                for _try in range(4):
                    try:
                        fp.write_bytes(page.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H}, type='jpeg',
                                                       quality=88, timeout=120000)); break
                    except Exception as e:   # warp frames can stall a screenshot; re-render and retry
                        print(f'  frame {f} screenshot retry {_try+1}: {type(e).__name__}', flush=True)
                        page.evaluate('f => window.museFilm.renderFrame(f)', f)
                else: raise SystemExit(f'frame {f}: screenshot failed 4x')
                dom[str(f)] = page.evaluate(DOM_PROBE)
                if i % 30 == 0:
                    json.dump(dom, open(meta_p, 'w')); print(f'  shot {f} ({i+1}/{len(shots)})', flush=True)
            json.dump(dom, open(meta_p, 'w'))
            b.close()
    finally:
        fcntl.flock(lk, fcntl.LOCK_UN); lk.close()
        os.path.exists(sp) and os.unlink(sp)
    json.dump(dom, open(meta_p, 'w'))
    return fps, frames, dom


# ---------------------------------------------------------------- analysis
def load_gray(p, scale):
    import cv2
    im = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
    if scale != 1.0: im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return im


def global_motion(a, b, orb, bf):
    """prev a -> b: (dx, dy, scale, rot, residual, method). dx/dy in px of the analysed image, about image centre."""
    import cv2, numpy as np
    h, w = a.shape
    M, meth = None, 'orb'
    ka, da = orb.detectAndCompute(a, None); kb, db = orb.detectAndCompute(b, None)
    if da is not None and db is not None and len(ka) >= 12 and len(kb) >= 12:
        m = bf.match(da, db)
        if len(m) >= 10:
            pa = np.float32([ka[x.queryIdx].pt for x in m]); pb = np.float32([kb[x.trainIdx].pt for x in m])
            M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=2.0, maxIters=3000, confidence=0.995)
            if M is not None and (inl is None or inl.sum() < 8): M = None
    if M is None:
        meth = 'phase'
        (sx, sy), resp = cv2.phaseCorrelate(np.float32(a), np.float32(b))
        M = np.float32([[1, 0, sx], [0, 1, sy]])
    s = float(math.hypot(M[0, 0], M[1, 0])); rot = float(math.degrees(math.atan2(M[1, 0], M[0, 0])))
    c = np.float32([w / 2, h / 2]); cm = M[:, :2] @ c + M[:, 2]
    dx, dy = float(cm[0] - c[0]), float(cm[1] - c[1])
    warped = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    res = float(np.mean(cv2.absdiff(warped, b)))
    raw = float(np.mean(cv2.absdiff(a, b)))
    return dx, dy, s, rot, res, raw, meth


def local_med(vals, i, k=LOCAL):
    import numpy as np
    lo, hi = max(0, i - k), min(len(vals), i + k + 1)
    w = [abs(v) for j, v in enumerate(vals[lo:hi], lo) if j != i]
    return float(np.median(w)) if w else 0.0


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    ar = lambda r: max(0, r[2] - r[0]) * max(0, r[3] - r[1])
    u = ar(a) + ar(b) - inter
    return inter / u if u > 0 else 0.0, inter / max(1e-9, min(ar(a), ar(b)))


def picture_set(nodes):
    keep = []
    for n in nodes:
        b = n['box']
        if n['src'] and n['a'] > VIS_A and (b[2] - b[0]) * (b[3] - b[1]) > MIN_AREA:
            keep.append(n)
    return keep


def analyse(fps, frames, dom, outdir, moves, scale=0.5, tracks=()):
    import cv2, numpy as np
    fdir = pathlib.Path(outdir) / 'frames'
    orb = cv2.ORB_create(1500); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    rows, prev = [], None
    for f in frames:
        g = load_gray(fdir / f'{f:05d}.jpg', scale)
        # picture centroid: centre of mass of what differs from the frame's background level (subject, not set)
        wgt = np.clip(np.abs(g.astype(np.float32) - float(np.median(g))) - 8, 0, None)
        tot = wgt.sum()
        cy, cx = (np.average(np.arange(g.shape[0]), weights=wgt.sum(1)), np.average(np.arange(g.shape[1]), weights=wgt.sum(0))) if tot > 0 else (g.shape[0] / 2, g.shape[1] / 2)
        if prev is None:
            rows.append({'f': f, 't': f / fps, 'dx': 0, 'dy': 0, 's': 1, 'rot': 0, 'res': 0, 'raw': 0, 'm': '-', 'cx': cx / scale, 'cy': cy / scale})
        else:
            dx, dy, s, rot, res, raw, m = global_motion(prev, g, orb, bf)
            rows.append({'f': f, 't': round(f / fps, 4), 'dx': dx / scale, 'dy': dy / scale, 's': s, 'rot': rot, 'res': res, 'raw': raw, 'm': m, 'cx': cx / scale, 'cy': cy / scale})
        prev = g
    # node centres from DOM (picture nodes)
    for r in rows:
        ps = picture_set(dom.get(str(r['f']), []))
        r['pics'] = sorted({n['src'] or n['id'] for n in ps})
        r['nodes'] = {(n['id'] or n['src']): n for n in ps}
    findings = []
    in_move = lambda t: next((m for m in moves if m[0] <= t <= m[1]), None)
    disp = [math.hypot(r['dx'], r['dy']) for r in rows]
    lsc = [math.log(max(1e-6, r['s'])) for r in rows]
    res = [r['res'] for r in rows]
    for i, r in enumerate(rows[1:], 1):
        mv = in_move(r['t'])
        md, ml, mr = local_med(disp, i), local_med(lsc, i), local_med(res, i)
        why = []
        if disp[i] > max(JUMP_FLOOR_PX, JUMP_K * md): why.append(f'displacement {disp[i]:.1f}px vs local {md:.1f}')
        if abs(lsc[i]) > max(JUMP_FLOOR_LS, JUMP_K * ml): why.append(f'scale step {r["s"]:.3f} vs local {math.exp(ml):.3f}')
        if res[i] > max(RES_FLOOR, RES_K * mr): why.append(f'picture changed (residual {res[i]:.1f} vs local {mr:.1f})')
        if why:
            findings.append({'kind': 'J', 't': r['t'], 'f': r['f'], 'move': mv[2] if mv else None, 'what': '; '.join(why),
                             'fail': bool(mv)})
    # jerk: the velocity itself jumps (start/stop/oscillation), scale counted as movement of the frame edge
    EDGE = 640.0
    vel = [(r['dx'], r['dy'], math.log(max(1e-6, r['s'])) * EDGE) for r in rows]
    jerk = [0.0] + [math.dist(vel[i], vel[i - 1]) for i in range(1, len(vel))]
    for i in range(2, len(rows)):
        mv = in_move(rows[i]['t'])
        mj = local_med(jerk, i)
        if jerk[i] > max(JERK_FLOOR, JERK_K * mj):
            r = rows[i]
            findings.append({'kind': 'J', 't': r['t'], 'f': r['f'], 'move': mv[2] if mv else None, 'fail': bool(mv),
                             'what': f'motion changed abruptly (velocity step {jerk[i]:.1f}px vs local {mj:.1f}; '
                                     f'dx {vel[i-1][0]:+.1f}->{vel[i][0]:+.1f}, zoom {vel[i-1][2]/EDGE*100:+.2f}%->{vel[i][2]/EDGE*100:+.2f}%/frame)'})
    # zoom reversal inside a move: zoom in then out (or out then in) = back and forth
    for mv in moves:
        idx = [i for i, r in enumerate(rows) if mv[0] <= r['t'] <= mv[1]]
        if len(idx) < 2 * REV_SMOOTH: continue
        lv = np.array([math.log(max(1e-6, rows[i]['s'])) for i in idx])
        sl = np.convolve(lv, np.ones(REV_SMOOTH) / REV_SMOOTH, mode='same')
        sign, last = 0, None
        for j, v in enumerate(sl):
            sg = 1 if v > ZREV else (-1 if v < -ZREV else 0)
            if sg == 0: continue
            if sign and sg != sign:
                r = rows[idx[j]]
                findings.append({'kind': 'Z', 't': r['t'], 'f': r['f'], 'move': mv[2], 'fail': True,
                                 'what': f'zoom reversed {"in->out" if sg < 0 else "out->in"} ({sl[last]*100:+.2f}% -> {v*100:+.2f}%/frame)'})
            sign, last = sg, j
    # reversal of horizontal motion inside a move (global picture motion)
    for mv in moves:
        idx = [i for i, r in enumerate(rows) if mv[0] <= r['t'] <= mv[1]]
        if len(idx) < 2 * REV_SMOOTH: continue
        vx = np.array([rows[i]['dx'] for i in idx])
        k = np.ones(REV_SMOOTH) / REV_SMOOTH; sv = np.convolve(vx, k, mode='same')
        sign, last_i, run_max = 0, None, 0.0
        for j, v in enumerate(sv):
            sg = 1 if v > REV_PX else (-1 if v < -REV_PX else 0)
            if sg == 0: continue
            if sign and sg != sign:
                r = rows[idx[j]]
                findings.append({'kind': 'R', 't': r['t'], 'f': r['f'], 'move': mv[2], 'fail': True,
                                 'what': f'camera/picture horizontal motion reversed {"right->left" if sg < 0 else "left->right"} ({sv[last_i]:+.1f} -> {v:+.1f} px/frame)'})
            sign, last_i = sg, j
    # picture-centroid reversal inside a move: the subject travels one way, then back (Hadi: "left and right")
    for mv in moves:
        idx = [i for i, r in enumerate(rows) if mv[0] <= r['t'] <= mv[1]]
        if len(idx) < 2 * REV_SMOOTH: continue
        cxs = np.array([rows[i]['cx'] for i in idx])
        vel = np.convolve(np.diff(cxs), np.ones(REV_SMOOTH) / REV_SMOOTH, mode='same')
        sign, last, extreme, fired_at = 0, None, None, None
        for j, v in enumerate(vel):
            sg = 1 if v > CREV_PX else (-1 if v < -CREV_PX else 0)
            if sg == 0: continue
            if extreme is None: extreme = cxs[j]
            if sign and sg != sign:
                # reversal fires when the centre has actually travelled back past the extreme (not at the sign flip)
                if abs(cxs[j] - extreme) > CREV_TRAVEL and fired_at != extreme:
                    r = rows[idx[min(j + 1, len(idx) - 1)]]
                    findings.append({'kind': 'R', 't': r['t'], 'f': r['f'], 'move': mv[2], 'fail': True,
                                     'what': f'picture centre reversed {"right->left" if sg < 0 else "left->right"} '
                                             f'(centroid x {extreme:.0f} -> {cxs[j]:.0f}px, velocity {vel[last]:+.1f} -> {v:+.1f} px/frame)'})
                    fired_at = extreme; sign, extreme = sg, cxs[j]
            else:
                sign = sg
                extreme = max(extreme, cxs[j]) if sg > 0 else min(extreme, cxs[j])
            last = j
    # SUBJECT-scoped S/D/R from the player DOM (whole-DOM rules fail legitimate layering: review MOTION-CHECKER-CALIB)
    for mv in moves:
        idx = [i for i, r in enumerate(rows) if mv[0] <= r['t'] <= mv[1]]
        subj = list(mv[3]) if len(mv) > 3 and mv[3] else list(tracks)
        if not subj:   # default subject: largest picture node present in most of the move
            score = {}
            for i in idx:
                for k, n in rows[i]['nodes'].items():
                    score[k] = score.get(k, 0) + n['full'][2] * n['full'][3]
            subj = [max(score, key=score.get)] if score else []
        rows_subj = subj
        prev_src = None
        for i in idx:
            r = rows[i]
            present = {k: r['nodes'][k] for k in subj if k in r['nodes']}
            if present:
                main = max(present.values(), key=lambda n: n['a'] * n['full'][2] * n['full'][3])
                if prev_src is not None and main['src'] != prev_src:
                    findings.append({'kind': 'S', 't': r['t'], 'f': r['f'], 'move': mv[2], 'fail': True,
                                     'what': f'subject picture swapped {prev_src} -> {main["src"]} (node {main["id"]})'})
                prev_src = main['src']
            elif prev_src is not None:
                findings.append({'kind': 'S', 't': r['t'], 'f': r['f'], 'move': mv[2], 'fail': True,
                                 'what': f'subject picture vanished mid-move ({prev_src} -> nothing: replaced by other layers)'})
                prev_src = None
            # D: another picture sitting where the subject is, at the subject's scale, both clearly visible
            for k, A in present.items():
                if A['a'] < DOUBLE_A: continue
                for B in r['nodes'].values():
                    if B['id'] not in subj or B['src'] == A['src'] or B['a'] < DOUBLE_A: continue   # subject vs subject only
                    u, _c = iou(A['box'], B['box'])
                    if u > DOUBLE_IOU:
                        findings.append({'kind': 'D', 't': r['t'], 'f': r['f'], 'move': mv[2], 'fail': True,
                                         'what': f'two pictures of the subject at once: {A["src"]} ({k}, a={A["a"]}) + '
                                                 f'{B["src"]} ({B["id"]}, a={B["a"]}) IoU={u:.2f}'})
        # subject centre reversal, smoothed (left and right), + centre jump
        for tid in subj:
            pts = [(rows[i]['t'], (rows[i]['nodes'][tid]['full'][0] + rows[i]['nodes'][tid]['full'][2] / 2) * 1280)
                   for i in idx if tid in rows[i]['nodes']]
            if len(pts) < 2 * REV_SMOOTH: continue
            vx = np.diff([x for _t, x in pts])
            sv = np.convolve(vx, np.ones(REV_SMOOTH) / REV_SMOOTH, mode='same')
            sign, last = 0, None
            for j, v in enumerate(sv):
                sg = 1 if v > REV_PX else (-1 if v < -REV_PX else 0)
                if sg == 0: continue
                if sign and sg != sign:
                    t = pts[min(j + 1, len(pts) - 1)][0]
                    findings.append({'kind': 'R', 't': t, 'f': int(round(t * fps)), 'move': mv[2], 'fail': True,
                                     'what': f'subject {tid} centre reversed {"right->left" if sg < 0 else "left->right"} '
                                             f'({sv[last]:+.1f} -> {v:+.1f} px/frame)'})
                sign, last = sg, j
    findings = collapse(findings, fps)
    return rows, findings


def collapse(findings, fps, gap_s=0.25):
    """Merge same-kind findings closer than gap_s (one jump spread over 2 frames = one event)."""
    out = []
    for f in sorted(findings, key=lambda x: (x['kind'], x['t'])):
        if out and out[-1]['kind'] == f['kind'] and f['t'] - out[-1]['t_end'] <= gap_s and out[-1]['move'] == f['move']:
            out[-1]['t_end'] = f['t']; out[-1]['n'] += 1; continue
        f = dict(f); f['t_end'] = f['t']; f['n'] = 1; out.append(f)
    return sorted(out, key=lambda x: x['t'])


# ---------------------------------------------------------------- outputs
def plot(rows, findings, moves, path):
    from PIL import Image, ImageDraw
    W, H, P = 1600, 900, 60
    im = Image.new('RGB', (W, H), (250, 250, 250)); d = ImageDraw.Draw(im)
    t0, t1 = rows[0]['t'], rows[-1]['t']
    X = lambda t: P + (t - t0) / max(1e-9, t1 - t0) * (W - 2 * P)
    panels = [('dx px/frame (horizontal)', [r['dx'] for r in rows]), ('dy px/frame', [r['dy'] for r in rows]),
              ('scale step %', [(r['s'] - 1) * 100 for r in rows]), ('residual (content change)', [r['res'] for r in rows]),
              ('visible pictures', [len(r['pics']) for r in rows])]
    ph = (H - 2 * P) / len(panels)
    for k, (name, vals) in enumerate(panels):
        y0 = P + k * ph; y1 = y0 + ph - 12
        for m in moves: d.rectangle([X(m[0]), y0, X(m[1]), y1], fill=(225, 238, 255))
        lo, hi = min(vals + [0]), max(vals + [0]); hi = hi if hi > lo else lo + 1
        Y = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0)
        d.line([P, Y(0), W - P, Y(0)], fill=(180, 180, 180))
        d.line([(X(r['t']), Y(v)) for r, v in zip(rows, vals)], fill=(30, 30, 30), width=2)
        d.text((P + 4, y0 + 2), f'{name}  [{lo:.1f} .. {hi:.1f}]', fill=(0, 0, 0))
        for f in findings:
            col = {'J': (220, 30, 30), 'R': (230, 120, 0), 'Z': (200, 160, 0), 'S': (140, 0, 200), 'D': (0, 140, 60)}[f['kind']]
            if not f['fail']: col = (160, 160, 160)
            d.line([X(f['t']), y0, X(f['t']), y1], fill=col, width=2)
    for s in range(int(t0), int(t1) + 1):
        d.text((X(s) - 8, H - P + 8), f'{s}', fill=(0, 0, 0))
    d.text((P, 10), 'red=jump  orange=left/right reversal  yellow=zoom in/out reversal  purple=asset swap  green=two pictures at once  grey=outside declared move  blue band=declared continuous move', fill=(0, 0, 0))
    im.save(path)


def strips(rows, findings, outdir, fps):
    from PIL import Image, ImageDraw
    fdir = pathlib.Path(outdir) / 'frames'; have = {r['f'] for r in rows}; paths = []
    for f in [x for x in findings if x['fail']][:30]:
        fs = [f['f'] + k for k in (-3, -1, 0, 1, 3) if f['f'] + k in have]
        ims = [Image.open(fdir / f'{x:05d}.jpg').convert('RGB').resize((384, 216)) for x in fs]
        st = Image.new('RGB', (384 * len(ims), 240), (0, 0, 0)); d = ImageDraw.Draw(st)
        for k, (x, im) in enumerate(zip(fs, ims)):
            st.paste(im, (384 * k, 24)); d.text((384 * k + 4, 4), f'{x / fps:.3f}s f{x}', fill=(255, 255, 0))
        p = pathlib.Path(outdir) / f'strip-{f["kind"]}-{f["t"]:.2f}.jpg'; st.save(p, quality=85); paths.append(str(p))
    return paths


def run(a):
    moves = []
    for m in a.move:
        p = m.split(':'); moves.append((float(p[0]), float(p[1]), p[2] if len(p) > 2 else f'{p[0]}-{p[1]}',
                                        p[3].split(',') if len(p) > 3 and p[3] else []))
    os.makedirs(a.outdir, exist_ok=True)
    fps, frames, dom = capture(a.root, a.t0, a.t1, a.outdir, a.fps_step, a.reuse)
    rows, findings = analyse(fps, frames, dom, a.outdir, moves, a.scale, a.track or a.subject)
    plot(rows, findings, moves, os.path.join(a.outdir, 'plot.png'))
    sp = strips(rows, findings, a.outdir, fps)
    verdict = {}
    for m in moves:
        fl = [f for f in findings if f['move'] == m[2] and f['fail']]
        verdict[m[2]] = {'range': [m[0], m[1]], 'pass': not fl, 'fails': len(fl),
                         'by_kind': {k: sum(1 for f in fl if f['kind'] == k) for k in 'JRZSD'}}
    out = {'root': os.path.abspath(a.root), 'window': [a.t0, a.t1], 'fps': fps, 'frames': len(frames),
           'moves': verdict, 'pass': all(v['pass'] for v in verdict.values()), 'findings': findings,
           'per_frame': [{k: v for k, v in r.items() if k != 'nodes'} for r in rows], 'strips': sp,
           'thresholds': dict(JUMP_K=JUMP_K, JUMP_FLOOR_PX=JUMP_FLOOR_PX, JUMP_FLOOR_LS=JUMP_FLOOR_LS, RES_K=RES_K,
                              RES_FLOOR=RES_FLOOR, REV_PX=REV_PX, VIS_A=VIS_A, DOUBLE_IOU=DOUBLE_IOU)}
    json.dump(out, open(os.path.join(a.outdir, 'motion.json'), 'w'), indent=1)
    with open(os.path.join(a.outdir, 'report.md'), 'w') as f:
        f.write(f'# motion_check {a.root}\nwindow {a.t0}-{a.t1}s, {len(frames)} frames @ {fps}/{a.fps_step}\n\n')
        for k, v in verdict.items(): f.write(f'- move {k} {v["range"]}: {"PASS" if v["pass"] else "FAIL"} {v["by_kind"]}\n')
        f.write('\n| t (s) | kind | in move | what |\n|---|---|---|---|\n')
        for x in findings:
            f.write(f'| {x["t"]:.3f}{"–%.3f" % x["t_end"] if x["t_end"] != x["t"] else ""} | {x["kind"]} | {x["move"] or "-"} | {x["what"]} |\n')
    print(json.dumps({'pass': out['pass'], 'moves': verdict, 'findings': len(findings)}))
    return 0 if out['pass'] else 1


# ---------------------------------------------------------------- selftest (synthetic, no player)
def selftest():
    """Planted both ways: a smooth eased zoom+pan PASSes; the same with a 2-frame horizontal jump, a left/right
    wobble, a zoom in/out reversal, an asset swap and a double image FAILs on exactly those kinds."""
    import numpy as np, cv2, tempfile
    rng = np.random.default_rng(1)
    base = (rng.random((900, 1600)) * 255).astype(np.uint8); base = cv2.GaussianBlur(base, (0, 0), 3)
    for _ in range(300):
        cv2.circle(base, (int(rng.integers(0, 1600)), int(rng.integers(0, 900))), int(rng.integers(4, 30)), int(rng.integers(0, 255)), -1)

    def render(n, bad):
        d = tempfile.mkdtemp(prefix='motion-selftest-'); fd = pathlib.Path(d) / 'frames'; fd.mkdir()
        dom = {}
        for i in range(n):
            u = i / (n - 1); e = u * u * (3 - 2 * u)
            s = 1 + 0.5 * e; cx = 800 + 120 * e; cy = 450
            if bad and 30 <= i < 32: cx += 40              # J jump
            if bad and 40 <= i < 56: k = i - 40; s -= 0.012 * (k if k < 8 else 16 - k)   # Z zoom out then back in
            if bad and 60 <= i < 75: cx += 25 * math.sin((i - 60) / 15 * 2 * math.pi) * 3  # R wobble
            M = cv2.getRotationMatrix2D((cx, cy), 0, s); M[0, 2] += 640 - cx; M[1, 2] += 360 - cy
            fr = cv2.warpAffine(base, M, (1280, 720))
            cv2.imwrite(str(fd / f'{i:05d}.jpg'), fr)
            nodes = [{'id': 'obj', 'src': 'a/obj.png', 'a': 1.0, 'box': [0.1, 0.1, 0.9, 0.9], 'full': [0.1, 0.1, 0.8, 0.8]}]
            if bad and i >= 85: nodes[0]['src'] = 'a/obj-other.png'               # S swap
            if bad and 95 <= i < 100: nodes.append({'id': 'obj2', 'src': 'a/obj-b.png', 'a': 0.5, 'box': [0.12, 0.1, 0.9, 0.9], 'full': [0.12, 0.1, 0.78, 0.8]})  # D
            dom[str(i)] = nodes
        return d, dom
    ok = True
    for bad in (False, True):
        d, dom = render(110, bad)
        rows, fnd = analyse(1, list(range(110)), dom, d, [(0, 109, 'move', ['obj', 'obj2'])], 0.5)
        kinds = {f['kind'] for f in fnd if f['fail']}
        exp = {'J', 'R', 'Z', 'S', 'D'} if bad else set()
        good = kinds == exp if not bad else exp <= kinds
        print(f'selftest {"planted" if bad else "smooth "}: fail kinds={sorted(kinds)} expected={sorted(exp)} -> {"ok" if good else "WRONG"}')
        if bad:
            jt = [f['t'] for f in fnd if f['kind'] == 'J']
            near = any(29 <= t <= 33 for t in jt)
            print(f'  jump found at planted frame 30-32: {near} ({jt})'); good = good and near
        ok = ok and good
    print('SELFTEST', 'PASS' if ok else 'FAIL'); return 0 if ok else 1


if __name__ == '__main__':
    if '--selftest' in sys.argv: sys.exit(selftest())
    ap = argparse.ArgumentParser()
    ap.add_argument('root'); ap.add_argument('t0', type=float); ap.add_argument('t1', type=float); ap.add_argument('outdir')
    ap.add_argument('--move', action='append', default=[]); ap.add_argument('--fps-step', type=int, default=1)
    ap.add_argument('--scale', type=float, default=0.5); ap.add_argument('--track', action='append', default=[]); ap.add_argument('--subject', action='append', default=[], help='subject node id(s); same as --track')
    ap.add_argument('--no-reuse', dest='reuse', action='store_false')
    a = ap.parse_args()
    try: sys.exit(run(a))
    except SystemExit: raise
    except Exception as e:
        import traceback; traceback.print_exc(); sys.exit(2)
