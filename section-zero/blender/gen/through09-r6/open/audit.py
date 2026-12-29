"""Inspect one open camera in Blender. Fail on missing dependencies or drift."""
from hashlib import sha256
from pathlib import Path
import json

import bpy

ROOT = Path(__file__).resolve().parent
path = Path(bpy.data.filepath).resolve()
assert path.parent == ROOT / 'Chapter-1/out'
unit = int(path.stem[:2])
assert unit in (3, 4)
edited = path.stem.endswith(('-R6', '-replay'))
sc = bpy.context.scene
end = {3:4084, 4:1962}[unit]
assert (sc.frame_start, sc.frame_end, sc.render.fps) == (1, end, 30)
assert sc.camera and sc.render.engine == 'CYCLES'
assert (sc.render.resolution_x, sc.render.resolution_y) == (1280, 720)
assert len(sc.objects) == {3:1531, 4:1400}[unit]
assert all(f.startswith('//') for f in bpy.utils.blend_paths(absolute=False, packed=False))
assert len(bpy.data.libraries) == {3:4, 4:6}[unit]
assert not [v.name for v in bpy.data.user_map() if v.is_missing]
paths = set()
for category in ('libraries', 'images', 'sounds', 'fonts', 'movieclips', 'texts', 'volumes', 'cache_files'):
    for data in getattr(bpy.data, category):
        if data.filepath in ('', '<builtin>'):
            continue
        assert data.filepath.startswith('//'), data.filepath
        local = Path(bpy.path.abspath(data.filepath, library=data.library)).resolve()
        assert local.is_file() and ROOT in local.parents, str(local)
        paths.add(local.relative_to(ROOT).as_posix())
        if getattr(data, 'packed_file', None):
            assert bytes(data.packed_file.data) == local.read_bytes(), str(local)
strip, = sc.sequence_editor.sequences_all
assert strip.type == 'SOUND' and strip.sound.filepath == '//../audio/Mix-01-04.flac'
assert strip.frame_duration == 10150 and strip.frame_offset_start == {3:4104, 4:8188}[unit]
assert (strip.frame_final_start, strip.frame_final_end) == (1, end + 1)
label = {3:'B033', 4:'B040'}[unit]
im = bpy.data.images[sc[f'unit{unit}_exposure']]
assert im.users and im.packed_file
assert im.name.startswith(label) and (not edited or im.name.endswith('Clean map'))
assert tuple(im.size) == (1280, 720)
digest = sha256(bytes(im.packed_file.data)).hexdigest()
assert digest == sc[label + ' exposure sha256']
pins = [o for o in sc.objects if o.parent and o.parent.name.startswith('Map pin | ')
        and o.name.startswith('Porcelain pin')]
assert len(pins) == {3:24, 4:26}[unit]
for f in (1, 18, 19, {3:2964, 4:697}[unit], {3:2981,4:741}[unit], end):
    sc.frame_set(f)
    if edited:
        assert all(not o.visible_camera and not o.visible_shadow for o in pins), f
if unit == 3 and edited:
    early = json.loads((ROOT / 'early3.json').read_text())
    for suffix in (43, 44, 46, 47, 49, 50, 62, 63, 65, 66):
        pin = sc.objects[f'Porcelain pin.{suffix:03d}']
        start = min(int(k) for k, row in early.items() if pin.name in row)
        sc.frame_set(start - 1)
        assert pin.visible_camera
        sc.frame_set(start)
        assert not pin.visible_camera
jobs = json.loads((ROOT / f'jobs{unit}.json').read_text())
holds = json.loads((ROOT / f'Chapter-1/inputs/cadence/unit-0{unit}-R5.json').read_text())
assert len(holds) == end and max(holds) <= end and min(holds) == 1
assert set(map(int, jobs['poses'])) == set(jobs['ref'].values())
assert set(map(int, jobs['ref'])).issubset(holds)
result = dict(file=path.name, camera=sc.camera.name, frames=end, objects=len(sc.objects),
              paths=sorted(paths), image=im.name, image_sha256=digest, endpoint_meshes=len(pins),
              poses=len(jobs['poses']), presentation_frames=sum(str(i) in jobs['ref'] for i in holds))
print('CHECKED', json.dumps(result, ensure_ascii=False), flush=True)
