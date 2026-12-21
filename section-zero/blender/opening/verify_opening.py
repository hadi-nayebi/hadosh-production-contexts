"""Run in Blender on Direction-Picture.blend, with the sibling unit-01 folder present."""
import bpy, csv, json, sys, hashlib
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from locate import lookup, address

s = bpy.context.scene
assert s.frame_start == 1 and s.frame_end == 10125
assert s.render.fps == 30 and s.render.fps_base == 1
assert not bpy.data.sounds and len(bpy.data.libraries) == 4
units = sorted(s.sequence_editor.sequences, key=lambda a: a.frame_final_start)
assert len(units) == 4 and units[0].lock
with (here/'Edit-index.csv').open(encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 52
assert [n for r in rows for n in range(int(r['Master first']), int(r['Master last'])+1)] == list(range(1, 10126))
assert all(lookup(r['Start']) == int(r['Master first']) for r in rows)
assert rows[-1]['Cue'] == 'B048'
for i,(strip,n,first) in enumerate(zip(units,[1290,2782,4145,1908],[1,1291,4073,8218]),1):
    scene = strip.scene
    expected = here.parent/'unit-01'/'Atelier.blend' if i == 1 else here/f'Picture-0{i}.blend'
    assert scene.library.filepath.startswith('//')
    assert Path(bpy.path.abspath(scene.library.filepath)).resolve() == expected.resolve()
    assert scene.camera and scene.frame_start == 1 and scene.frame_end == n
    assert strip.type == 'SCENE' and strip.scene_input == 'CAMERA'
    assert strip.frame_final_start == first and strip.frame_final_end == first+n
    assert address(first)[1] == 1 and address(first+n-1)[1] == n
    for font in bpy.data.fonts:
        if font.filepath != '<builtin>':
            assert font.packed_file and font.packed_file.size
    if i == 1:
        assert hashlib.sha256(expected.read_bytes()).hexdigest() == 'a4eee472857c7a7aec42041fb4bd0cfdbe6af4d22f8269e02d44672a0d5716b8'
    else:
        cues = [(r['Cue'],int(r['Local first'])) for r in rows if int(r['Unit']) == i]
        beats = json.loads((here/'sound'/f'u{i}.json').read_text())['beats']
        assert cues == [(b['id'],b['start']) for b in beats]
        assert cues == sorted([(m.name,m.frame) for m in scene.timeline_markers],key=lambda x:x[1])
    print('Verified unit',i,scene.name,first,first+n-1)
print('Verified 52 cue intervals across 10,125 frames.')
