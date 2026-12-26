"""Build Unit 2 inventory + rationale (csv/md/json) from inventory_data.E and word timings."""
import csv, json, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from inventory_data import E
U = json.load(open(ROOT.parent / 'work/cut13/opening/sound/u2.json'))
words = [(f, w, b['id']) for b in U['beats'] for f, w in b['words']]
OUT = Path.home() / 'workspace/your_files/section-zero-unit-2-visual-inventory'
OUT.mkdir(parents=True, exist_ok=True)

def lt(f): s = (f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)
def ft(f): s = 45.20 + (f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)

rows = []
for i, (cat, what, where, a, b, drv, why, src, crit, verdict) in enumerate(sorted(E, key=lambda e: (e[3], e[4])), 1):
    ws = [(f, w) for f, w, _ in words if a <= f <= b]
    rows.append(dict(ID='U2-%02d' % i, Category=cat, What=what, Where=where, Start=a, End=b,
                     LocalStart=lt(a), LocalEnd=lt(b), FilmStart=ft(a), FilmEnd=ft(b), Dur='%.2f' % ((b - a + 1) / 30),
                     Words=' '.join(w for _, w in ws), WordTimes='; '.join('%s F%d %s' % (w, f, lt(f)) for f, w in ws),
                     Driver=drv, Reason=why, Source=src, Critique=crit, Verdict=verdict))
H1 = ['ID', 'Category', 'What', 'Where', 'Start', 'End', 'LocalStart', 'LocalEnd', 'FilmStart', 'FilmEnd', 'Dur', 'Words', 'WordTimes', 'Driver']
H2 = ['ID', 'LocalStart', 'Start', 'End', 'What', 'Reason', 'Source', 'Critique', 'Verdict']
NAMES = {'What': 'What happens', 'Start': 'Start frame', 'End': 'End frame', 'LocalStart': 'Local start', 'LocalEnd': 'Local end',
         'FilmStart': 'Cut 14 film start', 'FilmEnd': 'Cut 14 film end', 'Dur': 'Duration (s)', 'Words': 'Words spoken',
         'WordTimes': 'Word timings', 'Driver': 'Blender driver'}
for name, H in (('inventory', H1), ('rationale', H2)):
    with open(OUT / f'unit2-{name}.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow([NAMES.get(h, h) for h in H]); [w.writerow([r[h] for h in H]) for r in rows]
cats = Counter(r['Category'] for r in rows); ver = Counter(r['Verdict'] for r in rows)
json.dump(dict(rows=rows, cats=cats, verdicts=ver), open(ROOT / 'logs/inventory.json', 'w'), indent=1)
print(len(rows), cats.most_common(), ver)
