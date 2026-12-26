"""Recover a rebuild's original WAV inputs from the supplied, packed Blender scene."""
from pathlib import Path
import bpy,os
root=Path(os.environ['UNIT_AUDIO']).resolve()
sounds=list(bpy.data.sounds)
assert len(sounds)==10
for sound in sounds:
    assert sound.packed_file and sound.filepath.startswith('//u1audio/')
    out=(root/sound.filepath.removeprefix('//u1audio/')).resolve()
    assert out.is_relative_to(root) and out.suffix=='.wav'
    blob=sound.packed_file.data
    assert blob[:4] in (b'RIFF',b'RF64')
    out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():
        if out.read_bytes()!=blob:raise FileExistsError(out)
    else:out.write_bytes(blob)
    print('Restored',sound.name,len(blob))
