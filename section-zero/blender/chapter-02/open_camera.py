"""Optional layout for interactive work. Run with blender Chapter-2.blend -P open_camera.py."""
import bpy
scene=bpy.context.scene
assert len(bpy.data.scenes)==1 and len(bpy.data.cameras)==1
for area in bpy.context.window.screen.areas:
    if area.type!='VIEW_3D':continue
    space=area.spaces.active
    space.region_3d.view_perspective='CAMERA'
    space.camera=scene.camera
    space.shading.type='SOLID'
    space.shading.color_type='OBJECT'
    space.shading.light='FLAT'
    space.shading.background_type='VIEWPORT'
    space.shading.background_color=(.004,.015,.022)
    space.overlay.show_overlays=False
    space.show_gizmo=False
    space.clip_start=.0001
    space.clip_end=145.
scene.sync_mode='AUDIO_SYNC'
print('Camera workspace prepared. Use rendered proofs for typography, grid and lighting.')
