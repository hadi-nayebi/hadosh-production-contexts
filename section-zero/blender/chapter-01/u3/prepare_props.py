"""One-time input preparation. Strip the legacy photo before admitting the props asset.

Run in Blender 4.3.2 with an isolated copy of u3_props.blend open. The working asset
preserves the relative links to the workshop and fonts. Normal builds never open the
archived props and require the empty texture binding.
"""
from pathlib import Path
import bpy

dest=Path(__file__).resolve().parents[1]/"unit3-build"/"assets"/"u3_props.blend"
assert Path(bpy.data.filepath).name=="u3_props.blend" and not dest.exists()
assert all(p.filepath.startswith('//') and not p.is_missing for p in bpy.data.libraries)
assert [im.name for im in bpy.data.images if im.packed_file]==['B033 | Full exposure v6']
surface=bpy.data.objects['Photo | Full frame'].material_slots[0].material
nodes=[n for n in surface.node_tree.nodes if n.type=='TEX_IMAGE']
assert nodes and all(n.image and n.image.name=='B033 | Full exposure v6' for n in nodes)
for n in nodes:
    n.image=None
old=bpy.data.images['B033 | Full exposure v6']
assert old.users==0
bpy.data.images.remove(old)
print("SANITIZED", surface.name,len(nodes), [(lib.name,lib.filepath) for lib in bpy.data.libraries])
for f in bpy.data.fonts:
    if f.filepath !='<builtin>':
        print("FONT",f.name,f.filepath)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
