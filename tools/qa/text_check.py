"""Measured text checks from the renderer's QA log (node tools/render.mjs --qa qa/text.json --every 0.25).

  python3 tools/qa/text_check.py qa/text.json [--out reviews/r4-text.md]

For every readable text (texture-flagged words are logged too: under 48 px they are dropped, from 48 px up they are checked for overlap) at every sample where it is at least 60% opaque:
  - effective size >= its class minimum: titles 80, must-read 63, secondary (source/inkS tiers) 48
  - its box inside title-safe (90%: 96..1824 x 54..1026)
  - no two readable boxes overlap (words on swarm tiles are checked against each other too; words on an angled face by their drawn quads)
  - no swarm tile is drawn over a word that is on screen (cross)
  - no on-screen string says 'learn' (narration may; on-screen claims about the model may not)
Samples wholly outside the frame, words smeared by more than SMEAR px of blur inside a declared whip window (a unit's mblur track), and words past the read window their
node declares (readUntil: the narration and the camera have left them, and they ride out of frame with their object) are counted
and listed by element, and checked only for overlap.
Exit 1 on any failure."""
import json, sys, re, glob, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
def whips():
    """Declared whip windows: every span of a unit's mblur track where the blur is above 0, merged."""
    W = []
    def walk(n):
        if isinstance(n, dict):
            m = n.get('mblur') if isinstance(n.get('mblur'), list) else (n.get('tracks') or {}).get('mblur')
            if isinstance(m, list) and m and all(isinstance(k, list) for k in m):
                ks = [k for k in m if isinstance(k[0], (int, float))]
                for k0, k1 in zip(ks, ks[1:]):          # a segment blurs if either end is above 0
                    if k0[1] > 0 or k1[1] > 0: W.append((k0[0], k1[0]))
                if ks and ks[-1][1] > 0: W.append((ks[-1][0], ks[-1][0] + 0.1))
            for v in n.values(): walk(v)
        elif isinstance(n, list):
            for v in n: walk(v)
    for f in sorted(glob.glob(os.path.join(ROOT, 'units', '*', 'unit.json'))): walk(json.load(open(f)))
    W = sorted(set(W)); M = []
    for a, b in W:
        if M and a <= M[-1][1]: M[-1] = (M[-1][0], max(M[-1][1], b))
        else: M.append((a, b))
    return M
WHIPS = whips()
def in_whip(t): return any(a - 0.05 <= t <= b + 0.05 for a, b in WHIPS)
SAFE = (96, 54, 1824, 1026)
TEXTURE_MIN = 48   # texture-flagged words (flying copies, print) at this size or more are checked for overlap
SMEAR = 40   # px of on-screen motion blur above which a word is a streak (a whip pan), not text to read
SECONDARY = {'source', 'sourceL', 'inkS'}; TITLE = {'title'}
def minimum(tier): return 80 if tier in TITLE else 48 if tier in SECONDARY else 63
def quad(x):
    if x.get('quad'): return x['quad']
    b = x['box']; return [[b[0], b[1]], [b[0]+b[2], b[1]], [b[0]+b[2], b[1]+b[3]], [b[0], b[1]+b[3]]]
def sat_depth(P, Q):
    """Penetration depth of two convex quads (separating-axis test): 0 or less means they do not overlap."""
    best = 1e9
    for poly in (P, Q):
        for k in range(len(poly)):
            (x1, y1), (x2, y2) = poly[k], poly[(k+1) % len(poly)]
            nx, ny = y1-y2, x2-x1; L = (nx*nx+ny*ny) ** 0.5
            if L == 0: continue
            nx, ny = nx/L, ny/L
            a = [px*nx+py*ny for px, py in P]; b = [px*nx+py*ny for px, py in Q]
            best = min(best, min(max(a), max(b)) - max(min(a), min(b)))
    return best
def main():
    src = sys.argv[1]; out = sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else None
    data = json.load(open(src)); fails = {}; n = 0; offframe = [0]; smeared = {}; after = {}; textured = {}
    def fail(kind, key, t, msg):
        k = (kind, key); f = fails.setdefault(k, {'kind': kind, 'key': key, 'from': t, 'to': t, 'msg': msg}); f['to'] = t
    for s in data:
        t = s['t']; vis = [x for x in s['texts'] if x['alpha'] >= 0.6 and not (x.get('texture') and x['px'] < TEXTURE_MIN)]   # texture print under 48 px carries nothing to read
        n += len(vis)
        cross = [x for x in vis if x.get('cross')]; vis = [x for x in vis if not x.get('cross')]
        for x in cross: fail('cross', f"{x['id']} over {x['cross']}", t, 'a swarm tile is drawn over a word on screen')
        for x in vis:
            b = x['box']
            if b[0] > 1920 or b[1] > 1080 or b[0]+b[2] < 0 or b[1]+b[3] < 0: offframe[0] += 1; continue   # wholly outside the frame: not seen
            if x.get('smear', 0) > SMEAR and in_whip(t): m = smeared.setdefault(x['id'], [t, t, 0]); m[1] = t; m[2] += 1; continue   # inside a declared whip pan's blur: a streak, not readable text
            key = f"{x['id']}:{x['text']}"
            if x.get('texture'): tx = textured.setdefault(x['id'], [t, t, 0]); tx[1] = t; tx[2] += 1; continue   # texture at a readable size: no size or safe check, but overlap is checked
            if x.get('after'): a = after.setdefault(x['id'], [t, t, 0]); a[1] = t; a[2] += 1; continue   # past its declared read window
            if x['px'] < minimum(x['tier']) - 0.5: fail('size', key, t, f"{x['px']:.0f}px < {minimum(x['tier'])} ({x['tier']})")
            b = x['box']
            if b[0] < SAFE[0]-1 or b[1] < SAFE[1]-1 or b[0]+b[2] > SAFE[2]+1 or b[1]+b[3] > SAFE[3]+1: fail('safe', key, t, 'outside title-safe ' + str([round(v) for v in b]))
            if re.search(r'\blearn', x['text'], re.I): fail('learn', key, t, 'on-screen text says learn')
        for i in range(len(vis)):
            for j in range(i+1, len(vis)):
                a, b = vis[i]['box'], vis[j]['box']
                if vis[i]['id'] == vis[j]['id'] and not (vis[i].get('swarm') and vis[j].get('swarm')): continue
                ox = min(a[0]+a[2], b[0]+b[2]) - max(a[0], b[0]); oy = min(a[1]+a[3], b[1]+b[3]) - max(a[1], b[1])
                if ox > 2 and oy > 2 and (vis[i].get('quad') or vis[j].get('quad')):   # a word on an angled face: test the drawn quads, not their axis-aligned bounds
                    d = sat_depth(quad(vis[i]), quad(vis[j]))
                    if d <= 2: continue
                    ox = oy = d
                if ox > 2 and oy > 2: fail('overlap', f"{vis[i]['id']}:{vis[i]['text']} x {vis[j]['id']}:{vis[j]['text']}", t, f'{ox:.0f}x{oy:.0f}px')
    rows = sorted(fails.values(), key=lambda f: f['from'])
    lines = [f"# Text check ({src}): {n} text samples, {len(rows)} failures", '', f"Not checked: {offframe[0]} samples wholly outside the frame, {sum(m[2] for m in smeared.values())} inside a declared whip pan's blur (more than {SMEAR} px, whip windows {', '.join(f'{a:.2f}-{b:.2f}' for a, b in WHIPS)}), {sum(a[2] for a in after.values())} past their read window (overlap still checked), {sum(a[2] for a in textured.values())} texture-flagged at 48 px or more (overlap still checked).", ''] + [f"- texture at a readable size: {k} {a[0]:.2f}-{a[1]:.2f} s ({a[2]} samples)" for k, a in sorted(textured.items(), key=lambda kv: kv[1][0])] + [f"- smeared in a whip: {k} {m[0]:.2f}-{m[1]:.2f} s ({m[2]} samples)" for k, m in sorted(smeared.items(), key=lambda kv: kv[1][0])] + [f"- after the read window: {k} {a[0]:.2f}-{a[1]:.2f} s ({a[2]} samples)" for k, a in sorted(after.items(), key=lambda kv: kv[1][0])] + ['', '| kind | element | from | to | detail |', '|---|---|---|---|---|']
    lines += [f"| {f['kind']} | {f['key']} | {f['from']:.2f} | {f['to']:.2f} | {f['msg']} |" for f in rows]
    txt = '\n'.join(lines); print(txt)
    if out: open(out, 'w').write(txt + '\n')
    sys.exit(1 if rows else 0)
main()
