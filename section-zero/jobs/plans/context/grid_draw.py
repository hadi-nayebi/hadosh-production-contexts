#!/usr/bin/env python3
"""Decision-ready hierarchy grid (Hadi 2026-12-11 17:01). Read-only. Draws one phone PNG.
Rows: video -> group (talking-point unit, ~ARC steps) -> collection -> beat. Columns: 10 decision rows
(decisions.py) | 11 context rows (completeness.py). Top strip: before (15:58, commit 641e59f) vs now per group.
  grid_draw.py <old_scores.json> <out.png>"""
import sys, os, json, glob, re, statistics, datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import completeness as C, decisions as D
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ARC_NOTE = {0: 'ARC 1–2 · Opening + 1D', 1: 'ARC 3 · 2D', 2: 'ARC 4 · 3D', 3: 'ARC 5–9 · computer, boatness, house',
            4: 'ARC 10–12 · sphere, language', 5: 'ARC 12–17 · highway → prediction'}
DSHORT = {'camera': 'CAM', 'motion': 'MOVE', 'asset_n': 'HOW\nMANY', 'asset_type': 'KIND', 'text': 'TEXT',
          'transition': 'TRANS', 'audio': 'AUDIO', 'handoff': 'HAND', 'style': 'STYLE', 'arc': 'ARC'}
CSHORT = {'clock': 'CLOCK', 'cut': 'CUT', 'frames': 'OURS', 'live': 'LIVE', 'chatgpt': 'GPT', 'hadi': 'HADI',
          'style': 'STYLE', 'concepts': 'CONC', 'audio': 'AUDIO', 'assets': 'ASSET', 'handoff': 'HAND'}
GREEN, RED, NA, BG, INK, MUT = '#2e9e5b', '#f3c2b4', '#ecebe8', '#fffdf8', '#1d1d1b', '#7a746a'
NEWG = '#7fd6a0'  # met now, not met before


def main(oldp, out):
    old = json.load(open(oldp))['old']
    files = sorted((f for f in glob.glob(os.path.join(HERE, 'B*.md')) if re.match(r'B\d', os.path.basename(f)) and '-ALT-' not in f),
                   key=lambda f: (C.num(os.path.basename(f)), os.path.basename(f)))
    beats = []
    for f in files:
        b = os.path.basename(f)[:-3]; det = C.detail(f); dec = D.score_decisions(f)
        beats.append({'b': b, 'n': C.num(b), 'g': C.unit_of(C.num(b)), 'coll': det['collection'] or '?', 'ctx': det['met'],
                      'cs': det['score'], 'dec': dec['rows'], 'ds': 100 * dec['score'], 'o': old.get(b)})
    ncol = len(D.DKEYS) + len(C.REQS)
    W = 1080; L = 150; gap = 14; cw = (W - L - 20 - gap) / ncol
    RH = 15; GH = 64; CH = 4
    colls = []
    for bt in beats:
        if not colls or colls[-1][0] != (bt['g'], bt['coll']): colls.append(((bt['g'], bt['coll']), []))
        colls[-1][1].append(bt)
    top = 820
    H = top + 110 + 6 * GH + len(colls) * CH + len(beats) * RH + 170
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis('off'); fig.patch.set_facecolor(BG)
    now = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%H:%M')
    T = lambda x, y, s, **k: ax.text(x, y, s, color=k.pop('c', INK), **k)
    T(40, 60, 'DECISION GRID', fontsize=40, weight='black', va='center')
    T(40, 108, f'Section Zero · 124 beats · {now} EST', fontsize=17, c=MUT, va='center')
    # headline numbers
    def big(x, lab, a, b, col):
        T(x, 165, lab, fontsize=15, weight='bold', c=MUT, va='center')
        T(x, 222, f'{a:.0f}%', fontsize=30, weight='bold', c=MUT, va='center')
        T(x + 120, 222, '→', fontsize=30, c=MUT, va='center')
        T(x + 175, 222, f'{b:.0f}%', fontsize=46, weight='black', c=col, va='center')
    octx = statistics.mean(v['cs'] for v in old.values()); nctx = statistics.mean(x['cs'] for x in beats)
    odec = 100 * statistics.mean(v['ds'] for v in old.values()); ndec = statistics.mean(x['ds'] for x in beats)
    big(40, 'DECISIONS READY', odec, ndec, '#c0392b'); big(560, 'CONTEXT GATHERED', octx, nctx, '#c0392b')
    T(40, 275, 'before = 15:58 today      now = ' + now + '      decision-ready beats: 0 / 124', fontsize=15, c=MUT, va='center')
    # before -> now strip per group
    y0 = 320
    T(40, y0, 'BY PART  (grey = 15:58 · colour = now)', fontsize=18, weight='bold', va='center')
    bx, bw = 500, 230
    T(bx, y0 + 34, 'decisions', fontsize=13, c=MUT, va='center'); T(bx + bw + 40, y0 + 34, 'context', fontsize=13, c=MUT, va='center')
    for i, u in enumerate(C.UNITS):
        y = y0 + 70 + i * 72
        bs = [x for x in beats if x['g'] == i]
        od = statistics.mean(100 * old[x['b']]['ds'] for x in bs if x['o']); nd = statistics.mean(x['ds'] for x in bs)
        oc = statistics.mean(old[x['b']]['cs'] for x in bs if x['o']); nc = statistics.mean(x['cs'] for x in bs)
        T(40, y, f'G{i+1}', fontsize=24, weight='black', va='center')
        T(95, y - 11, u[0], fontsize=13, weight='bold', va='center')
        T(95, y + 13, f'B{u[2]:03d}–B{u[3]:03d} · ' + ARC_NOTE[i].split(' · ')[0], fontsize=10, c=MUT, va='center')
        for j, (o, n, x0) in enumerate([(od, nd, bx), (oc, nc, bx + bw + 40)]):
            ax.add_patch(Rectangle((x0, y - 16), bw * 0.82, 13, color='#ece7dc'))
            ax.add_patch(Rectangle((x0, y - 16), bw * 0.82 * o / 100, 13, color='#b9b2a5'))
            ax.add_patch(Rectangle((x0, y + 1), bw * 0.82 * n / 100, 15, color=GREEN if n >= 50 else ('#f0a500' if n >= 20 else '#d64541')))
            T(x0 + bw * 0.82 + 8, y + 2, f'{n:.0f}', fontsize=17, weight='black', va='center')
    # grid header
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
    for i, u in enumerate(C.UNITS):
        bs = [x for x in beats if x['g'] == i]
        ax.add_patch(Rectangle((20, y), W - 40, GH - 6, color='#efe9dd'))
        T(30, y + 20, f'G{i+1}  {u[0]}', fontsize=16, weight='black', va='center')
        T(30, y + 44, ARC_NOTE[i] + ('' if i < 3 else '  (ARC map pending Hadi v2)'), fontsize=10, c=MUT, va='center')
        T(W - 30, y + 28, f'{statistics.mean(x["ds"] for x in bs):.0f}%', fontsize=24, weight='black', ha='right', va='center')
        y += GH
        for (g, coll), cb in colls:
            if g != i: continue
            y += CH
            for bt in cb:
                T(L - 8, y + RH / 2, bt['b'], fontsize=7.5, ha='right', va='center', c=INK if bt['n'] <= 39 else MUT)
                for (kind, k), x in zip(cols, xs):
                    v = bt['dec'][k] if kind == 'd' else bt['ctx'][k]
                    was = None
                    if bt['o']: was = (bt['o']['dec'] if kind == 'd' else bt['o']['ctx']).get(k)
                    colr = NA if v is None else (RED if not v else (NEWG if not was else GREEN))
                    ax.add_patch(Rectangle((x + 1, y + 1), cw - 2, RH - 2, color=colr))
                y += RH
            T(22, y - RH * len(cb) / 2, coll.replace('b', 'B', 1)[:12], fontsize=7, c=MUT, va='center')
    # legend
    y += 30
    for j, (colr, lab) in enumerate([(GREEN, 'decided (had it)'), (NEWG, 'new since 15:58'), (RED, 'still to decide'), (NA, 'n/a')]):
        x = 40 + j * 255
        ax.add_patch(Rectangle((x, y), 34, 22, color=colr, ec='#c9c2b5', lw=0.8))
        T(x + 44, y + 11, lab, fontsize=15, va='center')
    T(40, y + 60, 'Cell = beat file has a sourced row naming that choice. Heading alone = no. Live film = B001–B039 (dark labels).',
      fontsize=11, c=MUT, va='center')
    T(40, y + 84, 'Scripts: plans/context/decisions.py + completeness.py · data DECISIONS.json + COMPLETENESS.json',
      fontsize=11, c=MUT, va='center')
    fig.savefig(out, dpi=100, facecolor=BG); print(out, W, H)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
