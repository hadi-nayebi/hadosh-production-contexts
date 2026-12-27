"""Timeline PNGs: words on top, grid strength (kit numbers) below, current vs proposed.  python3 plot.py"""
import json, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, '.')
import analyze as A
from proposal import PROPOSED

def words(u):
    return json.load(open('words-voice-u%d.json' % u)) if u in (5, 6) else json.load(open('words-u%d.json' % u))

def env(e):
    return A.envelope(e)[1]

def panel(ax, e, p, u, title):
    a = min(e['appear'], p['appear']) - 40; b = max(e['leave'], p['leave']) + 30
    W = [w for w in words(u) if w['f1'] >= a and w['f0'] <= b]
    for i, w in enumerate(W):
        ax.text((w['f0'] + w['f1']) / 2, 1.32 + .13 * (i % 2), w['w'], ha='center', va='bottom', fontsize=11)
        ax.plot([w['f0'], w['f1']], [1.27, 1.27], color='#231A12', lw=3, solid_capstyle='butt')
    for name, ee, col in (('now', e, '#B16D19'), ('proposed', p, '#00595B')):
        rows = env(ee)
        ax.fill_between([r[0] for r in rows], [r[1] for r in rows], color=col, alpha=.25 if name == 'now' else .18)
        ax.plot([r[0] for r in rows], [r[1] for r in rows], color=col, lw=2.5, label='grid %s (%.1f s on screen, %.1f s at full)' % (
            name, (ee['leave'] - ee['appear']) / 30, sum(1 for r in rows if r[1] >= .9) / 30))
        pk = ee['word'] + 4
        ax.axvline(pk, color=col, ls=':', lw=1.5)
    ax.set_xlim(a, b); ax.set_ylim(0, 1.6); ax.set_yticks([0, .5, 1]); ax.set_yticklabels(['off', 'half', 'full'], fontsize=10)
    ax.set_title(title, fontsize=14, loc='left', fontweight='bold')
    ax.set_xlabel('frame (30 per second)  ·  dotted line = pulse peak', fontsize=10)
    ax.legend(loc='lower left', fontsize=10, frameon=False, bbox_to_anchor=(0, -.62), ncol=1)
    ax.grid(axis='x', alpha=.2)

if __name__ == '__main__':
    for u in (5, 6):
        ev = [e for e in A.EVENTS if e['unit'] == u]
        fig, axs = plt.subplots(len(ev), 1, figsize=(10.8, 4.6 * len(ev)), dpi=100)
        axs = axs if len(ev) > 1 else [axs]
        for ax, e in zip(axs, ev):
            p = PROPOSED.get('U%d %s' % (u, e['name']), e)
            panel(ax, e, p, u, 'Unit %d · grid %s' % (u, e['name']))
        fig.tight_layout(h_pad=5.5); fig.savefig('timeline-u%d.png' % u); plt.close(fig)
    # Unit 4 reference: measured aqua pixel count of the delivered Unit 4 v4 (the approved source grid)
    c = json.load(open('u4-aqua.json')); ref = sorted(c[250:480])[115]
    fig, ax = plt.subplots(figsize=(10.8, 4.2), dpi=100)
    W = [w for w in words(4) if 100 <= w['f0'] <= 560]
    for i, w in enumerate(W):
        ax.text((w['f0'] + w['f1']) / 2, 1.32 + .13 * (i % 2), w['w'], ha='center', va='bottom', fontsize=8)
        ax.plot([w['f0'], w['f1']], [1.27, 1.27], color='#231A12', lw=3, solid_capstyle='butt')
    ax.plot(range(101, 561), [min(1.15, v / ref) for v in c[100:560]], color='#00595B', lw=2)
    ax.set_xlim(100, 560); ax.set_ylim(0, 1.6); ax.set_yticks([0, .5, 1]); ax.set_yticklabels(['off', 'half', 'full'])
    ax.set_title('Unit 4 · source grid you approved (measured from the film): ~12 s on screen, ~10 s held', loc='left', fontsize=12, fontweight='bold')
    ax.set_xlabel('frame (30 per second)  ·  grid strength = lit grid pixels in the delivered Unit 4 v4', fontsize=10)
    fig.tight_layout(); fig.savefig('timeline-u4.png'); plt.close(fig)
    print('ok')
