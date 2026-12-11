#!/usr/bin/env python3
"""J0175 review checks for P110b slates. Usage: check.py TREE [SHA]
TREE = checkout root (has system/). SHA = commit to compare the tree against (GitHub blobs) and diff root vs its parent."""
import sys, json, hashlib, pathlib, subprocess
from PIL import Image
T = pathlib.Path(sys.argv[1]).resolve(); SHA = sys.argv[2] if len(sys.argv) > 2 else None
SC = T / 'system/scenes'; ROOT = SC / 'section-zero-b001-035.final.json'; FR = SC / 'section-zero'
sys.path.insert(0, str(T / 'system/capture')); import scene_include
out = []
def P(*a): s = ' '.join(str(x) for x in a); print(s); out.append(s)

root = json.load(open(ROOT))
clock = root['root']['clock']
def loc2film(t):  # inverse of film clock (pairs = [film T, local])
    for (f0, l0), (f1, l1) in zip(clock, clock[1:]):
        if l0 <= t <= l1 and l1 > l0: return f0 + (t - l0) * (f1 - f0) / (l1 - l0)
    return t + (clock[-1][0] - clock[-1][1])
OFF = clock[-1][0] - clock[-1][1]
P(f'clock offset after {clock[-1][0]}: film = local + {OFF:.4f}')

# ---- 0. tree vs commit blobs
if SHA:
    sys.path.insert(0, str(pathlib.Path.home() / 'workspace/custom-connectors/custom.github-pat/bin')); import gh
    R = '/repos/hadi-nayebi/hadosh-production-contexts'
    st, c = gh.call('GET', f'{R}/commits/{SHA}')
    parent = c['parents'][0]['sha']; files = [f['filename'] for f in c['files']]
    P(f'commit {SHA[:7]} parent {parent[:7]}; {len(files)} files changed')
    st, tr = gh.call('GET', f'{R}/git/trees/{SHA}?recursive=1'); blobs = {e['path']: e['sha'] for e in tr['tree'] if e['type'] == 'blob'}
    pre = 'section-zero/muse-polish/'; bad = []
    for f in files:
        lp = T / f[len(pre):] if f.startswith(pre) else None
        if lp is None or not lp.exists():
            if f in blobs: bad.append(('missing', f))
            continue
        d = lp.read_bytes(); h = hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()
        if h != blobs.get(f): bad.append(('differs', f))
    P('0 tree==commit for changed files:', 'OK' if not bad else bad[:10])
    # root diff vs parent
    import base64
    def blob_json(sha_commit, path):
        st, t2 = gh.call('GET', f'{R}/git/trees/{sha_commit}?recursive=1')
        b = [e['sha'] for e in t2['tree'] if e['path'] == path][0]
        st, bl = gh.call('GET', f'{R}/git/blobs/{b}'); return json.loads(base64.b64decode(bl['content']))
    rp = pre + 'system/scenes/section-zero-b001-035.final.json'
    old = blob_json(parent, rp)
    def diff(a, b, p=''):
        if type(a) != type(b): yield p, a, b; return
        if isinstance(a, dict):
            for k in set(a) | set(b):
                if k not in a or k not in b: yield p + '/' + k, a.get(k, '<none>'), b.get(k, '<none>')
                else: yield from diff(a[k], b[k], p + '/' + k)
        elif isinstance(a, list):
            if len(a) != len(b): yield p, f'len {len(a)}', f'len {len(b)} added={[x for x in b if x not in a]}'
            else:
                for i, (x, y) in enumerate(zip(a, b)): yield from diff(x, y, f'{p}[{i}]')
        elif a != b: yield p, a, b
    P('2 root diff vs parent:')
    for p_, a, b in diff(old, root): P('   ', p_, '|', json.dumps(a)[:120], '->', json.dumps(b)[:160])

# ---- 1. validator
r = subprocess.run([sys.executable, 'tools/validate_scene.py', '--no-smooth', str(ROOT)], cwd=T, capture_output=True, text=True)
tail = (r.stdout + r.stderr).strip().splitlines()
P('1 validator rc', r.returncode, '|', ' / '.join(l for l in tail if 'error' in l.lower())[:400] or tail[-1:])

# ---- fragments
frags = {}
for f in sorted(FR.glob('*.json')):
    if f.stem == 'slates': continue
    j = json.load(open(f)); n = j.get('nodes') or {}
    built = any(bool(v) for v in n.values())
    for b in j.get('beats', []): frags[b['id']] = dict(stretch=f.stem, built=built, s=b['start'], e=b['end'], narr=b.get('written', {}).get('narration', ''))
beats = sorted(frags.items(), key=lambda kv: kv[1]['s'])
sl = json.load(open(FR / 'slates.json'))
kids = sl['nodes']['slates'][0]['children']
S = {}
for k in kids:
    bid = k['id'][6:]; card = [c for c in k['children'] if c['id'].endswith('-card')][0]
    S[bid] = dict(t=k['time'], ft=[loc2film(k['time'][0]), loc2film(k['time'][1])], stretch=k['stretch'], card=card)
P(f'slates: {len(S)}; local {kids[0]["time"][0]:.3f}-{kids[-1]["time"][1]:.3f}; film {S[kids[0]["id"][6:]]["ft"][0]:.3f}-{S[kids[-1]["id"][6:]]["ft"][1]:.3f}')

# ---- 3. no slate over a built stretch
built_w = [(bid, v['s'], v['e']) for bid, v in beats if v['built']]
ov = []
for bid, v in S.items():
    if frags.get(bid, {}).get('built'): ov.append((bid, 'slate for BUILT beat'))
    for b2, s2, e2 in built_w:
        o = min(v['ft'][1], e2) - max(v['ft'][0], s2)
        if o > 0.36: ov.append((bid, b2, round(o, 3)))
P('3 slate over built stretch (>0.36 s, film time):', ov or 'none')

# ---- 4. coverage + alignment
miss = []; al = []
for bid, v in beats:
    if v['built'] or v['s'] < 296: continue
    if bid not in S: miss.append(bid); continue
    al.append((bid, round(S[bid]['ft'][0] - v['s'], 3), round(S[bid]['ft'][1] - v['e'], 3)))
P('4 unbuilt beats w/o slate:', miss or 'none')
ds = sorted(set(a[1] for a in al)); de = sorted(set(a[2] for a in al))
P('4 slate film start - beat start: distinct', ds[:6], '| end - beat end:', de[:6])
P('4 first slates:', al[:3])
order = sorted(S.items(), key=lambda kv: kv[1]['ft'][0]); gaps = []
for (a, va), (b, vb) in zip(order, order[1:]):
    g = vb['ft'][0] - va['ft'][1]
    if g > 0.001:
        cov = sorted((s2, e2, b2) for b2, s2, e2 in built_w if e2 > va['ft'][1] - 0.01 and s2 < vb['ft'][0] + 0.01)
        ok = bool(cov) and cov[0][0] <= va['ft'][1] + 0.01 and cov[-1][1] >= vb['ft'][0] - 0.01 and all(y[0] <= x[1] + 0.01 for x, y in zip(cov, cov[1:]))
        gaps.append((a, b, round(g, 3), f'built beats {cov[0][2]}..{cov[-1][2]} film {cov[0][0]:.3f}-{cov[-1][1]:.3f} ' + ('contiguous' if ok else 'NOT contiguous') if cov else 'UNCOVERED'))
P('4 gaps between consecutive slates:', gaps or 'none')
# built-stretch group windows (local cues) vs slate edges (local)
J = scene_include.load(str(ROOT)); cues = J.get('cues', {})
def cv_(k):
    v = cues.get(k); return v if isinstance(v, (int, float)) else (v or {}).get('t', v)
loc = sorted((v['t'][0], v['t'][1], bid) for bid, v in S.items())
for ci, co in (('b041-in', 'b041-out'), ('b082-in', 'b082-out')):
    i, o = cv_(ci), cv_(co)
    before = max((x for x in loc if x[0] < o), key=lambda x: x[1], default=None) if False else [x for x in loc if x[1] <= i + 0.5]
    after = [x for x in loc if x[0] >= o - 0.5]
    eb = before[-1] if before else None; sa = after[0] if after else None
    P(f'   built group {ci}..{co} local {i}-{o}: prev slate end {eb and (eb[2], round(eb[1],4))} (gap {eb and round(i-eb[1],4)}); next slate start {sa and (sa[2], round(sa[0],4))} (gap {sa and round(sa[0]-o,4)})')
lb = [v for bid, v in beats if v['built']]
# ---- 5. drift tracks
tr = sl['tracks']; lo = kids[0]['time'][0]; hi = kids[-1]['time'][1]
for n in ('slate-drift-x', 'slate-drift-y', 'slate-drift-scale'):
    k = tr[n]; ts = [p[0] for p in k]
    mx = max(b - a for a, b in zip(ts, ts[1:]))
    still = 0; run = 0
    for a, b in zip(k, k[1:]):
        run = run + (b[0] - a[0]) if abs(b[1] - a[1]) < 1e-9 else 0; still = max(still, run)
    P(f'5 {n}: {len(k)} keys {ts[0]:.2f}-{ts[-1]:.2f} (need {lo:.2f}-{hi:.2f}) max key gap {mx:.2f}s longest flat {still:.2f}s range {min(p[1] for p in k):.3f}..{max(p[1] for p in k):.3f}')
# speed of x drift px/frame
k = tr['slate-drift-x']; v = max(abs(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(k, k[1:])) / 30
P(f'5 peak x drift {v:.3f} px/frame (ceiling 6)')

# ---- 6. cards
mism = []; caps = []; short = []; Sh = []
TAGC = None
for bid, v in S.items():
    c = v['card']; a = sl['assets'][c['asset']]; f = SC / a['src']
    d = f.read_bytes()
    if hashlib.sha256(d).hexdigest() != a['sha256']: Sh.append(bid)
    im = Image.open(f).convert('RGBA'); W, H = im.size; bw, bh = c['box'][2], c['box'][3]
    sc = bw / W
    if abs(bh / H - sc) > 0.01: mism.append((bid, 'aspect', W, H, c['box']))
    # cap height: ink rows of the all-caps tag line (first text line), pad 44
    px = im.load(); rows = []
    for y in range(30, min(H, 140)):
        if any(px[x, y][0] > 150 for x in range(44, min(W, 700), 2)): rows.append(y)
    if rows:
        # first contiguous run
        run = [rows[0]]
        for y in rows[1:]:
            if y == run[-1] + 1: run.append(y)
            else: break
        caps.append((bid, round(len(run) * sc, 1)))
    op = c['tracks']['opacity']; full = op[2][0] - op[1][0]
    need = max(0.83, len(frags[bid]['narr']) / 17)
    if full < need: short.append((bid, round(full, 2), round(need, 2)))
P('6 card sha mismatches:', Sh or 'none', '| box/aspect issues:', mism[:5] or 'none')
cv = [c[1] for c in caps]; P(f'6 tag cap height at 720p: min {min(cv)} max {max(cv)} (floor 27, target 34); low:', [c for c in caps if c[1] < 34][:5])
P(f'6 cards fully shown < max(0.83, chars/17) [advisory §6]: {len(short)}/{len(S)} e.g. {short[:4]}')
def lum(c):
    def f(x): x /= 255; return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])
def cr(a, b): la, lb_ = sorted([lum(a), lum(b)], reverse=True); return (la + 0.05) / (lb_ + 0.05)
pan = (31, 24, 18); al_ = 232 / 255
for name, col in (('text', (246, 237, 220)), ('title', (240, 194, 116)), ('tag', (214, 196, 168))):
    worst = min(cr(col, tuple(al_ * p + (1 - al_) * b for p, b in zip(pan, bg))) for bg in ((255, 255, 255), (0, 0, 0)))
    P(f'6 contrast {name} worst case (panel 91% over white): {worst:.2f}:1')

# ---- 7. voice continuity
clips = []
for run in J['audio']:
    for c in (run if isinstance(run, list) else [run]):
        if isinstance(c, dict) and 'time' in c and str(c.get('asset', '')).startswith(('ravi', 'hadi', 'voice', 'clone')) or (isinstance(c, dict) and 'voice' in str(c.get('id', ''))):
            clips.append((c['time'][0], c['time'][1], c['id']))
clips.sort(); vc = [c for c in clips if c[1] > 290 and c[0] < 835]
gs = [(round(b[0] - a[1], 2), a[2], b[2]) for a, b in zip(vc, vc[1:])]
P(f'7 voice clips 290-835 s: {len(vc)}, first {vc[0]}, last {vc[-1]}')
P(f'7 gaps: median {sorted(g[0] for g in gs)[len(gs)//2]} max {max(gs)} ; >1.5 s: {[g for g in gs if g[0] > 1.5]}')
P(f'7 overlaps: {[g for g in gs if g[0] < 0]}')
pathlib.Path(T.parent / 'review_d' / f'check_{(SHA or "local")[:7]}.txt').write_text('\n'.join(out) + '\n')
