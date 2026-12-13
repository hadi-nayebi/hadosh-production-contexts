"""Unit 14 v1 Blender shots (P5 token-space flash, P6 one word's arrow + threads from the words before it). Written BEFORE render (PROMPTS.md)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
def row(words, u0=0.06, cw=0.0145, gap=0.024):
    out = []; u = u0
    for w in words:
        wd = len(w) * cw; out.append([w, round(u + wd / 2, 4)]); u += wd + gap
    return out
R = 'The river rose over its bank.'.split(); E = dict(eye=[0, -20, 0], target=[0, 0, 0])
shots = [dict(panel=5, beat='B106.3', kind='u14_token', **E),
         dict(panel=6, beat='B106.4', kind='one', s1=dict(words=row(R, u0=0.14, cw=0.02, gap=0.035), v=0.66, k=1.25, threads='from_bank',
              dimw=[0, 1, 2, 3, 4], col={'5': '#5fe0d6'}, turn={'5': -0.55}), **E)]
for s in shots: s.setdefault('samples', 128); s.setdefault('lens', 35)
json.dump(dict(shots=shots), open(os.path.join(H, 'shots_u14_v2.json'), 'w'), indent=1); print(len(shots), 'shots')
