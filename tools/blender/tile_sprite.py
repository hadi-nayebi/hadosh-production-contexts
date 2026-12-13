"""Word tiles for U3 (the 'top' desk view): a paper tile and an amber resin tile (the film's token),
seen from the same 32-degree pitch as the top camera, lit from screen-right like the desk lamp.
Transparent film with a shadow catcher, so each sprite carries its own soft contact shadow.
Writes <name>.png and tiles.json (top-face quad in sprite pixels, for the player's text)."""
import sys, json, math
sys.path.insert(0, '/home/claude/q4/blender')
from maquette import *
import bpy_extras
OUT = '/home/claude/q4/render/tiles/'
W, H = 520, 340
reset(); sc = bpy.context.scene
PAPER = plaster('paper', (0.95, 0.93, 0.89), 0.6)
RES = token_resin('resin')
floor = box(0, 0, 3, 3, 0.01, plaster('f', (0.5, 0.5, 0.5), 0.9), z=-0.01, bevel=0, name='catcher'); floor.is_shadow_catcher = True
TW, TD, TH = 0.20, 0.11, 0.028
sp = bpy.data.lights.new('lamp', 'SPOT'); sp.energy = 60; sp.color = (1.0, 0.82, 0.58); sp.spot_size = math.radians(60); sp.shadow_soft_size = 0.08
lo = bpy.data.objects.new('lamp', sp); bpy.context.collection.objects.link(lo); lo.location = (-0.55, 0.25, 0.55)
lo.rotation_euler = (Vector((0, 0, 0)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
fp = bpy.data.lights.new('fill', 'POINT'); fp.energy = 1.5; fp.shadow_soft_size = 0.5
fo = bpy.data.objects.new('fill', fp); bpy.context.collection.objects.link(fo); fo.location = (0.3, 0.8, 0.6)
sky(top=(0.02, 0.02, 0.025), horizon=(0.03, 0.03, 0.035), strength=1.0)
pitch = math.radians(32); dist = 0.62
cam = camera((0, dist*math.cos(pitch), dist*math.sin(pitch)), (0, 0, TH/2), lens=85)
meta = {}
for name, mat in [('tile_paper', PAPER), ('tile_resin', RES)]:
    for o in [o for o in bpy.data.objects if o.name.startswith('tile')]: bpy.data.objects.remove(o)
    t = box(0, 0, TW, TD, TH, mat, z=0, bevel=0.12, name='tile')
    bpy.context.view_layer.update()
    top = [(-TW/2+0.006, -TD/2+0.006, TH), (TW/2-0.006, -TD/2+0.006, TH), (TW/2-0.006, TD/2-0.006, TH), (-TW/2+0.006, TD/2-0.006, TH)]
    q = []
    for p in top:
        co = bpy_extras.object_utils.world_to_camera_view(sc, cam, Vector(p)); q.append([round(co.x*W, 1), round((1-co.y)*H, 1)])
    meta[name] = {'size': [W, H], 'top': q}
    render(OUT+name+'.png', W, H, samples=int(sys.argv[1]) if len(sys.argv) > 1 else 96, transparent=True)
json.dump(meta, open(OUT+'tiles.json', 'w'), indent=1)
