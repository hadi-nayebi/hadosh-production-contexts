"""Write a portable silent Unit 5 scene, preserving every packed file."""
from pathlib import Path
import hashlib, sys
import bpy

def setpath(item, path):
    # Clear trailing bytes from any older, longer path stored by Blender.
    old = item.filepath
    item.filepath = 'x' * 1023
    item.filepath = path
    assert item.filepath == path

def reset_browser():
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    space.params.directory = b'x' * 1023
                    space.params.directory = b'//'

def clean(target):
    assert not bpy.data.libraries and not bpy.data.sounds and not bpy.data.movieclips
    assert bpy.context.scene.get('unit') == 5
    assert len(bpy.data.images) == 2
    hashes = []
    for item in [*bpy.data.fonts, *bpy.data.images]:
        if item.filepath == '<builtin>':
            continue
        assert item.packed_file and item.packed_file.size
        path = Path(item.filepath)
        rel = 'assets/'+(path.name if item in list(bpy.data.images) else 'fonts/'+path.parent.name+'/'+path.name)
        digest = hashlib.sha256(item.packed_file.data).hexdigest()
        setpath(item, '//'+rel)
        for packed in getattr(item, 'packed_files', []):
            setpath(packed, '//'+rel)
        assert digest == hashlib.sha256(item.packed_file.data).hexdigest()
        hashes.append((rel, digest))
    assert len(hashes) >= 5
    bpy.context.scene.render.filepath = '//exports/frame-'
    reset_browser()
    bpy.context.preferences.filepaths.save_version = 0
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, relative_remap=False)
    for path, h in hashes:
        print('PACKED',h,path)

if __name__ == '__main__':
    clean(Path(sys.argv[sys.argv.index('--')+1]).resolve())
