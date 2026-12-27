"""Build Unit 4 inventory + rationale (csv/md/json) and coverage checks. Read-only on sources."""
import csv, json, sys, re, numpy as np
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path.insert(0, str(HERE)); from inventory_data_u4 import E
U = json.load(open(ROOT.parent / 'work/cut16/opening/sound/u4.json'))
words = [(f, w) for b in U['beats'] for f, w in b['words']]
OUT = ROOT
OFF = 8249
def lt(f): s = (f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)
def ft(f): s = (OFF + f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)
rows = []
for i, (cat, what, where, a, b, drv, why, src, crit, verdict, on) in enumerate(sorted(E, key=lambda e: (e[3], e[4])), 1):
    ws = [(f, w) for f, w in words if a <= f <= b] if b - a < 1000 else []
    rows.append(dict(ID='U4-%02d' % i, Category=cat, What=what, Where=where, Start=a, End=b, LocalStart=lt(a), LocalEnd=lt(b),
        FilmStart=ft(a), FilmEnd=ft(b), Dur='%.2f' % ((b - a + 1) / 30), Words=' '.join(w for _, w in ws),
        WordTimes='; '.join('%s F%d %s' % (w, f, lt(f)) for f, w in ws), Driver=drv, Reason=why, Source=src, Critique=crit, Verdict=verdict, Overnight=on))
ev = []
for l in open(ROOT / 'work/events_raw.txt'):
    m = re.match(r'\s*(\d+)-\s*(\d+) ', l); ev.append((int(m[1]), int(m[2]), l[12:90].strip()))
cov = np.zeros(1910, bool)
for r in rows:
    if r['End'] - r['Start'] < 1000: cov[r['Start']:r['End'] + 1] = True
unc_ev = [e for e in ev if not cov[max(e[0], 1) + 1:e[1] + 1].all() and e[1] > e[0] + 1]
cnt = np.load(ROOT / 'work/film16_u4_cnt.npy'); vid = [i + 1 for i in range(len(cnt)) if cnt[i] > 20 and i > 0]
unc_vid = [f for f in vid if not cov[f]]
H1 = ['ID', 'Category', 'What', 'Where', 'Start', 'End', 'LocalStart', 'LocalEnd', 'FilmStart', 'FilmEnd', 'Dur', 'Words', 'WordTimes', 'Driver']
H2 = ['ID', 'LocalStart', 'FilmStart', 'Start', 'End', 'What', 'Reason', 'Source', 'Critique', 'Verdict', 'Overnight']
NAMES = {'What': 'What happens', 'Start': 'Start frame', 'End': 'End frame', 'LocalStart': 'Local start', 'LocalEnd': 'Local end',
    'FilmStart': 'Cut 16 film start', 'FilmEnd': 'Cut 16 film end', 'Dur': 'Duration (s)', 'Words': 'Words spoken', 'WordTimes': 'Word timings', 'Driver': 'Blender driver', 'Overnight': 'Overnight decision'}
for name, H in (('inventory', H1), ('rationale', H2)):
    with open(OUT / f'unit4-{name}.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow([NAMES.get(h, h) for h in H]); [w.writerow([r[h] for h in H]) for r in rows]
cats = Counter(r['Category'] for r in rows); ver = Counter(r['Verdict'] for r in rows); on = Counter(r['Overnight'] for r in rows if r['Overnight'])
json.dump(dict(rows=rows, cats=cats, verdicts=ver, overnight=on, animated_intervals=len(ev), uncovered_intervals=unc_ev, video_changed_frames=len(vid),
               uncovered_video_frames=unc_vid), open(ROOT / 'logs/inventory_u4.json', 'w'), indent=1)
print(len(rows), cats.most_common(), ver, on); print('intervals', len(ev), 'uncovered', unc_ev[:30]); print('video', len(vid), 'uncovered', unc_vid[:60])
