"""The film's travelling token: one amber resin tile in flight, seen at a 3/4 angle (top + two faces),
lit warm from screen-right with a cool rim from behind, transparent background (no floor: it flies).
Replaces the flat amber square used by every token flock."""
import sys, math
sys.path.insert(0, '/home/claude/q4/blender')
from maquette import *
OUT = sys.argv[3] if len(sys.argv) > 3 else '/home/claude/q4/render/sprites/tile_amber.png'
S = int(sys.argv[2]) if len(sys.argv) > 2 else 192   # 1024 for the hero close-up (token_hero)
reset(); sc = bpy.context.scene
RES = token_resin('resin')
t = box(0, 0, 0.10, 0.10, 0.055, RES, z=-0.0275, bevel=0.09, name='tok'); t.rotation_euler = (0, 0, math.radians(32))
k = bpy.data.lights.new('key', 'AREA'); k.energy = 4.5; k.size = 0.3; k.color = (1.0, 0.84, 0.62)
ko = bpy.data.objects.new('key', k); bpy.context.collection.objects.link(ko); ko.location = (-0.35, 0.25, 0.45)
ko.rotation_euler = (Vector((0, 0, 0)) - ko.location).to_track_quat('-Z', 'Y').to_euler()
r = bpy.data.lights.new('rim', 'AREA'); r.energy = 4; r.size = 0.3; r.color = (0.75, 0.82, 1.0)
ro = bpy.data.objects.new('rim', r); bpy.context.collection.objects.link(ro); ro.location = (0.25, -0.35, 0.25)
ro.rotation_euler = (Vector((0, 0, 0)) - ro.location).to_track_quat('-Z', 'Y').to_euler()
sky(top=(0.02, 0.02, 0.025), horizon=(0.03, 0.03, 0.035), strength=1.0)
pitch = math.radians(34); dist = 0.55
camera((0, dist*math.cos(pitch), dist*math.sin(pitch)), (0, 0, 0), lens=110)
render(OUT, S, S, samples=int(sys.argv[1]) if len(sys.argv) > 1 else 128, transparent=True)
