"""The figure design sheet (v3; review-style-v2 SF7 4): every recurring person in the plan, in the pose the plan gives
them, pre-lit as in a room at dusk, rendered in Cycles at 1920x1080, then checked at window distance (the same render
scaled so a seated figure is 130-200 px tall, as C5 and C14 see them). Output: 04-style/figures/."""
import sys
import os
import math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sflib as L
from sflib import PAL
import bpy
import sfpeople as P

sc = L.new_scene('figure_sheet')
L.make_groups()
L.world_gradient([(-90.0, '#3E332D'), (0.0, '#4E4038'), (90.0, '#4E4038')])
from mathutils import Matrix
# camera: looking along -x at a row of people standing on the floor at x = 0
cd = bpy.data.cameras.new('cam'); cd.lens = 35.0; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36.0
co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co
cz = 0.95
co.matrix_world = Matrix(((0, 0, 1, 14.0), (1, 0, 0, 0.0), (0, 1, 0, cz), (0, 0, 0, 1)))
# the backdrop: a dim warm room wall with a lamp pool low, the floor
lamp = (1.2, 0.0, 0.9)
wall = L.mat_prelit('wall', '#4E4038', lamp=(-1.0, 0.0, 0.6), lamp_r=3.5, lamp_k=0.7, amb=0.95, sky_k=0.0, down_k=0.0, noise=0.02)
L.mesh_obj('wall', np.array([(-1.5, -7, 0), (-1.5, 7, 0), (-1.5, 7, 3), (-1.5, -7, 3)]), np.array([[0, 1, 2, 3]], np.int32), mat=wall)
floor = L.mat_prelit('floor', '#3E332D', lamp=lamp, lamp_r=3.0, lamp_k=0.5, amb=0.9, noise=0.02)
L.mesh_obj('floor', np.array([(-1.5, -7, 0), (3, -7, 0), (3, 7, 0), (-1.5, 7, 0)]), np.array([[0, 1, 2, 3]], np.int32), mat=floor)
stool = L.mat_prelit('stool', '#6E5A4A', lamp=lamp, lamp_r=2.0, lamp_k=0.5, amb=0.85)


def box(name, x0, x1, y0, y1, z0, z1, mat):
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return L.mesh_obj(name, np.array(V), np.array(F, np.int32), mat=mat)


ink = L.mat_text('label', PAL['cream'])
row = [('her', 'standing', 0.0, 'her'), ('her', 'standing', -45.0, 'her 3/4'), ('her', 'typing', -30.0, 'her, laptop'),
       ('phone', 'phone_ear', -30.0, 'room 2'), ('lease', 'reading', -30.0, 'room 3'), ('older', 'postcard', -30.0, 'room 4'),
       ('mother', 'dish', -30.0, 'mother'), ('father', 'typing', -30.0, 'father'), ('son', 'phone_hold', -30.0, 'son')]
ys = np.linspace(-6.4, 6.4, len(row))
props = L.mat_prelit('props', '#34343A', amb=0.9)
card = L.mat_prelit('card', '#EFE6D2', amb=1.0, noise=0.0)
for i, (key, pose, yaw, label) in enumerate(row):
    m = P.materials(key, lamp=(lamp[0], ys[i], lamp[2]), tag=f'p{i}')
    obs, J = P.person(key, pose, m, origin=(0.0, ys[i], 0.0), yaw_deg=yaw, tag=f'p{i}')
    if pose != 'standing':
        box(f'stool{i}', -0.2, 0.2, ys[i]-0.2, ys[i]+0.2, 0.0, 0.45, stool)
    off = np.array([0.0, ys[i], 0.0])
    if pose == 'phone_ear':
        w = J['wr_r']+off; box(f'ph{i}', w[0]-0.01, w[0]+0.02, w[1]-0.02, w[1]+0.02, w[2]-0.02, w[2]+0.12, props)
    if pose == 'phone_hold':
        w = (J['wr_l']+J['wr_r'])/2+off; box(f'ph{i}', w[0]+0.02, w[0]+0.04, w[1]-0.04, w[1]+0.04, w[2]-0.02, w[2]+0.12, props)
    if pose == 'postcard':
        w = (J['wr_l']+J['wr_r'])/2+off; box(f'pc{i}', w[0]+0.04, w[0]+0.05, w[1]-0.11, w[1]+0.11, w[2]-0.02, w[2]+0.13, card)
    if pose == 'dish':
        w = (J['wr_l']+J['wr_r'])/2+off; box(f'd{i}', w[0]-0.08, w[0]+0.12, w[1]-0.12, w[1]+0.12, w[2]+0.02, w[2]+0.06, card)
    L.text_obj(f'lab{i}', label, 'lora', 0.11, (0.5, ys[i], 2.05), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), ink)
sc.cycles.samples = 32
sc.cycles.use_denoising = False
out = L.OUT+'/figures/figure_sheet.png'
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
# a close view of the design (her: front, 3/4, at her laptop)
cd.lens = 85.0
co.matrix_world = Matrix(((0, 0, 1, 14.0), (1, 0, 0, ys[1]), (0, 1, 0, 1.0), (0, 0, 0, 1)))
sc.render.filepath = L.OUT+'/figures/figure_close.png'
bpy.ops.render.render(write_still=True)
L.save_blend(L.OUT+'/figures/figure_sheet.blend')
print('saved', out)
