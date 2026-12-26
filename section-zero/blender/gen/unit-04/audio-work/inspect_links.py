"""Blender 4.3.2. Inspect active dependencies without rendering or saving."""
from pathlib import Path
import bpy
import hashlib
import json
import runpy
import sys

file = Path(bpy.data.filepath).resolve()
root = file.parent
end = int(file.stem[-2:])
assert end in (3, 4) and file.name == f"Direction-01-{end:02}.blend"
audio = root.parent / "audio-work"
sys.argv = ["blender", "--", "check", str(end)]
runpy.run_path(str(audio / "master_units.py"), run_name="__main__")


def resolved(data):
    return Path(bpy.path.abspath(data.filepath, library=data.library)).resolve()


def in_root(path):
    assert path.is_relative_to(root) and path.is_file(), path


def packed(data):
    return getattr(data, "packed_file", None) is not None


for lib in bpy.data.libraries:
    assert not lib.is_missing and lib.filepath.startswith("//"), lib.name
    in_root((root / lib.filepath[2:]).resolve())
for font in bpy.data.fonts:
    if font.users and font.filepath and font.filepath != "<builtin>" and not packed(font):
        in_root(resolved(font))
for img in bpy.data.images:
    if img.users and img.source in {"FILE", "SEQUENCE", "MOVIE", "TILED"} and not packed(img):
        in_root(resolved(img))
for scene in bpy.data.scenes:
    assert not scene.is_missing, scene.name
    for obj in scene.objects:
        assert not obj.is_missing and not getattr(obj.data, "is_missing", False), (scene.name, obj.name)
ed = bpy.context.scene.sequence_editor
mix, = [strip for strip in ed.sequences_all if strip.type == "SOUND"]
in_root(resolved(mix.sound))
assert resolved(mix.sound) == root / f"Mix-01-{end:02}.flac"
config = json.loads((audio / "direction.json").read_text())
shots = sorted((s for s in ed.sequences_all if s.type == "SCENE"), key=lambda s:s.frame_start)
assert len(shots) == end
for n, strip in enumerate(shots, 1):
    assert strip.scene.library.filepath == "//" + config["units"][n-1]["scene"]
    assert strip.scene_input == "CAMERA" and strip.scene.camera.type == "CAMERA"
    for frame in (1, strip.scene.frame_end):
        strip.scene.frame_set(frame)
        assert strip.scene.camera and strip.scene.frame_current == frame
shot = shots[2].scene
photo = shot.objects["Photo | Full frame"]
mat = photo.material_slots[0].material
images = [node.image for node in mat.node_tree.nodes if node.type == "TEX_IMAGE"]
raw = (root / "unit3-build/B033-exposure.png").read_bytes()
assert images and all(im and packed(im) and im.packed_file.data == raw for im in images)
assert shot.objects["B033 | Photograph"].parent is None
print("B033 packed and matched", hashlib.sha256(raw).hexdigest())
print("Verified relocated master", file.name, "with", len(shots), "camera strips and the joined mix.")
print("The approved first camera scene keeps its original, bypassed recording references.")
if end==4:
    fourth=shots[3].scene
    plate=fourth.objects['Photo | Full frame'].material_slots[0].material.node_tree.nodes['Exposure'].image
    png=(root/'unit4-build/B040-exposure.png').read_bytes()
    assert plate and packed(plate) and bytes(plate.packed_file.data)==png
    assert fourth.objects['B040 | Photograph'].parent is None
    assert fourth.objects['Connection | Patrol'].parent.parent.constraints['End'].target.name=='Connection | Patrol • B'
    assert fourth['B040 shutter frame']==697 and fourth['preceding frames']==8188
    assert fourth.objects['Hub | local'] and fourth.objects['Hub | tray']
    print('B040 packed and matched',hashlib.sha256(png).hexdigest())
