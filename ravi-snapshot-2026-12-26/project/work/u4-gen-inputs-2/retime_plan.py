"""U4-GEN-INPUTS-2: derive unit length, retimed chunk ranges, sample cuts and bed length for the GEN edit list,
using kit/retime_scene.py's own order_from_pauses (source extracted, no bpy). Known-bad: an old 1908-basis edit
(1685,+28) appended must change the length (shows double-apply)."""
import ast, json, sys
src = open('kit/retime_scene.py').read(); tree = ast.parse(src)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'order_from_pauses')
ns = {}; exec(compile(ast.Module([fn], []), 'retime_scene', 'exec'), ns); order_from_pauses = ns['order_from_pauses']
N, SR, FPS, IN = 1962, 48000, 30, 8574735
EDITS = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [[119, -9], [1290, -3]]
o, drop = order_from_pauses(N, EDITS)
print('edits', EDITS, 'n_orig', N, 'n_new', len(o), 'seconds', len(o) / FPS, 'dropped', sorted(drop))
for name, a, b in (('C1', 1, 680), ('C2', 681, 1298), ('C3', 1299, 1962)):
    g = [i + 1 for i, f in enumerate(o) if a <= f <= b]
    print(f'{name} build {a}-{b} -> retimed {g[0]}-{g[-1]}')
for p, d in EDITS:
    if d < 0: print(f'voice cut P={p}: samples {p * SR // FPS}-{(p - d) * SR // FPS} ({-d * SR // FPS} samples)')
cut = sum(-d for p, d in EDITS if d < 0) * SR // FPS
print('voice samples removed', cut, '; bed in-point', IN, 'length samples', len(o) * SR // FPS, '; Unit 5 in-point shift', -cut, 'samples =', -cut / SR, 's')
for f in (1673, 1685):
    print(f'1962-basis frame {f} -> retimed {o.index(f) + 1}')
