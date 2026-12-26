# REV-CHUNK-MAP-2 probe: are hand overrides bound to the footage they were measured on?
import sys, ast
src = open('/home/hatch/workspace/projects/section-zero-blender/draft/chunkmap-work/build_chunks.py').read()
t = ast.parse(src)
ov = on = None
for n in t.body:
    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
        if n.targets[0].id == 'OVERRIDES': ov = ast.literal_eval(n.value)
        if n.targets[0].id == 'ONSET_OVERRIDES': on = ast.literal_eval(n.value)
print('OVERRIDES keys', list(ov)); print('ONSET_OVERRIDES keys', list(on))
bound = all(len(k) > 2 for k in list(ov) + list(on))
print('override keys carry source identity (frames/sha/file):', bound)
# where applied: is there any guard comparing plan src/frames to the override's source?
apply = [l for l in src.splitlines() if 'in OVERRIDES' in l or 'ONSET_OVERRIDES.get' in l]
print('apply sites:', apply)
print('guard on source near apply:', any(('src' in l or 'sha' in l) for l in apply))
# H147: parity is still a hard stop
print('hard parity raise present:', "raise SystemExit(f'parity" in src)
print('HOLE' if not bound else 'ok')
