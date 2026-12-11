#!/usr/bin/env python3
"""Decision-ready hierarchy grid, banded by Hadi's 17 ARC steps (Hadi 16:35 skeleton; 17:15: the six old groups
must not appear anywhere). Read-only. Draws one phone PNG.
Hierarchy: video -> ARC step (1..17, HADI_ARC_20261211-1635.md) -> collection -> beat.
Beat->step mapping = the Dashboard's shared one (hidden_files/dashboard/arc.py: front-matter `arc:` tag, else the
ARC table range; where the table says '?' the beats are SHARED by the neighbouring steps = split not decided).
Columns: 10 decision rows (decisions.py) | 11 context rows (completeness.py). Before = 15:58 (commit 641e59f).
  grid_draw.py <old_scores.json> <out.png>"""
import sys, os, json, glob, re, statistics, datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/dashboard'))
import completeness as C, decisions as D, arc as A
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

DSHORT = {'camera': 'CAM', 'motion': 'MOVE', 'asset_n': 'HOW\nMANY', 'asset_type': 'KIND', 'text': 'TEXT',
          'transition': 'TRANS', 'audio': 'AUDIO', 'handoff': 'HAND', 'style': 'STYLE', 'arc': 'ARC'}
CSHORT = {'clock': 'CLOCK', 'cut': 'CUT', 'frames': 'OURS', 'live': 'LIVE', 'chatgpt': 'GPT', 'hadi': 'HADI',
          'style': 'STYLE', 'concepts': 'CONC', 'audio': 'AUDIO', 'assets': 'ASSET', 'handoff': 'HAND'}
GREEN, RED, NA, BG, INK, MUT = '#2e9e5b', '#f3c2b4', '#ecebe8', '#fffdf8', '#1d1d1b', '#7a746a'
NEWG, AMBER = '#7fd6a0', '#d68a00'


def cites_arc(path):
    return bool(re.search(r'ARC-(\d+|13ARROW)\b', open(path, encoding='utf-8', errors='replace').read()))


def fm_tag(path):
    txt = open(path, encoding='utf-8', errors='replace').read()
    if txt.startswith('---'):
        m = re.search(r'^arc:\s*"?ARC-?(\d+)', txt.split('---\n', 2)[1], re.M)
        if m: return int(m.group(1))
    t = re.search(r'^- \*\*arc\*\*: ARC-(\d+)', txt, re.M)   # beat's own tag line (CTX-ARC-TAG-1716)
    return int(t.group(1)) if t else None


def col(n):
    return GREEN if n >= 50 else (AMBER if n >= 20 else '#d64541')


def main(oldp, out):
    old = json.load(open(oldp))['old']
    files = sorted((f for f in glob.glob(os.path.join(HERE, 'B*.md')) if re.match(r'B\d', os.path.basename(f)) and '-ALT-' not in f),
                   key=lambda f: (C.num(os.path.basename(f)), os.path.basename(f)))
    beats, tags, ntag = {}, {}, 0
    for f in files:
        b = os.path.basename(f)[:-3]; det = C.detail(f); dec = D.score_decisions(f)
        t = fm_tag(f)
        if t: tags[b] = t
        ntag += cites_arc(f)
        beats[b] = {'b': b, 'n': C.num(b), 'coll': det['collection'] or '?', 'ctx': det['met'], 'cs': det['score'],
                    'dec': dec['rows'], 'ds': 100 * dec['score'], 'o': old.get(b)}
    steps = A.parse_table(open(A.ARC_FILE, encoding='utf-8').read())
    asg = A.assign(steps, list(beats), tags)
    bands = {}
    for b, (ns, firm) in asg.items(): bands.setdefault(tuple(ns), []).append(b)
    bands = sorted(((k, sorted(v, key=A._num)) for k, v in bands.items()), key=lambda kv: kv[0][0])

    def stats(ids):
        bs = [beats[b] for b in ids]; ob = [b for b in bs if b['o']]
        if not bs: return (0, 0, 0, 0)
        return (statistics.mean(100 * b['o']['ds'] for b in ob) if ob else 0, statistics.mean(b['ds'] for b in bs),
                statistics.mean(b['o']['cs'] for b in ob) if ob else 0, statistics.mean(b['cs'] for b in bs))
    step_ids = {s['n']: sorted([b for b, (ns, f) in asg.items() if s['n'] in ns], key=A._num) for s in steps}
    step_stats = {n: stats(ids) for n, ids in step_ids.items()}

    ncol = len(D.DKEYS) + len(C.REQS)
    W = 1080; L = 150; gap = 14; cw = (W - L - 20 - gap) / ncol
    RH = 15; SH = 46; BRH = 28; CH = 4; SROW = 62
    y0 = 360
    top = y0 + 70 + 17 * SROW + 30
    ncoll = sum(len({beats[b]['coll'] for b in ids}) for k, ids in bands)
    H = top + 140 + sum(len(k) * SH + (BRH if len(k) > 1 else 0) + 10 for k, _ in bands) + ncoll * CH + len(beats) * RH + 160
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis('off'); fig.patch.set_facecolor(BG)
    now = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%H:%M')
    T = lambda x, y, s, **k: ax.text(x, y, s, color=k.pop('c', INK), **k)
    T(40, 60, 'DECISION GRID', fontsize=40, weight='black', va='center')
    T(40, 108, f'Section Zero · 124 beats · 17 ARC steps · {now} EST', fontsize=17, c=MUT, va='center')

    def big(x, lab, a, b):
        T(x, 165, lab, fontsize=15, weight='bold', c=MUT, va='center')
        T(x, 222, f'{a:.0f}%', fontsize=30, weight='bold', c=MUT, va='center')
        T(x + 120, 222, '→', fontsize=30, c=MUT, va='center')
        T(x + 175, 222, f'{b:.0f}%', fontsize=46, weight='black', c='#c0392b', va='center')
    allb = list(beats.values()); ob = [x for x in allb if x['o']]
    big(40, 'DECISIONS READY', statistics.mean(100 * x['o']['ds'] for x in ob), statistics.mean(x['ds'] for x in allb))
    big(560, 'CONTEXT GATHERED', statistics.mean(x['o']['cs'] for x in ob), statistics.mean(x['cs'] for x in allb))
    T(40, 272, f'before = 15:58 today · now = {now} · decision-ready beats: 0 / 124', fontsize=15, c=MUT, va='center')
    T(40, 308, f'ARC tags in beat files: {ntag}/124', fontsize=22, weight='black', c='#c0392b' if ntag < 62 else GREEN, va='center')

    T(40, y0, 'BY ARC STEP  (grey = 15:58 · colour = now)', fontsize=18, weight='bold', va='center')
    bx, bw = 575, 165
    T(bx, y0 + 32, 'decisions', fontsize=13, c=MUT, va='center'); T(bx + bw + 75, y0 + 32, 'context', fontsize=13, c=MUT, va='center')
    for i, s in enumerate(steps):
        y = y0 + 80 + i * SROW
        od, nd, oc, nc = step_stats[s['n']]
        ids = step_ids[s['n']]
        shared = bool(ids) and len(asg[ids[0]][0]) > 1
        T(40, y, f"{s['n']}", fontsize=26, weight='black', va='center')
        T(98, y - 11, s['unit'], fontsize=13.5 if len(s['unit']) < 34 else 12, weight='bold', va='center')
        rng = f"{ids[0]}–{ids[-1]} · {len(ids)} beats" if ids else 'no beats'
        T(98, y + 13, rng + ('  · shared range' if shared else ''), fontsize=10, c=AMBER if shared else MUT, va='center',
          weight='bold' if shared else 'normal')
        for o, n, x0 in [(od, nd, bx), (oc, nc, bx + bw + 75)]:
            ax.add_patch(Rectangle((x0, y - 16), bw, 12, color='#ece7dc'))
            ax.add_patch(Rectangle((x0, y - 16), bw * o / 100, 12, color='#b9b2a5'))
            ax.add_patch(Rectangle((x0, y + 0), max(bw * n / 100, 2), 14, color=col(n)))
            T(x0 + bw + 8, y + 1, f'{n:.0f}', fontsize=17, weight='black', va='center')

    y = top
    T(40, y, 'EVERY BEAT · what is decided', fontsize=20, weight='bold', va='center')
    y += 30
    ax.add_patch(Rectangle((L, y), cw * len(D.DKEYS), 22, color='#1d1d1b'))
    ax.add_patch(Rectangle((L + cw * len(D.DKEYS) + gap, y), cw * len(C.REQS), 22, color='#5d6d7e'))
    T(L + cw * len(D.DKEYS) / 2, y + 11, 'DECISIONS', fontsize=13, weight='black', c='white', ha='center', va='center')
    T(L + cw * len(D.DKEYS) + gap + cw * len(C.REQS) / 2, y + 11, 'CONTEXT', fontsize=13, weight='black', c='white', ha='center', va='center')
    y += 26
    cols = [('d', k) for k in D.DKEYS] + [('c', k) for k in C.REQS]
    xs = [L + i * cw + (gap if i >= len(D.DKEYS) else 0) for i in range(ncol)]
    for (kind, k), x in zip(cols, xs):
        T(x + cw / 2, y + 40, (DSHORT if kind == 'd' else CSHORT)[k], fontsize=8, weight='bold', rotation=90, ha='center', va='center')
    y += 84
    sname = {s['n']: s for s in steps}
    for key, ids in bands:
        y_br = y; ind = 16 if len(key) > 1 else 0
        for n in key:
            s = sname[n]; nd = step_stats[n][1]
            ax.add_patch(Rectangle((20 + ind, y), W - 40 - ind, SH - 5, color='#efe9dd'))
            T(30 + ind, y + SH / 2 - 2, f"ARC {n}", fontsize=15, weight='black', va='center')
            T(30 + ind + 95, y + SH / 2 - 2, s['unit'][:44], fontsize=14, weight='bold', va='center')
            T(W - 30, y + SH / 2 - 2, f'{nd:.0f}%', fontsize=20, weight='black', ha='right', va='center')
            y += SH
        if len(key) > 1:
            T(30 + ind, y + BRH / 2 - 2, f'shared — split not decided (Hadi v2) · ARC {key[0]}–{key[-1]} · {ids[0]}–{ids[-1]}',
              fontsize=11.5, weight='bold', c=AMBER, va='center')
            y += BRH
        groups = []
        for b in ids:
            c = beats[b]['coll']
            if not groups or groups[-1][0] != c: groups.append((c, []))
            groups[-1][1].append(beats[b])
        for coll, cb in groups:
            y += CH
            for bt in cb:
                T(L - 8, y + RH / 2, bt['b'], fontsize=7.5, ha='right', va='center', c=INK if bt['n'] <= 39 else MUT)
                for (kind, k), x in zip(cols, xs):
                    v = bt['dec'][k] if kind == 'd' else bt['ctx'][k]
                    was = (bt['o']['dec'] if kind == 'd' else bt['o']['ctx']).get(k) if bt['o'] else None
                    colr = NA if v is None else (RED if not v else (NEWG if not was else GREEN))
                    ax.add_patch(Rectangle((x + 1, y + 1), cw - 2, RH - 2, color=colr))
                y += RH
            if len(cb) >= 2:
                T(30 + ind, y - RH * len(cb) / 2, coll.replace('b', 'B', 1)[:12], fontsize=7, c=MUT, va='center')
        if len(key) > 1:
            ax.add_patch(Rectangle((22, y_br), 6, y - y_br, color=AMBER))
        y += 10
    y += 20
    for j, (colr, lab) in enumerate([(GREEN, 'decided (had it)'), (NEWG, 'new since 15:58'), (RED, 'still to decide'), (NA, 'n/a')]):
        x = 40 + j * 255
        ax.add_patch(Rectangle((x, y), 34, 22, color=colr, ec='#c9c2b5', lw=0.8))
        T(x + 44, y + 11, lab, fontsize=15, va='center')
    T(40, y + 60, 'Cell = beat file has a sourced row naming that choice. Heading alone = no. Live film = B001–B039 (dark labels).',
      fontsize=11, c=MUT, va='center')
    T(40, y + 84, 'Steps + ranges: HADI_ARC_20261211-1635.md v1.1 via dashboard arc.py · amber bar = shared range, split not decided',
      fontsize=11, c=MUT, va='center')
    fig.savefig(out, dpi=100, facecolor=BG); print(out, W, H)
    res = []
    for s in steps:
        od, nd, oc, nc = step_stats[s['n']]
        res.append({'arc': s['n'], 'unit': s['unit'], 'beats': len(step_ids[s['n']]), 'dec_before': round(od, 1), 'dec_now': round(nd, 1),
                    'ctx_before': round(oc, 1), 'ctx_now': round(nc, 1), 'shared': bool(step_ids[s['n']]) and len(asg[step_ids[s['n']][0]][0]) > 1})
        print(f"ARC-{s['n']:>2} {s['unit'][:34]:34} dec {od:4.1f}->{nd:4.1f}  ctx {oc:4.1f}->{nc:4.1f}  beats {len(step_ids[s['n']])}")
    print('ARC tagged', ntag, '/', len(beats))
    return res, ntag


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
