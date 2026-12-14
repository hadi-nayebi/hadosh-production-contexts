"""Unit 12 v3 chunk A shot specs (row 30512 ESC-RENDER-U12-A-2210, from v2). Written BEFORE any render (PROMPTS.md).
Screen-anchored sentence rows; each word has its own short 3D tube arrow; the SAME word gets the SAME arrow everywhere
(so both banks are identical, B099.2). Threads = tube arcs, thickness = amount lent (WEIGHT), never labelled.
No local space is shown in Unit 12 (13-arrow rule does not trigger); families are bundles of near-parallel arrows
from staggered bases (not a fan from one origin); token space / language space = 3D stars (depth, not flat)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
def row(words, u0=0.06, cw=0.0145, gap=0.024):
    out = []; u = u0
    for w in words:
        wd = len(w) * cw; out.append([w, round(u + wd / 2, 4)]); u += wd + gap
    return out
R = 'The river rose over its bank.'.split(); C = 'She paid the cash into the bank.'.split()
RW = row(R); CW = row(C)
E = dict(eye=[0, -20, 0], target=[0, 0, 0])
shots = [
 dict(panel=1, beat='B099', kind='p1_bank', **E),
 dict(panel=2, beat='B099.1', kind='two', s1=dict(words=RW, v=0.78), s2=dict(words=CW, v=0.38, turn={'0': -0.85, '1': 0.35}), **E),  # v3: She/paid uncrossed
 dict(panel=3, beat='B099.2', kind='p3_sums', s1=dict(words=RW, v=0.80, k=0.8), s2=dict(words=CW, v=0.40, k=0.8), **E),
 dict(panel=4, beat='B099.3', kind='two', s1=dict(words=RW, v=0.78, glow_all=True, underline=True, threads=None), s2=dict(words=CW, v=0.38, dim=0.35, turn={'0': -0.85, '1': 0.35}), **E),  # v3: same uncrossing as P2
 dict(panel=5, beat='B100', kind='two', s1=dict(words=RW, v=0.78, bright=[0, 1, 2, 3, 4], dimw=[5]), s2=dict(words=CW, v=0.38, bright=[0, 1, 2, 3, 4, 5], dimw=[6]), **E),
 dict(panel=6, beat='B100.1', kind='p6_borrow', s1=dict(words=RW, v=0.78, threads='from_bank', col={'5': '#5fe0d6'}, turn={'5': -0.5}),
      s2=dict(words=CW, v=0.38, threads='from_bank', col={'6': '#ffc46b'}, turn={'6': 0.6}), **E),
 dict(panel=7, beat='B100.2', kind='one', s1=dict(words=row(R, u0=0.12, cw=0.02, gap=0.035), v=0.62, k=1.25, threads='all_all',
      turn={'1': 0.25, '2': -0.3, '3': 0.2, '4': -0.2, '5': -0.45}), **E),
 dict(panel=8, beat='B100.3', kind='one', s1=dict(words=row(R, u0=0.12, cw=0.02, gap=0.035), v=0.62, k=1.25, threads='from_bank', bright=[1], dimw=[0]), **E),
 dict(panel=9, beat='B100.4', kind='p9_stack', stack_words=row(R, u0=0.10, cw=0.017, gap=0.03), **E),
 dict(panel=10, beat='B101', kind='p10_paper', **E),
 dict(panel=11, beat='B101.1', kind='p11_window', river=row(R, u0=0.40, cw=0.0105, gap=0.017), **E),
 dict(panel=12, beat='B101.1', kind='p11_window', reach=True, river=row(R, u0=0.40, cw=0.0105, gap=0.017), **E),
 dict(panel=13, beat='B101.2', kind='one', s1=dict(words=row(R, u0=0.12, cw=0.02, gap=0.035), v=0.62, k=1.25, threads='unsure', vault=True, dim=0.8, col={'5': '#c9a8ff'}), samples=96, **E),
 dict(panel=14, beat='B102', kind='p14_lang', s1=dict(words=row(R, u0=0.62, cw=0.0105, gap=0.017), v=0.14, k=0.7, dim=0.6), **E),
 dict(panel=15, beat='B102.1', kind='one', s1=dict(words=row(R[:-1] + ['bank,', 'and', 'flooded', 'the', '____'], u0=0.08, cw=0.0150, gap=0.026), v=0.62, k=1.1), **E),
 dict(panel=16, beat='B102.2', kind='p16_streams', **E),
 dict(panel=17, beat='B102.3', kind='one', s1=dict(words=row(R[:-1] + ['bank,', 'and', 'flooded', 'the', '____'], u0=0.08, cw=0.0150, gap=0.026), v=0.62, k=1.1,
      threads='to_blank', blank_pulse=True), **E),
]
for s in shots: s.setdefault('samples', 40); s.setdefault('lens', 35)
json.dump(dict(shots=shots), open(os.path.join(H, 'shots_u12_v3.json'), 'w'), indent=1)
print(len(shots), 'shots')
