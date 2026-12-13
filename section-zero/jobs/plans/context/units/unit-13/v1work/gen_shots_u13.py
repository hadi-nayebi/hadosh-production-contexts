"""Unit 13 v1 shot specs (row 12570 UPDF-MATCH-U13V1). Written BEFORE any render (PROMPTS.md).
Sphere = Unit 8 concept-sphere look: points on the shell only, inside hidden, no surface plane. Seeded (1313).
Screen-anchored sentence row: each word gets its own short 3D arrow under it (Unit 12 look); threads = tube arcs.
Candidate geometry: guess point G; fields nearest (0.16 rad), town second (0.21), village third (0.27), 2 unnamed dim.
Pick = town (not the nearest), per locked B103.7."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
def row(words, u0=0.08, v=0.80, cw=0.0145, gap=0.024):
    out = []; u = u0
    for w in words:
        wd = len(w) * cw; out.append([w, round(u + wd / 2, 4)]); u += wd + gap
    return out
S1 = 'The river rose over its bank, and flooded the'.split()
S1B = row(S1 + ['____'], u0=0.06, v=0.62)
GD = [0.55, -0.62, 0.56]            # guess direction (unit vector computed in scene)
cands = {'fields': (0.16, 20), 'town': (0.21, 150), 'village': (0.27, 255), 'u1': (0.24, 80), 'u2': (0.30, 320)}
EYE_FAR = [16.0, -19.0, 9.0]
def surf_eye(back=4.6, up=4.2, ahead=0.0): return dict(surface_cam=dict(dir=GD, back=back, up=up, ahead=ahead))
shots = [
 dict(panel=1, beat='B103', sentence=dict(words=S1B, blank=True, arrows=True, threads='faint_bank'), eye=[0, -20, 0], target=[0, 0, 0], sphere=None, v=0.62),
 dict(panel=2, beat='B103.1', sentence=dict(words=S1B, blank=True, arrows=True, dim=0.45, blank_pulse=True), eye=[0, -20, 0], target=[0, 0, 0], sphere=None, v=0.62),
 dict(panel=3, beat='B103.2', sentence=dict(words=S1B, blank=True, arrows=True, threads='last_all', ahead=True), eye=[0, -20, 0], target=[0, 0, 0], sphere=None, v=0.62),
 dict(panel=4, beat='B103.3', sphere=dict(n=1600, dim=0.9), guess_arrow=dict(frac=0.82), eye=EYE_FAR, target=[0, 0, 0], lens=35,
      sentence=dict(words=S1B, small=True, dim=0.5, v=0.12, u0=0.30)),
 dict(panel=5, beat='B103.4', sphere=dict(n=1600, dim=0.85), guess_point=dict(size=0.16, strength=16), eye=EYE_FAR, target=[0, 0, 0], lens=35),
 dict(panel=6, beat='B103.5', sphere=dict(n=1600, dim=0.9), guess_point=dict(size=0.07, strength=14), lens=30, **surf_eye(2.2, 1.5, 1.2)),
 dict(panel=7, beat='B103.6', sphere=dict(n=1600, dim=0.7, clear=0.33), guess_point=dict(size=0.06, strength=14), rings=[[0.42, 0.30], [0.33, 1.0]],
      cands=dict(c=cands, glow='even'), lens=30, **surf_eye()),
 dict(panel=8, beat='B103.7', sphere=dict(n=1600, dim=0.55, clear=0.33), guess_point=dict(size=0.06, strength=12), rings=[[0.33, 0.6]],
      cands=dict(c=cands, glow='closeness', pick='town'), lens=30, **surf_eye()),
 dict(panel=9, beat='B103.8', sphere=dict(n=1600, dim=0.5, clear=0.36), guess_point=dict(size=0.05, strength=8),
      cands=dict(c=cands, glow='bias', only=['town', 'village'], pick='town'), lens=30, **surf_eye(),
      bank=dict(u=0.16, v=0.28), pages=dict(town=0, village=0, around=6)),
 dict(panel=10, beat='B103.8', sphere=dict(n=1600, dim=0.5, clear=0.36), guess_point=dict(size=0.05, strength=8),
      cands=dict(c=cands, glow='bias', only=['town', 'village'], pick='town'), lens=30, **surf_eye(),
      bank=dict(u=0.16, v=0.28), pages=dict(town=7, village=2), pull=dict(to='town', strength=0.9)),
 dict(panel=11, beat='B103.9', sphere=dict(n=1600, dim=0.45, clear=0.36), guess_point=dict(size=0.05, strength=6),
      cands=dict(c=cands, glow='bias', only=['town', 'village'], pick='town', village_dim=True), lens=30, **surf_eye(),
      bank=dict(u=0.16, v=0.28), pages=dict(town=7, village=2, faint=True), pull=dict(to='town', strength=3.0)),
 dict(panel=12, beat='B104', sentence=dict(words=row(S1 + ['town']), arrows=True, threads='last_all', newest=True, v=0.80),
      sphere=dict(n=1600, dim=0.6, center=[2.5, 14, -3.2], r=3.2), seq_points=1, eye=[0, -20, 0], target=[0, 0, 0]),
 dict(panel=13, beat='B104.1', sentence=dict(words=row(S1 + ['town', 'before', 'dawn'], u0=0.05, cw=0.0108), arrows=True, threads='last_all', newest=3, v=0.80),
      sphere=dict(n=1600, dim=0.6, center=[2.5, 14, -3.2], r=3.2), seq_points=4, eye=[0, -20, 0], target=[0, 0, 0]),
 dict(panel=14, beat='B104.2', sphere=dict(n=1600, dim=0.55, clear=0.36), train=dict(guess_off=0.30), lens=30, **surf_eye()),
 dict(panel=15, beat='B104.3', sphere=dict(n=2600, dim=0.6), pairs=dict(n=7, seed=7), streams=dict(n=70, seed=31), eye=[13.0, -17.0, 8.0], target=[0, 0, 2.6], lens=35),
 dict(panel=16, beat='B104.4', sea=dict(n=150, seed=44), sentence=dict(words=row(S1 + ['town', 'before', 'dawn'], u0=0.27, v=0.52, cw=0.0072, gap=0.016), arrows=True, small=True, v=0.52), eye=[0, -20, 0], target=[0, 0, 0]),
 dict(panel=17, beat='B104.5', sphere=dict(n=6500, dim=1.0, dense=True), eye=[15.0, -18.0, 8.0], target=[0, 0, 0], lens=40),
 dict(panel=18, beat='B104.6', families=True, eye=[0, -20, 0], target=[0, 0, 0],
      s_river=row('The river rose over its bank.'.split(), u0=0.06, v=0.80), s_cash=row('She paid the cash into the bank.'.split(), u0=0.06, v=0.40)),
]
for s in shots: s.setdefault('samples', 16); s.setdefault('lens', 35)
json.dump(dict(guess_dir=GD, cands=cands, shots=shots), open(os.path.join(H, 'shots_u13_v1.json'), 'w'), indent=1)
print(len(shots), 'shots')
