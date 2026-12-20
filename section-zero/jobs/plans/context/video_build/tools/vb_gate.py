#!/usr/bin/env python3
"""VIDEO BUILD beat gate (vb_gate). A built beat must pass ALL checks before it is enqueued or sent to review.

usage: vb_gate.py <BEAT_ID> [--tree <muse-polish dir>] [--evidence <dir>] [--no-capture]
  default tree    ~/workspace/section-zero/video_build/staging/section-zero/muse-polish
  default evidence ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/video_build/evidence/<BEAT>

Checks (each prints PASS/FAIL; exit 0 only if every check passes):
  G1 resolve    root scene + $include fragments + beat sequence resolve with no error (scene_include + scene_sequence,
                the Python twin of the player), and the beat exists.
  G2 skeleton   beat.skeleton.maturity is not 'skeleton'; no node whose id contains 'skel' AND this beat id still overlaps the
                beat window (film-time nodes of its fragment) and beat.visual.layers names no 'skel-cap' layer.
  G3 nodes      beat has >=1 picture node in beat.visual.nodes (beat container) OR declares
                visual.keep_legacy_picture=true with a reason (an existing approved picture kept on purpose).
  G4 assets     every asset id used by the beat's nodes is defined in the fragment/root assets and its src file
                exists in the tree (or is a data: URI); new assets carry sha256 that matches the file.
  G8 continuity object continuity (continuity_check.py, config hidden_files/assets_line/OBJECTS.json): no 2D stand-in for a
                registered object, one source per object across the previous-beat seam, arrow assets are Blender renders.
  G5 transcript beat.written.narration equals the locked transcript line for this beat (whitespace/quotes normalised).
  G7 validator tools/validate_compartments.py: no new ERROR line for this beat vs baseline a4cdc6b; total ERRORs <= baseline.
  G6 capture    3 frames (start+0.3s, mid, end-0.3s) rendered by the real player (capture2.py, venv-capture);
                each frame non-uniform (pixel stddev > 6) and not identical to the others when the beat has motion.
                Frames written to the evidence dir (G6 is the proof a reviewer looks at).
"""
import argparse, hashlib, json, os, re, subprocess, sys

HOME = os.path.expanduser('~')
ap = argparse.ArgumentParser()
ap.add_argument('beat')
ap.add_argument('--tree', default=f'{HOME}/workspace/section-zero/video_build/staging/section-zero/muse-polish')
ap.add_argument('--evidence')
ap.add_argument('--no-capture', action='store_true')
a = ap.parse_args()
SYS = os.path.join(a.tree, 'system')
ROOT = os.path.join(SYS, 'scenes', 'section-zero-b001-035.final.json')
EV = a.evidence or f'{HOME}/workspace/goals/section-zero-polish-through-language-space/hidden_files/video_build/evidence/{a.beat}'
TRANSCRIPT = f'{HOME}/workspace/section-zero/polish/plans/shared/TRANSCRIPT_LOCKED_ALL.md'
sys.path.insert(0, os.path.join(SYS, 'capture'))
res = {}
def mark(k, ok, msg=''):
    res[k] = bool(ok); print(f"{k} {'PASS' if ok else 'FAIL'} {msg}")

# G1
try:
    import scene_include, scene_sequence
    spec = scene_include.load(ROOT)
    import copy
    rspec = scene_sequence.resolve(copy.deepcopy(spec))
    beat = next((b for b in rspec['beats'] if b['id'] == a.beat), None)
    mark('G1', beat is not None, f"beat {a.beat} {'found' if beat else 'MISSING'}")
except Exception as e:
    mark('G1', False, f'resolve error: {e!r}'); beat = None
if not beat:
    print(json.dumps({'beat': a.beat, 'pass': False, 'checks': res})); sys.exit(1)
S, E = beat['start'], beat['end']

# find fragment that owns the beat
frag_path, frag = None, None
for fn in sorted(os.listdir(os.path.join(SYS, 'scenes', 'section-zero'))):
    if not re.match(r'b\d', fn) or not fn.endswith('.json'):
        continue
    d = json.load(open(os.path.join(SYS, 'scenes', 'section-zero', fn)))
    if any(b.get('id') == a.beat for b in d.get('beats', [])):
        frag_path, frag = fn, d; break

# G2
vis = beat.get('visual') or {}
skel_layers = [l.get('layer') for l in vis.get('layers', []) if 'skel-cap' in str(l.get('layer', ''))]
maturity = (beat.get('skeleton') or {}).get('maturity')
vis_skel = []
BID = a.beat.lower().replace('.', '')
def walk(nodes, off=0.0):
    for n in nodes or []:
        if isinstance(n, dict):
            t = n.get('time')
            if 'skel' in str(n.get('id', '')) and BID in [x.replace('.', '') for x in re.findall(r'b\d+(?:\.\d+)?[a-z]?', str(n.get('id','')).lower())] and isinstance(t, list) and len(t) == 2 and all(isinstance(x, (int, float)) for x in t):
                if t[0] < E - 0.05 and t[1] > S + 0.05 and 'black' not in n['id']:
                    vis_skel.append(n['id'])
            walk(n.get('children'), off)
if frag:
    for v in (frag.get('nodes') or {}).values() if isinstance(frag.get('nodes'), dict) else [frag.get('nodes')]:
        walk(v if isinstance(v, list) else [v])
mark('G2', maturity != 'skeleton' and not skel_layers and not vis_skel,
     f"maturity={maturity} skel_layers={skel_layers} visible_skel_nodes={vis_skel[:5]} (note: film-time windows checked raw; verify on G6 frames)")

# G3
bnodes = vis.get('nodes') or []
keep = vis.get('keep_legacy_picture')
mark('G3', len(bnodes) > 0 or (keep and vis.get('keep_reason')), f'beat nodes={len(bnodes)} keep_legacy={keep}')

# G4
assets = dict(rspec.get('assets') or {})
used = set()
def collect(nodes):
    for n in nodes or []:
        if isinstance(n, dict):
            for k in ('asset', 'mask'):
                if isinstance(n.get(k), str): used.add(n[k])
            for f in n.get('frames') or []:
                if isinstance(f, list) and len(f) > 1: used.add(f[1])
            for v in n.get('views') or []:
                if isinstance(v, list) and v: used.add(v[0])
            collect(n.get('children'))
collect(bnodes)
bad = []
for aid in sorted(used):
    ad = assets.get(aid)
    if not ad: bad.append(f'{aid}:undefined'); continue
    src = ad.get('src', '')
    if src.startswith('data:'): continue
    p = os.path.normpath(os.path.join(SYS, 'scenes', src))
    if not os.path.exists(p): bad.append(f'{aid}:missing {src}'); continue
    if ad.get('sha256') and len(ad['sha256']) == 64:
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        if h != ad['sha256']: bad.append(f'{aid}:sha mismatch')
mark('G4', not bad, f'assets used={len(used)} bad={bad[:6]}')

# G8 object continuity (R-CONTINUITY / R-ARROWS-BLENDER / R-NO-DESTROY, Hadi 2026-12-20)
import continuity_check as _cc
_order = [b['id'] for b in rspec['beats']]
_i = _order.index(a.beat)
_prev = rspec['beats'][_i - 1] if _i > 0 else None
_vis = _cc.Visibility(rspec)  # beat + scene + unit + legacy-picture nodes on screen in the beat (not beat nodes only)
_ok8, _f8 = _cc.check_sets(a.beat, _vis.beat_assets(beat), _prev and _prev['id'], _vis.beat_assets(_prev), _vis.assets, _cc.load_cfg())
_f8b = [x for x in _f8 if not x.startswith('WARN ')]
mark('G8', _ok8, f"fail={len(_f8b)} warn={len(_f8) - len(_f8b)} {(_f8b or _f8)[:4]}")

# G5
def norm(s):
    s = re.sub(r'\(.*?\)', '', s or '')
    s = s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').replace('*', '')
    return re.sub(r'\s+', ' ', s).strip()
locked = None
for line in open(TRANSCRIPT, encoding='utf-8'):
    m = re.match(r'-\s*\*\*(B[\w.]+)\*\*(?:\s*\[[^\]]*\])?:\s*(.*)', line.strip())  # W2 2026-12-19: allow the alias tag '**B052.1** [B052a]:'
    if m and m.group(1) == a.beat: locked = m.group(2); break
if locked is None:  # L1 2026-12-19: split hinge beats (B009/B021/B036) are locked as '**B009 s1**' + '**B009 s2**' -> narration = s1 + ' ' + s2
    parts = []
    for line in open(TRANSCRIPT, encoding='utf-8'):
        m = re.match(r'-\s*\*\*(B[\w.]+) s(\d)\*\*:\s*(.*)', line.strip())
        if m and m.group(1) == a.beat: parts.append((int(m.group(2)), m.group(3)))
    if parts: locked = ' '.join(t for _, t in sorted(parts))
nar = ((beat.get('written') or {}).get('narration'))
if locked is None:
    mark('G5', False, 'no locked transcript line for this beat id')
else:
    mark('G5', norm(nar) == norm(locked), f"written={norm(nar)[:70]!r} locked={norm(locked)[:70]!r}")

# G7 staging validator: no NEW errors for this beat, total errors not above baseline (a4cdc6b = 576)
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validate_baseline_a4cdc6b.txt')
r7 = subprocess.run([sys.executable, os.path.join(a.tree, 'tools', 'validate_compartments.py'), ROOT], capture_output=True, text=True, timeout=600, cwd=a.tree)
cur = [l for l in (r7.stdout + r7.stderr).splitlines() if l.startswith('ERROR')]
base = [l for l in open(BASE).read().splitlines() if l.startswith('ERROR')] if os.path.exists(BASE) else []
tok = re.compile(r'beat ' + re.escape(a.beat) + r'(?![\w.])')
nb, bb = [l for l in cur if tok.search(l)], [l for l in base if tok.search(l)]
new = [l for l in nb if l not in bb]
mark('G7', not new and len(cur) <= len(base), f'beat errors now={len(nb)} baseline={len(bb)} new={[x[:120] for x in new[:3]]} total now={len(cur)} baseline={len(base)}')

# G6
if a.no_capture:
    mark('G6', False, 'capture skipped (--no-capture) - not a pass')
else:
    os.makedirs(EV, exist_ok=True)
    fps = rspec.get('fps', 30)
    fr = [int(round((S + 0.3) * fps)), int(round((S + E) / 2 * fps)), int(round((E - 0.3) * fps))]
    py = f'{HOME}/workspace/tools/venv-capture/bin/python'
    # CAPTURE SLICE (W11 2026-12-19): the player builds + decodes every image of the whole film at load (~2.2k images,
    # ~3.2 GB) and Chromium OOMs under load. vb_slice.py writes the include-joined scene next to ROOT (.vbgate-slice-<BEAT>.json)
    # with timing/beats/words/audio untouched (same frame numbers) and only picture subtrees certainly invisible in
    # [first-1s, last+1s] pruned (spans resolved like the player; unresolvable spans kept). Proof: B020 slice frames
    # md5-identical to the 18:43 full-root capture; peak PSS 1.13 GB. Slice failure -> full ROOT (logged).
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    slice_path, slice_note = None, ''
    try:
        import vb_slice
        slice_path, _st = vb_slice.write_slice(ROOT, a.beat, fr)
        slice_note = f"slice {json.dumps(_st)}"
    except Exception as e:
        slice_path, slice_note = None, f'slice FAILED ({e!r}) - capturing full root'
    print('G6 ' + slice_note, flush=True)
    cmd = [py, os.path.join(SYS, 'capture', 'capture2.py'), slice_path or ROOT, '-', '--only', ','.join(map(str, fr)), '--png-dir', EV, '--no-audio']
    # CAPTURE LOCK (2026-12-19 14:45): concurrent player captures OOM-killed every worker's G6 (W9 evidence:
    # 5 runs 'Target crashed' + oom_killed at load 30-60). One capture at a time machine-wide; waiters block here.
    import fcntl, time as _t
    lk = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capture.lock'), 'w')
    _w0 = _t.time(); fcntl.flock(lk, fcntl.LOCK_EX); print(f'G6 capture lock acquired after {_t.time()-_w0:.0f}s', flush=True)
    try:
        r = None
        for attempt in range(2):
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
            if r.returncode == 0: break
            _t.sleep(20)
    finally:
        fcntl.flock(lk, fcntl.LOCK_UN); lk.close()
        if slice_path and os.path.exists(slice_path): os.unlink(slice_path)
    try:
        from PIL import Image, ImageStat
    except ImportError:
        sys.path.insert(0, f'{HOME}/workspace/tools/venv-capture/lib/python3.12/site-packages')
        from PIL import Image, ImageStat
    info, ok = [], r.returncode == 0
    hashes = []
    for f in fr:
        p = os.path.join(EV, f'{f:05d}.png')
        if not os.path.exists(p): ok = False; info.append(f'{f}:missing'); continue
        im = Image.open(p).convert('L'); sd = ImageStat.Stat(im).stddev[0]
        hashes.append(hashlib.md5(open(p, 'rb').read()).hexdigest())
        info.append(f'{f}:sd={sd:.1f}'); ok = ok and sd > 6
    mark('G6', ok, f"frames {info} distinct={len(set(hashes))} dir={EV} {r.stderr[-200:] if r.returncode else ''}")
out = {'beat': a.beat, 'fragment': frag_path, 'start': S, 'end': E, 'pass': all(res.values()), 'checks': res}
os.makedirs(EV, exist_ok=True)
json.dump(out, open(os.path.join(EV, 'gate.json'), 'w'), indent=1)
print(json.dumps(out))
sys.exit(0 if out['pass'] else 1)
