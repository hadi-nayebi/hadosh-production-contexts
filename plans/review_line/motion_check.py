#!/usr/bin/env python3
"""motion_check.py — MOTION CONTINUITY check (gate G9-motion). Video-agnostic: knows only muse-scene/2 + player v2.

Why (Hadi 2026-12-20 13:59): our reviews judged still frames and could not see that the U4->U5 zoom
"jumps in five locations ... left and right" and "introduces two images". A move can only be judged
frame by frame. This captures EVERY frame of a window from the real player and measures it.

usage (run with ~/workspace/tools/venv-capture/bin/python — needs playwright, cv2, numpy, PIL):
  motion_check.py ROOT_SCENE T0 T1 OUTDIR [--move A:B[:label]]... [--fps-step 1] [--scale 0.5]
                  [--subject NODE_ID]... [--handover FROM:TO:T[:TOL]]... [--reuse]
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
  S  swap       SUBJECT-scoped: the subject's picture changes inside the move (a different image replaces the object =
                object switch, incl. crossfades), or it vanishes mid-move (pops away, or flickers off and back).
                Not a swap: a sequence node advancing its frames or an atlas changing pose (one object, identity =
                node); a hand-over between two declared subject nodes at a declared time (--handover / MOVES.json
                "handover"); a subject that FADES below EXIT_A and leaves for good before the move ends (an exit).
  D  double     two pictures at once, two ways:
                DOM - any UNDECLARED picture node drawn over the subject (declared subject parts are one object), mostly inside its box, whose
                OPAQUE area (alpha coverage, from the probe or the asset file; unknown = opaque) is >= DOUBLE_FRAC of the
                subject box. Full-frame set layers and layers behind the subject are layering, never a double.
                PIXELS - a floating picture region on a quiet backdrop whose straight-edged outline splits into two
                convex print-like quads, held >= PIX_RUN frames: catches a second print baked into one bitmap, which no
                DOM rule can see (a lit patch inside ONE photo has a ragged outline on a busy backdrop and does not fire).
                Highlights are not pictures: a soft-edged overlay (glow/halo/shadow, SOFT_MIN) or an additive/lighten
                blend over the subject is lighting, never a double.
  Subject = --subject NODE_ID (repeatable) or MOVES.json "subject": [ids] (only the moving object: never its label
  overlays); default = the largest picture node present for most of the move. The DOM probe reads every node kind the
  player draws: image (<img>), sequence (N <img>, current one shown), views, atlas (CSS background sheet).
  Flat frames (gray stddev < TEX_MIN, a fade to/from void) give no motion, so a legitimate fade is not a jump.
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
TEX_MIN = 6.0                                             # frame gray stddev below this = flat (fade to/from black): motion is unmeasurable, not a jump
DOUBLE_FRAC, DOUBLE_INSIDE, FULLFRAME = 0.10, 0.5, 0.90   # DOM double: opaque area of the other picture >= this share of the subject box, mostly inside it; full-frame layers are set
PIX_DIFF, PIX_MIN_AREA, PIX_FILL, PIX_SOLID, PIX_DEPTH, PIX_RUN = 20, 0.015, 0.55, 0.90, 0.20, 6   # pixel double (two prints in one bitmap)
# pixel double, R4 (review MOTION-CHECKER-CALIB-R3 major 1: a lit patch of ONE faded photo, U5 s1c 344.10 s, read as two
# prints): the region must sit on a quiet backdrop (std of everything outside it <= PIX_BG_STD: a void, not a photo) AND
# its outline must be a straight-edged polygon (<= PIX_MAX_V vertices, area within PIX_POLY_FIT of the outline) that one
# chord between reflex corners cuts into two convex print-like pieces (solidity >= PIX_PIECE_SOLID, each >= PIX_PIECE_MIN
# of the area). Each guard alone rejects the s1c photo; together they keep the live two-image span (9824-9864).
PIX_POLY_EPS, PIX_POLY_FIT, PIX_MAX_V, PIX_PIECE_SOLID, PIX_PIECE_MIN, PIX_BG_STD = (0.015, 0.02, 0.03), 0.07, 12, 0.85, 0.12, 5.5
# highlight overlays (R3 minor m1): a soft-edged picture (share of partly transparent pixels among its visible pixels
# >= SOFT_MIN: glow, halo, shadow) or one drawn with an additive/lighten blend lights the subject, it is not a second
# picture of it. Unknown softness = a print (fail closed).
SOFT_MIN, LIGHT_BLENDS = 0.5, ('screen', 'lighten', 'plus-lighter', 'color-dodge', 'overlay', 'soft-light', 'hard-light')
EXIT_A = 0.35                                             # a subject that fades below this before it disappears has EXITED (not vanished)
HANDOVER_TOL = 0.25                                       # s: a declared handover between two subject nodes may happen within this of its time
ZREV = 0.0015                                             # zoom reversal: smoothed log-scale velocity both sides > this per frame


# ---------------------------------------------------------------- capture
DOM_PROBE = """() => {
  // Every visible picture node, read the way the player draws it (player v2 build()):
  //  image    one <img> child                         -> kind 'image'
  //  sequence N <img> children, only the current one display:block (one object, frame by frame) -> kind 'seq'
  //  views    N absolutely positioned <img> stills (blend may show 2)                            -> kind 'views'
  //  atlas    no <img>: CSS background-image sheet on the .n div itself                          -> kind 'atlas'
  // cov = share of the image's pixels that are opaque (alpha > 127), measured once per src, so a transparent
  // full-frame label/arrow overlay is not mistaken for a second picture.
  const W = innerWidth, H = innerHeight, out = []; window.__mcCov = window.__mcCov || {};
  const cov = im => { const k = im.currentSrc || im.src; if (!k) return null; if (k in window.__mcCov) return window.__mcCov[k];
    let v = null; try { const c = document.createElement('canvas'); c.width = c.height = 48; const x = c.getContext('2d');
      x.drawImage(im, 0, 0, 48, 48); const d = x.getImageData(0, 0, 48, 48).data; let s = 0;
      let vis = 0, part = 0;
      for (let i = 3; i < d.length; i += 4) { s += d[i] > 127 ? 1 : 0; if (d[i] > 12) { vis++; if (d[i] < 243) part++; } }
      v = [+(s / 2304).toFixed(3), vis ? +(part / vis).toFixed(3) : 0]; } catch (e) { v = null; }
    return (window.__mcCov[k] = v); };
  // soft = share of partly transparent pixels among visible ones (a glow/halo is mostly soft edge, a print is not)
  const blendOf = e => { while (e && e !== document.body) { const b = getComputedStyle(e).mixBlendMode; if (b && b !== 'normal') return b; e = e.parentElement; } return 'normal'; };
  const alpha = e => { let a = 1; while (e && e !== document.body) { const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden') return -1; a *= parseFloat(cs.opacity || '1'); e = e.parentElement; } return a; };
  let z = 0;
  for (const el of document.querySelectorAll('.n')) {
    z++;
    const kids = [...el.children].filter(c => c.tagName === 'IMG' || c.tagName === 'VIDEO' || c.tagName === 'CANVAS');
    const imgs = kids.filter(c => c.tagName === 'IMG');
    let im = null, kind = 'image', src = '';
    if (kids.length) {
      const shown = kids.filter(c => getComputedStyle(c).display !== 'none' && c.getClientRects().length);
      if (!shown.length) continue;
      const ar = c => { const r = c.getBoundingClientRect(); return r.width * r.height; };
      im = shown.reduce((b, c) => ar(c) > ar(b) ? c : b);
      if (imgs.length > 1) kind = imgs.some(c => c.style.position === 'absolute') ? 'views' : 'seq';
      if (im.tagName === 'VIDEO') kind = 'video'; else if (im.tagName === 'CANVAS') kind = 'canvas';
      src = im.currentSrc || im.src || (im.dataset && im.dataset.src) || '';
    } else {
      const bg = getComputedStyle(el).backgroundImage, m = bg && bg !== 'none' ? bg.match(/url\\(["']?(.*?)["']?\\)/) : null;
      if (!m) continue;
      im = el; kind = 'atlas'; src = m[1];
    }
    const a = alpha(im); if (a < 0.01) continue;
    const r = im.getBoundingClientRect();
    const x0 = Math.max(0, r.left), y0 = Math.max(0, r.top), x1 = Math.min(W, r.right), y1 = Math.min(H, r.bottom);
    if (x1 <= x0 || y1 <= y0) continue;
    out.push({id: el.dataset.id || '', src: (src || el.dataset.asset || '').split('/').slice(-2).join('/'), kind, nimg: imgs.length, z,
              a: +a.toFixed(3), cov: im.tagName === 'IMG' && cov(im) ? cov(im)[0] : null, soft: im.tagName === 'IMG' && cov(im) ? cov(im)[1] : null,
              blend: blendOf(im),
              box: [+(x0/W).toFixed(4), +(y0/H).toFixed(4), +(x1/W).toFixed(4), +(y1/H).toFixed(4)],
              full: [+(r.left/W).toFixed(4), +(r.top/H).toFixed(4), +(r.width/W).toFixed(4), +(r.height/H).toFixed(4)]});
  }
  return out; }"""


def _probe_current(dom):
    """Cached DOM records from a probe older than the node-kind probe (no 'kind': sequence frames after 0 and atlas
    nodes were invisible to it) are dropped, so those frames are re-probed (frames themselves are reused)."""
    return dom if any('kind' in n for v in dom.values() for n in v) else {}


def capture(root, t0, t1, outdir, step=1, reuse=True):
    """Every frame of [t0,t1] from the real player (same page/route as capture2.py) + DOM visible-node probe."""
    root = pathlib.Path(root).resolve()
    sysdir = root.parent.parent
    fdir = pathlib.Path(outdir) / 'frames'; fdir.mkdir(parents=True, exist_ok=True)
    meta_p = pathlib.Path(outdir) / 'dom2.json'   # dom.json = pre-visibility-fix probe, ignore
    spec0 = json.load(open(root)); fps = spec0.get('fps', 30)
    frames = list(range(int(round(t0 * fps)), int(round(t1 * fps)) + 1, step))
    if reuse and meta_p.exists():
        dom = _probe_current(json.load(open(meta_p)))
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
    dom = _probe_current(json.load(open(meta_p))) if meta_p.exists() else {}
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
    if min(float(a.std()), float(b.std())) < TEX_MIN:   # flat frame (fade to/from void): no motion can be measured
        raw = float(np.mean(cv2.absdiff(a, b)))
        return 0.0, 0.0, 1.0, 0.0, raw, raw, 'flat'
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


def picture_set(nodes, asset_root=None):
    """Visible pictures. Paint order = probe 'z' (document order; older probes: list order). A node drawn beneath a
    later full-frame layer that is MEASURED opaque (probe/asset alpha >= 0.95, opacity >= 0.95) is hidden by it
    (live U5: chips/labels/room stay CSS-visible under computer/void.png) and is not on screen."""
    keep = []
    for j, n in enumerate(nodes):
        b = n['box']
        if n['src'] and n['a'] > VIS_A and (b[2] - b[0]) * (b[3] - b[1]) > MIN_AREA:
            n = dict(n); n.setdefault('z', j); keep.append(n)
    covers = [n['z'] for n in keep if area(n['box']) >= FULLFRAME and n['a'] >= 0.95
              and (coverage(n, asset_root, unknown=None) or 0) >= 0.95]
    top = max(covers) if covers else None
    return [n for n in keep if top is None or n['z'] >= top]


def area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def ident(n):
    """Picture identity. A sequence (frame-by-frame render of one object) or an atlas sheet is ONE picture whatever
    frame/pose it shows, so its identity is the node; an image/views still is identified by its asset."""
    return ('node:' + n['id']) if n.get('kind') in ('seq', 'atlas') and n.get('id') else n['src']


_COV = {}
def coverage(n, asset_root=None, unknown=1.0):
    """Opaque share of the picture (alpha > 127): probe value, else measured from the asset file found under
    asset_root by its path tail, else `unknown` (1.0 for doubles: unknown counts as opaque, fail closed)."""
    if n.get('cov') is not None: return float(n['cov'])
    key = (asset_root, n['src'])
    if key in _COV: return unknown if _COV[key] is None else _COV[key]
    v = None
    if asset_root and n['src']:
        tail = n['src'].split('?')[0]
        hits = [p for p in pathlib.Path(asset_root).rglob(pathlib.Path(tail).name) if p.as_posix().endswith(tail)]
        if hits:
            try:
                from PIL import Image
                im = Image.open(hits[0])
                v = 1.0
                if im.mode in ('RGBA', 'LA', 'PA') or 'transparency' in im.info:
                    import numpy as np
                    al = np.asarray(im.convert('RGBA').resize((96, 96)))[:, :, 3]
                    v = float((al > 127).mean())
            except Exception:
                v = None
    _COV[key] = v
    return unknown if v is None else v


_SOFT = {}
def softness(n, asset_root=None):
    """Share of partly transparent pixels (12 < alpha < 243) among visible ones: probe 'soft', else measured from the
    asset file, else None (unknown)."""
    if n.get('soft') is not None: return float(n['soft'])
    key = (asset_root, n['src'])
    if key in _SOFT: return _SOFT[key]
    v = None
    if asset_root and n['src']:
        tail = n['src'].split('?')[0]
        hits = [p for p in pathlib.Path(asset_root).rglob(pathlib.Path(tail).name) if p.as_posix().endswith(tail)]
        if hits:
            try:
                from PIL import Image
                import numpy as np
                im = Image.open(hits[0])
                if im.mode in ('RGBA', 'LA', 'PA') or 'transparency' in im.info:
                    al = np.asarray(im.convert('RGBA').resize((96, 96)))[:, :, 3]; vis = al > 12
                    v = float(((al < 243) & vis).sum() / max(1, vis.sum()))
                else:
                    v = 0.0
            except Exception:
                v = None
    _SOFT[key] = v
    return v


def highlight(n, asset_root=None):
    """A light, not a picture: additive/lighten blend, or a soft-edged overlay (glow/halo/shadow). Unknown = picture."""
    if (n.get('blend') or 'normal') in LIGHT_BLENDS: return True
    sv = softness(n, asset_root)
    return sv is not None and sv >= SOFT_MIN


def two_prints(c):
    """Outline = two print-like quads: a straight-edged polygon (few vertices, area matches the outline) that one chord
    between two reflex corners cuts into two convex pieces, each a real share of the area. A photo's lit patch has a
    ragged outline (many vertices / poor polygon fit) and fails; so does one print (no reflex corner)."""
    import cv2, numpy as np
    a = cv2.contourArea(c); per = cv2.arcLength(c, True)
    for eps in PIX_POLY_EPS:
        ap = cv2.approxPolyDP(c, eps * per, True)[:, 0, :].astype(np.float64); n = len(ap)
        if n < 6 or n > PIX_MAX_V or abs(cv2.contourArea(ap.astype(np.float32)) - a) / max(a, 1e-9) > PIX_POLY_FIT: continue
        cr = []
        for i in range(n):
            u, v = ap[i] - ap[i - 1], ap[(i + 1) % n] - ap[i]; cr.append(u[0] * v[1] - u[1] * v[0])
        maj = 1 if sum(1 for x in cr if x > 0) >= n / 2 else -1
        refl = [i for i in range(n) if cr[i] * maj < 0]
        if not 2 <= len(refl) <= 4: continue
        for x in range(len(refl)):
            for y in range(x + 1, len(refl)):
                i, j = refl[x], refl[y]; best = []
                for p in (ap[i:j + 1], np.vstack([ap[j:], ap[:i + 1]])):
                    if len(p) < 3 or len(p) > 7: break
                    p32 = p.astype(np.float32); pa = cv2.contourArea(p32); ha = cv2.contourArea(cv2.convexHull(p32))
                    if pa < PIX_PIECE_MIN * a or pa / max(ha, 1e-9) < PIX_PIECE_SOLID: break
                    best.append(pa / ha)
                if len(best) == 2: return n, round(min(best), 3)
    return None


def pixel_doubles(g):
    """Floating picture regions whose outline is two overlapping prints on a quiet backdrop:
    [(solidity, fill, notch/sqrt(area), x, y, w, h)]."""
    import cv2, numpy as np
    H, W = g.shape
    m = (np.abs(g.astype(np.int16) - float(np.median(g))) > PIX_DIFF).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    bgm = cv2.dilate(m, np.ones((9, 9), np.uint8)) == 0
    bgs = float(g[bgm].std()) if bgm.sum() > 0.2 * g.size else 1e9
    out = []
    for c in cs:
        a = cv2.contourArea(c)
        if a < PIX_MIN_AREA * H * W: continue
        x, y, w, h = cv2.boundingRect(c)
        if x <= 2 or y <= 2 or x + w >= W - 2 or y + h >= H - 2: continue
        hull = cv2.convexHull(c, returnPoints=False)
        ha = cv2.contourArea(c[hull[:, 0]]); sol = a / max(1e-9, ha); fill = a / (w * h)
        try: df = cv2.convexityDefects(c, hull)
        except cv2.error: df = None
        depth = (df.reshape(-1, 4)[:, 3].max() / 256.0) if df is not None and len(df) else 0.0
        if not (fill >= PIX_FILL and sol < PIX_SOLID and depth >= PIX_DEPTH * math.sqrt(a)): continue
        if bgs > PIX_BG_STD: continue
        tp = two_prints(c)
        if tp is None: continue
        out.append((round(sol, 3), round(fill, 2), round(depth / math.sqrt(a), 3), int(x), int(y), int(w), int(h)))
    return out


def analyse(fps, frames, dom, outdir, moves, scale=0.5, tracks=(), handovers=(), asset_root=None):
    import cv2, numpy as np
    fdir = pathlib.Path(outdir) / 'frames'
    orb = cv2.ORB_create(1500); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    rows, prev = [], None
    for f in frames:
        g = load_gray(fdir / f'{f:05d}.jpg', scale)
        # picture centroid: centre of mass of what differs from the frame's background level (subject, not set)
        wgt = np.clip(np.abs(g.astype(np.float32) - float(np.median(g))) - 8, 0, None)
        tot = wgt.sum()
        if tot > 0.2 * g.size:    # enough picture to locate (else carry the last centre: a fade must not read as travel)
            cy, cx = np.average(np.arange(g.shape[0]), weights=wgt.sum(1)), np.average(np.arange(g.shape[1]), weights=wgt.sum(0))
        else:
            cy, cx = (rows[-1]['cy'] * scale, rows[-1]['cx'] * scale) if rows else (g.shape[0] / 2, g.shape[1] / 2)
        if prev is None:
            rows.append({'f': f, 't': f / fps, 'dx': 0, 'dy': 0, 's': 1, 'rot': 0, 'res': 0, 'raw': 0, 'm': '-', 'cx': cx / scale, 'cy': cy / scale})
        else:
            dx, dy, s, rot, res, raw, m = global_motion(prev, g, orb, bf)
            rows.append({'f': f, 't': round(f / fps, 4), 'dx': dx / scale, 'dy': dy / scale, 's': s, 'rot': rot, 'res': res, 'raw': raw, 'm': m, 'cx': cx / scale, 'cy': cy / scale})
        rows[-1]['pix2'] = pixel_doubles(g)
        prev = g
    # node centres from DOM (picture nodes)
    for r in rows:
        ps = picture_set(dom.get(str(r['f']), []), asset_root)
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
        hos = [h for h in (handovers or []) if h[0] in subj and h[1] in subj]
        if not subj:   # default subject: largest picture node present in most of the move
            score = {}
            for i in idx:
                for k, n in rows[i]['nodes'].items():
                    score[k] = score.get(k, 0) + n['full'][2] * n['full'][3]
            subj = [max(score, key=score.get)] if score else []
        handover_ok = lambda fr, to, t: any(h[0] == fr and h[1] == to and abs(t - h[2]) <= h[3] for h in hos)
        # S: the subject's picture identity changes, or it vanishes mid-move. A sequence/atlas node is ONE object
        # whatever frame it shows; a declared handover between two subject nodes is not a swap; a subject that
        # fades out and does not return before the move ends has EXITED (Hadi's stretch-1 spec: "then disappears").
        prev, gap, alphas = None, None, []
        for i in idx:
            r = rows[i]
            present = {k: r['nodes'][k] for k in subj if k in r['nodes']}
            if not present:
                if prev is not None and gap is None: gap = i
                continue
            main = max(present.values(), key=lambda n: n['a'] * n['full'][2] * n['full'][3])
            cur = (ident(main), main.get('id') or main['src'], main['src'])
            if prev is not None:
                changed = cur[0] != prev[0]
                if changed and not handover_ok(prev[1], cur[1], r['t']):
                    r_at = rows[gap] if gap is not None else r
                    findings.append({'kind': 'S', 't': r_at['t'], 'f': r_at['f'], 'move': mv[2], 'fail': True,
                                     'what': (f'subject picture vanished mid-move ({prev[2]}) and was replaced by {cur[2]} (node {cur[1]})'
                                              if gap is not None else f'subject picture swapped {prev[2]} -> {cur[2]} (node {cur[1]})')})
                elif not changed and gap is not None:
                    g0 = rows[gap]
                    findings.append({'kind': 'S', 't': g0['t'], 'f': g0['f'], 'move': mv[2], 'fail': True,
                                     'what': f'subject picture vanished mid-move ({prev[2]}) and came back at {r["t"]:.3f}s (flicker)'})
                if changed: alphas = []
            prev, gap = cur, None
            alphas.append(main['a'])
        if gap is not None:   # gone and never back before the move ends: exit if it faded, swap/vanish if it popped
            g0 = rows[gap]; tail = alphas[-15:]
            faded = len(tail) >= 3 and min(tail[-3:]) <= EXIT_A and tail[0] - tail[-1] > 0.3
            if not faded:
                findings.append({'kind': 'S', 't': g0['t'], 'f': g0['f'], 'move': mv[2], 'fail': True,
                                 'what': f'subject picture vanished mid-move ({prev[2]} -> nothing, last opacity {alphas[-1]:.2f}: popped, did not fade out)'})
        # D (DOM): another picture sitting over the subject with real opaque area, both clearly visible.
        #   any picture node, declared or not; full-frame set layers and layers drawn BEHIND the subject are layering;
        #   transparent overlays (labels/arrows on a full-frame canvas) count only their opaque share (cov).
        for i in idx:
            r = rows[i]
            for k, A in ((k, r['nodes'][k]) for k in subj if k in r['nodes']):
                if A['a'] < DOUBLE_A: continue
                aA = area(A['box'])
                for B in r['nodes'].values():
                    if B is A or B['a'] < DOUBLE_A or ident(B) == ident(A): continue
                    if B.get('id') in subj: continue   # declared parts of one subject (object cut-out on its plate, hand-over pair)
                    if area(B['box']) >= FULLFRAME: continue
                    if A.get('z') is not None and B.get('z') is not None and B['z'] < A['z']: continue
                    if highlight(B, asset_root): continue   # glow/halo/shadow or additive blend: lights the subject (R3 m1)
                    inter = area([max(A['box'][0], B['box'][0]), max(A['box'][1], B['box'][1]), min(A['box'][2], B['box'][2]), min(A['box'][3], B['box'][3])])
                    if inter <= 0 or inter / max(1e-9, area(B['box'])) < DOUBLE_INSIDE: continue
                    cv = coverage(B, asset_root)
                    if inter * cv >= DOUBLE_FRAC * aA:
                        findings.append({'kind': 'D', 't': r['t'], 'f': r['f'], 'move': mv[2], 'fail': True,
                                         'what': f'two pictures at once: {B["src"]} ({B.get("id") or "-"}, a={B["a"]}, opaque {cv:.2f}) over subject '
                                                 f'{A["src"]} ({k}) covering {inter * cv / aA:.0%} of it'})
        # D (pixels): two separate prints inside one frame, even when baked into ONE bitmap (live 327.67-329.03 s, one DOM
        # node u05-p104-plate): a floating picture region whose outline is the union of two quads (concave, deep notch),
        # held for >= PIX_RUN frames. Video-agnostic: needs only the frame.
        run = []
        for i in idx + [None]:
            hit = i is not None and rows[i].get('pix2')
            if hit: run.append(i); continue
            if len(run) >= PIX_RUN:
                r0, r1 = rows[run[0]], rows[run[-1]]; h = r0['pix2'][0]
                for j in run:
                    findings.append({'kind': 'D', 't': rows[j]['t'], 'f': rows[j]['f'], 'move': mv[2], 'fail': True,
                                     'what': f'two pictures in one frame (pixels: picture outline = two overlapping prints, solidity {h[0]:.2f}, '
                                             f'notch {h[2]:.2f}; {r0["t"]:.3f}-{r1["t"]:.3f}s)'})
            run = []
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
    hos = []
    for h in a.handover:
        q = h.split(':'); hos.append((q[0], q[1], float(q[2]), float(q[3]) if len(q) > 3 else HANDOVER_TOL))
    asset_root = str(pathlib.Path(a.root).resolve().parent.parent)
    rows, findings = analyse(fps, frames, dom, a.outdir, moves, a.scale, a.track or a.subject, hos, asset_root)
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
                              RES_FLOOR=RES_FLOOR, REV_PX=REV_PX, VIS_A=VIS_A, DOUBLE_A=DOUBLE_A, DOUBLE_FRAC=DOUBLE_FRAC,
                              DOUBLE_INSIDE=DOUBLE_INSIDE, TEX_MIN=TEX_MIN, PIX=[PIX_DIFF, PIX_MIN_AREA, PIX_FILL, PIX_SOLID, PIX_DEPTH, PIX_RUN], PIX_R4=[list(PIX_POLY_EPS), PIX_POLY_FIT, PIX_MAX_V, PIX_PIECE_SOLID, PIX_PIECE_MIN, PIX_BG_STD], SOFT_MIN=SOFT_MIN, LIGHT_BLENDS=list(LIGHT_BLENDS),
                              EXIT_A=EXIT_A, HANDOVER_TOL=HANDOVER_TOL), 'handovers': hos}
    json.dump(out, open(os.path.join(a.outdir, 'motion.json'), 'w'), indent=1)
    with open(os.path.join(a.outdir, 'report.md'), 'w') as f:
        f.write(f'# motion_check {a.root}\nwindow {a.t0}-{a.t1}s, {len(frames)} frames @ {fps}/{a.fps_step}\n\n')
        for k, v in verdict.items(): f.write(f'- move {k} {v["range"]}: {"PASS" if v["pass"] else "FAIL"} {v["by_kind"]}\n')
        f.write('\n| t (s) | kind | in move | what |\n|---|---|---|---|\n')
        for x in findings:
            f.write(f'| {x["t"]:.3f}{"–%.3f" % x["t_end"] if x["t_end"] != x["t"] else ""} | {x["kind"]} | {x["move"] or "-"} | {x["what"]} |\n')
    print(json.dumps({'pass': out['pass'], 'moves': verdict, 'findings': len(findings)}))
    return 0 if out['pass'] else 1


# ---------------------------------------------------------------- real-frame fixtures (review MOTION-CHECKER-CALIB-R3 m3)
# Cached real-player frames + DOM records, copied once from their capture dirs (--build-fixtures) into
# review_line/motion_fixtures/ with a sha256 manifest; --selftest replays them with no player. Frames are kept byte-exact
# (no re-encode) so every threshold sees what the gate saw. Not in git (~60 MB): rebuild from the sources below.
FIXDIR = pathlib.Path(__file__).resolve().parent / 'motion_fixtures'
_GH = f'{HOME}/workspace/goals/section-zero-polish-through-language-space/hidden_files'
FIXTURES = {
    # name: (source capture dir, first frame, last frame, subject ids, handovers, required {kind: (f0, f1)}, forbidden [(kind, f0, f1)])
    'live_double': (f'{HOME}/workspace/scratch/motion/live-u4u5', 9810, 9880, [], [],
                    {'D': (9824, 9864)}, [('D', 0, 9817), ('D', 9871, 10**9)]),       # live 9eddaca two images 327.47-328.87 s
    's1c_photo': (f'{HOME}/workspace/scratch/u5-fix/motion-s1c', 10310, 10365, [], [],
                  {}, [('D', 0, 10**9)]),                                              # ONE faded room photo, 344.10 s (R3 major 1)
    'u1_control': (f'{HOME}/workspace/scratch/motion/live-u1-control', 30, 180, [], [],
                   {}, [(k, 0, 10**9) for k in 'JZRSD']),                              # live U1 1.0-6.0 s: smooth, nothing
    'u4_crt_seq': (f'{_GH}/video_build/evidence/motion/u4-push-u5-grow-dcc641b62aaa', 9690, 9812, ['b048-crt'], [],
                   {}, [('S', 0, 10**9), ('D', 0, 10**9)]),                            # 121-frame CRT sequence advancing: not a swap
}
ATLAS_FIX = (f'{HOME}/workspace/scratch/u5-fix/atlas/s1.webp', 640, 360, 12, 220,
             f'{HOME}/workspace/section-zero/repo/section-zero/muse-polish/system/scenes/assets/computer/void.png')


def _sha(p):
    import hashlib
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def build_fixtures():
    import shutil
    FIXDIR.mkdir(exist_ok=True); man = {}
    for name, (src, f0, f1, *_r) in FIXTURES.items():
        d = FIXDIR / name; (d / 'frames').mkdir(parents=True, exist_ok=True)
        dom = json.load(open(pathlib.Path(src) / 'dom2.json'))
        sub = {}
        for f in range(f0, f1 + 1):
            fp = pathlib.Path(src) / 'frames' / f'{f:05d}.jpg'
            if not fp.exists(): continue
            shutil.copyfile(fp, d / 'frames' / fp.name); sub[str(f)] = dom.get(str(f), [])
        json.dump(sub, open(d / 'dom2.json', 'w'))
        man[name] = {'source': src, 'frames': len(sub), 'sha256': {p.name: _sha(p) for p in sorted((d / 'frames').iterdir())},
                     'dom_sha256': _sha(d / 'dom2.json')}
        print('fixture', name, len(sub), 'frames from', src)
    at, *_x, void = ATLAS_FIX
    d = FIXDIR / 'u5_atlas'; d.mkdir(exist_ok=True)
    if pathlib.Path(void).exists() is False:   # repo is shallow: read void.png from staging branch
        subprocess.run(f'cd {HOME}/workspace/section-zero/repo && git show origin/muse/sz-next:section-zero/muse-polish/system/scenes/assets/computer/void.png > {d}/void.png', shell=True, check=True)
    else: shutil.copyfile(void, d / 'void.png')
    shutil.copyfile(at, d / 'atlas.webp')
    man['u5_atlas'] = {'source': [at, void], 'sha256': {p: _sha(d / p) for p in ('atlas.webp', 'void.png')}}
    json.dump(man, open(FIXDIR / 'MANIFEST.json', 'w'), indent=1)
    print('MANIFEST', FIXDIR / 'MANIFEST.json'); return 0


def fixture_selftest():
    """Replays the cached real frames. Missing fixtures = FAIL (fail closed)."""
    import numpy as np, cv2
    ok = True
    if not (FIXDIR / 'MANIFEST.json').exists():
        print('fixtures missing: run motion_check.py --build-fixtures  -> FAIL'); return False
    man = json.load(open(FIXDIR / 'MANIFEST.json'))
    for name, (_src, f0, f1, subj, hos, req, forb) in FIXTURES.items():
        d = FIXDIR / name; bad = [n for n, h in man[name]['sha256'].items() if _sha(d / 'frames' / n) != h]
        if bad or _sha(d / 'dom2.json') != man[name]['dom_sha256']:
            print(f'fixture {name:12s} changed on disk ({len(bad)} frames) -> WRONG'); ok = False; continue
        dom = json.load(open(d / 'dom2.json')); frames = sorted(map(int, dom))
        rows, fnd = analyse(30, frames, dom, d, [(frames[0] / 30, frames[-1] / 30, name, subj)], 0.5, (), hos)
        got = [(f['kind'], int(round(f['t'] * 30)), int(round(f['t_end'] * 30))) for f in fnd if f['fail']]
        good = all(any(k == rk and a <= hi and b >= lo for k, a, b in got) for rk, (lo, hi) in req.items())
        good = good and not any(k == fk and a <= hi and b >= lo for k, a, b in got for fk, lo, hi in forb)
        print(f'fixture {name:12s} {len(frames)} real frames: required {req or "-"} forbidden {sorted({k for k, *_ in forb})} '
              f'got {[g for g in got if g[0] in set(req) | {k for k, *_ in forb}] or "none"} -> {"ok" if good else "WRONG"}')
        ok = ok and good
    # U5 cluster atlas: every tile of the real sheet composited on the real void at 3 sizes = no pixel double run
    d = FIXDIR / 'u5_atlas'
    if any(_sha(d / p) != h for p, h in man['u5_atlas']['sha256'].items()):
        print('fixture u5_atlas changed on disk -> WRONG'); return False
    _a, W, H, cols, n, _v = ATLAS_FIX
    sheet = cv2.imread(str(d / 'atlas.webp'), cv2.IMREAD_UNCHANGED); void = cv2.imread(str(d / 'void.png'))
    void = cv2.cvtColor(cv2.resize(void, (1280, 720)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    hits, worst = 0, 0
    for sc in (0.6, 1.0, 2.0):          # each size = the atlas played tile by tile; a run would be a held double
        run = 0
        for i in range(n):
            tile = sheet[(i // cols) * H:(i // cols + 1) * H, (i % cols) * W:(i % cols + 1) * W]
            t = cv2.resize(tile, None, fx=sc, fy=sc); th, tw = t.shape[:2]
            fr = void.copy(); y0, x0 = 360 - th // 2, 640 - tw // 2
            ys, xs = max(0, y0), max(0, x0); ye, xe = min(720, y0 + th), min(1280, x0 + tw)
            tt = t[ys - y0:ye - y0, xs - x0:xe - x0]
            g = cv2.cvtColor(tt[:, :, :3], cv2.COLOR_BGR2GRAY).astype(np.float32)
            al = (tt[:, :, 3].astype(np.float32) / 255) if tt.shape[2] == 4 else 1.0
            fr[ys:ye, xs:xe] = fr[ys:ye, xs:xe] * (1 - al) + g * al
            h = bool(pixel_doubles(cv2.resize(fr.astype(np.uint8), (640, 360), interpolation=cv2.INTER_AREA)))
            hits += h; run = run + 1 if h else 0; worst = max(worst, run)
    good = worst < PIX_RUN
    print(f'fixture u5_atlas     {n} tiles x 3 sizes on void: pixel-double hits {hits}, longest run {worst} (< {PIX_RUN}) -> {"ok" if good else "WRONG"}')
    return ok and good


# ---------------------------------------------------------------- selftest (synthetic, no player)
def selftest(synthetic_only=False):
    """Planted both ways, every kind asserted AT ITS PLANTED FRAME, plus the adversarial cases of review
    MOTION-CHECKER-CALIB-R2 and the stretch-1 rebuild shape. Node records are what DOM_PROBE emits."""
    import numpy as np, cv2, tempfile
    rng = np.random.default_rng(1)
    base = (rng.random((900, 1600)) * 255).astype(np.uint8); base = cv2.GaussianBlur(base, (0, 0), 3)
    for _ in range(300):
        cv2.circle(base, (int(rng.integers(0, 1600)), int(rng.integers(0, 900))), int(rng.integers(4, 30)), int(rng.integers(0, 255)), -1)
    second = cv2.GaussianBlur((np.random.default_rng(7).random((300, 500)) * 255).astype(np.uint8), (0, 0), 2)
    label = np.full((40, 160), 230, np.uint8); cv2.putText(label, 'label', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, 20, 2)
    print_a = cv2.GaussianBlur((np.random.default_rng(3).random((200, 300)) * 255).astype(np.uint8), (0, 0), 2)
    print_a = cv2.rectangle(np.clip(print_a.astype(int) // 2 + 100, 0, 255).astype(np.uint8), (0, 0), (299, 199), 250, 6)
    N = 110

    def node(i, **k):
        d = {'id': 'obj', 'src': 'a/obj.png', 'kind': 'image', 'a': 1.0, 'z': 2, 'cov': 1.0,
             'box': [0.1, 0.1, 0.9, 0.9], 'full': [0.1, 0.1, 0.8, 0.8]}
        d.update(k); return d

    def render(case):
        d = tempfile.mkdtemp(prefix='motion-selftest-'); fd = pathlib.Path(d) / 'frames'; fd.mkdir(); dom = {}
        for i in range(N):
            u = i / (N - 1); e = u * u * (3 - 2 * u)
            s = 1 + 0.5 * e; cx = 800 + 120 * e; cy = 450
            bad = case == 'planted'
            if bad and 30 <= i < 32: cx += 40                                                   # J jump at 30
            if bad and 40 <= i < 56: k = i - 40; s -= 0.012 * (k if k < 8 else 16 - k)          # Z out-then-in 40..55
            if bad and 60 <= i < 75: cx += 25 * math.sin((i - 60) / 15 * 2 * math.pi) * 3       # R wobble 60..74
            M = cv2.getRotationMatrix2D((cx, cy), 0, s); M[0, 2] += 640 - cx; M[1, 2] += 360 - cy
            fr = cv2.warpAffine(base, M, (1280, 720)).astype(np.float32)
            nodes = [node(i), {'id': 'room', 'src': 'set/room.webp', 'kind': 'image', 'a': 1.0, 'z': 1, 'cov': 1.0,
                               'box': [0, 0, 1, 1], 'full': [0, 0, 1, 1]}]
            if bad and i >= 85: nodes[0]['src'] = 'a/obj-other.png'                             # S swap at 85
            if bad and 95 <= i < 100:                                                           # D undeclared 2nd picture 95..99
                nodes.append(node(i, id='obj2', src='a/obj-b.png', a=0.5, z=3, box=[0.3, 0.3, 0.7, 0.7], full=[0.3, 0.3, 0.4, 0.4]))
            if case == 'entrance' and i >= 40:      # label card fades in at a fixed place and stays: PASS
                a_ = min(1.0, (i - 40) / 12); y, x = 600, 1000
                fr[y:y+40, x:x+160] = fr[y:y+40, x:x+160] * (1 - a_) + label * a_
                nodes.append(node(i, id='tag', src='a/tag.png', a=round(a_, 3), z=3, box=[x/1280, y/720, (x+160)/1280, (y+40)/720], full=[x/1280, y/720, 160/1280, 40/720]))
            if case == 'entrance_big' and i >= 40:  # big transparent arrows overlay fades in across the subject: PASS
                a_ = min(1.0, (i - 40) / 12)
                ov = np.zeros((720, 1280), np.float32); cv2.line(ov, (100, 600), (1100, 150), 255, 6); cv2.line(ov, (200, 150), (1150, 620), 255, 6)
                m = (ov > 0) * a_; fr = fr * (1 - m) + ov * m
                nodes.append(node(i, id='arrows', src='a/arrows.png', a=round(a_, 3), z=3, cov=0.02, box=[0.05, 0.15, 0.95, 0.9], full=[0.05, 0.15, 0.9, 0.75]))
            if case == 'double_undeclared' and 40 <= i < 80:   # second PICTURE (undeclared node) over the subject: FAIL
                a_ = min(0.85, (i - 40) / 15); y, x = 150, 650
                fr[y:y+300, x:x+500] = fr[y:y+300, x:x+500] * (1 - a_) + second * a_
                nodes.append(node(i, id='stray-print', src='a/print2.png', a=round(a_, 3), z=3, box=[x/1280, y/720, (x+500)/1280, (y+300)/720], full=[x/1280, y/720, 500/1280, 300/720]))
            if case == 'fadeout' and i >= 90:       # subject fades to void and leaves at the end of the move: PASS
                a_ = max(0.0, 1 - (i - 90) / 12); fr = fr * a_ + 12 * (1 - a_)
                nodes = [n for n in nodes if n['id'] != 'room']; nodes[0]['a'] = round(a_, 3)
                if a_ <= 0.0: nodes = []
            if case == 'popout' and i >= 90:        # subject pops away mid-move (no fade): FAIL S at 90
                nodes = [n for n in nodes if n['id'] != 'obj']
            if case == 'stretch1':                   # sequence node (src per frame) hands over at 55 to an atlas node: PASS
                nodes = [n for n in nodes if n['id'] != 'obj']
                if i < 55: nodes.append(node(i, id='b048-crt', kind='seq', nimg=55, src=f'u4one-crt/f{i:04d}.webp', box=[0, 0, 1, 1], full=[0, 0, 1, 1]))
                else: nodes.append(node(i, id='u5-cluster', kind='atlas', cov=None, src='unit-05/u05-cluster-atlas.webp'))
            if case == 'stretch1_nohandover':        # same, but the hand-over is not declared: FAIL S at 55
                nodes = [n for n in nodes if n['id'] != 'obj']
                if i < 55: nodes.append(node(i, id='b048-crt', kind='seq', nimg=55, src=f'u4one-crt/f{i:04d}.webp', box=[0, 0, 1, 1], full=[0, 0, 1, 1]))
                else: nodes.append(node(i, id='u5-cluster', kind='atlas', cov=None, src='unit-05/u05-cluster-atlas.webp'))
            if case in ('highlight', 'highlight_unknown'):   # soft glow (a=0.6) over 1/3 of the subject: lighting, PASS / unknown softness: D
                a_ = 0.6 if i >= 40 else 0.0
                if a_:
                    yy, xx = np.mgrid[0:720, 0:1280]; gl = np.clip(1 - np.hypot(xx - 640, yy - 360) / 260, 0, 1) ** 1.5
                    fr = fr * (1 - gl * a_) + 255 * gl * a_
                    nodes.append(node(i, id='glow', src='a/glow.png', a=a_, z=3, cov=0.78, soft=(0.9 if case == 'highlight' else None),
                                      box=[380/1280, 100/720, 900/1280, 620/720], full=[380/1280, 100/720, 520/1280, 520/720]))
            if case in ('baked', 'baked_single'):    # ONE bitmap on a void: a print (+ a second print baked in, 30..59): FAIL D / PASS
                fr = np.full((720, 1280), 4, np.float32); sc = 1 + 0.6 * e
                pa = cv2.resize(print_a, None, fx=sc, fy=sc); h, w = pa.shape; y0, x0 = 360 - h // 2, 640 - w // 2
                fr[y0:y0+h, x0:x0+w] = pa
                if case == 'baked' and 30 <= i < 60:
                    pb = cv2.resize(print_a, None, fx=sc * 0.6, fy=sc * 0.6); hb, wb = pb.shape
                    yb, xb = y0 - hb // 3, x0 + w - wb // 2
                    fr[yb:yb+hb, xb:xb+wb] = pb
                nodes = [node(i, id='plate', src='lib/plate.png', box=[x0/1280, y0/720, (x0+w)/1280, (y0+h)/720], full=[x0/1280, y0/720, w/1280, h/720]),
                         node(i, id='plate-overlay', src='lib/plate-overlay.png', z=3, cov=0.03, box=[x0/1280, y0/720, (x0+w)/1280, (y0+h)/720], full=[x0/1280, y0/720, w/1280, h/720])]
            cv2.imwrite(str(fd / f'{i:05d}.jpg'), np.clip(fr, 0, 255).astype(np.uint8))
            dom[str(i)] = nodes
        return d, dom

    # case: (subject ids, handovers, expected {kind: (first planted frame, last planted frame)} or {} for PASS)
    cases = {
        'smooth': (['obj'], [], {}),
        'planted': (['obj'], [], {'J': (29, 33), 'Z': (40, 56), 'R': (60, 75), 'S': (85, 85), 'D': (95, 99)}),
        'entrance': (['obj'], [], {}),
        'entrance_big': (['obj'], [], {}),
        'double_undeclared': (['obj'], [], {'D': (40, 79)}),
        'fadeout': (['obj'], [], {}),
        'popout': (['obj'], [], {'S': (90, 90)}),
        'stretch1': (['b048-crt', 'u5-cluster'], [('b048-crt', 'u5-cluster', 55.0, 0.25)], {}),
        'stretch1_nohandover': (['b048-crt', 'u5-cluster'], [], {'S': (55, 55)}),
        'highlight': (['obj'], [], {}),
        'highlight_unknown': (['obj'], [], {'D': (40, 109)}),
        'baked': (['plate'], [], {'D': (30, 59)}),
        'baked_single': (['plate'], [], {}),
    }
    ok = True
    for case, (subj, hos, exp) in cases.items():
        d, dom = render(case)
        rows, fnd = analyse(1, list(range(N)), dom, d, [(0, N - 1, 'move', subj)], 0.5, (), hos)
        import shutil; shutil.rmtree(d, ignore_errors=True)   # 110 noisy 720p frames per case: /tmp is small
        got = {}
        for f in fnd:
            if f['fail']: got.setdefault(f['kind'], []).append((f['t'], f['t_end']))
        good = set(got) == set(exp)
        for k, (lo, hi) in exp.items():
            hit = any(t0 <= hi and t1 >= lo for t0, t1 in got.get(k, []))
            good = good and hit
        print(f'selftest {case:20s} expected {sorted(exp) or "PASS"} at {exp or ""} got {got or "PASS"} -> {"ok" if good else "WRONG"}')
        ok = ok and good
    if not synthetic_only: ok = fixture_selftest() and ok
    print('SELFTEST', 'PASS' if ok else 'FAIL'); return 0 if ok else 1


if __name__ == '__main__':
    if '--build-fixtures' in sys.argv: sys.exit(build_fixtures())
    if '--selftest' in sys.argv: sys.exit(selftest(synthetic_only='--synthetic-only' in sys.argv))
    ap = argparse.ArgumentParser()
    ap.add_argument('root'); ap.add_argument('t0', type=float); ap.add_argument('t1', type=float); ap.add_argument('outdir')
    ap.add_argument('--move', action='append', default=[]); ap.add_argument('--fps-step', type=int, default=1)
    ap.add_argument('--scale', type=float, default=0.5); ap.add_argument('--track', action='append', default=[]); ap.add_argument('--subject', action='append', default=[], help='subject node id(s); same as --track')
    ap.add_argument('--handover', action='append', default=[], help='FROM_ID:TO_ID:T[:TOL] declared hand-over between two subject nodes (not a swap)')
    ap.add_argument('--no-reuse', dest='reuse', action='store_false')
    a = ap.parse_args()
    try: sys.exit(run(a))
    except SystemExit: raise
    except Exception as e:
        import traceback; traceback.print_exc(); sys.exit(2)
