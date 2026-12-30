"""Compare live Blender compositing and the CPU pass on controlled signals.

Run from the chapter's source folder, using either 1 or 2 for the scale.
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 \
    -P camera/verify_light.py -- 1
"""
import ctypes as ct
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import camera
import light


def layout(size):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.frame_end = 11608
    s.render.resolution_x, s.render.resolution_y = 1280, 720
    s.render.resolution_percentage = 100*size
    s.render.fps = 30
    cam = camera.build(s)
    world = bpy.data.worlds.new('Controlled sky')
    s.world = world
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.01,.004,.02,1.)
    grid = bpy.data.collections.new('Origin grid')
    front = bpy.data.collections.new('Subjects')
    s.collection.children.link(grid)
    s.collection.children.link(front)
    tree = light.build(s, grid)
    assert s.camera == cam and s.world == world
    for f, expected in ((1,(1,3)),(11130,(2,9)),(11222,(2,9)),(11223,(1,3)),(11416,(1,6))):
        s.frame_set(f)
        assert light.profile(s) == expected
    for f in (2808,5154,8314):
        s.frame_set(f,subframe=.5)
        assert tree.nodes['Glare'].mix == -1 and not tree.nodes['Live side glass'].check
    s.frame_set(11145)
    return s, grid, front


def card(cam, name, zone, color, collection):
    mesh = bpy.data.meshes.new(name)
    x0,y0,x1,y1 = zone
    scale = cam.data.sensor_width/cam.data.lens
    mesh.from_pydata([(scale*(x-.5),scale*(y-.5)*.5625,-1)
                       for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[],[(0,1,2,3)])
    obj = bpy.data.objects.new(name,mesh)
    obj.parent = cam
    collection.objects.link(obj)
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    obj.data.materials.append(material)
    tree = material.node_tree
    tree.nodes.clear()
    def add(kind):
        return tree.nodes.new('ShaderNode'+kind)
    link = tree.links.new
    emit = add('Emission')
    link(emit.outputs[0],add('OutputMaterial').inputs[0])
    if color is None:
        coordinates = add('TexCoord').outputs['Window']
        split = add('SeparateXYZ')
        link(coordinates,split.inputs[0])
        checker = add('TexChecker')
        checker.inputs['Scale'].default_value = 92
        link(coordinates,checker.inputs['Vector'])
        combine = add('CombineXYZ')
        link(split.outputs[0],combine.inputs[0])
        link(split.outputs[1],combine.inputs[1])
        link(checker.outputs['Fac'],combine.inputs[2])
        link(combine.outputs[0],emit.inputs[0])
    else:
        emit.inputs[0].default_value = (*color,1)


def generate(folder, size):
    s, grid, front = layout(size)
    card(s.camera,'checker',(.03,.02,.98,.99),None,grid)
    card(s.camera,'green',(.6,.104,.71,.132),(2.,4.,1.),front)
    card(s.camera,'red',(.224,.306,.304,.858),(3.,.4,.7),front)
    card(s.camera,'dot',(.149,.115,.1499,.1161),(9.,2.,1.),front)
    tree = s.node_tree
    for tag,node in [('before','Foreground over grid'),('glow','Glare'),('after','Live side glass')]:
        out = tree.nodes.new('CompositorNodeOutputFile')
        out.base_path = str(folder)
        out.format.file_format = 'OPEN_EXR'
        out.format.color_depth = '32'
        out.format.color_mode = 'RGB'
        out.file_slots[0].path = tag
        tree.links.new(tree.nodes[node].outputs[0],out.inputs[0])
    bpy.ops.render.render()
    return tree.nodes['Glare'].mix, tree.nodes['Math'].inputs[1].default_value


def read(path):
    img = bpy.data.images.load(str(path))
    try:
        buf = np.empty(img.size[0]*img.size[1]*4,dtype=np.float32)
        img.pixels.foreach_get(buf)
        return buf.reshape(img.size[1],img.size[0],4)[::-1,:,:3].copy()
    finally:
        bpy.data.images.remove(img)


def compare(folder, size):
    amount, mask = generate(folder, size)
    dll = folder/'glass.so'
    subprocess.run(['g++','-std=c++17','-O3','-shared','-fPIC',ROOT/'camera/glass.cc',
                    '-l:libfftw3f.so.3','-o',dll],check=True)
    lib = ct.CDLL(str(dll))
    fn = lib.glass if size == 1 else lib.glass2x
    fn.argtypes = [ct.c_void_p,ct.c_float,ct.c_float]
    fn.restype = None
    source = read(folder/'before11145.exr')
    assert source.shape == (720*size,1280*size,3)
    results = {}
    for tag,opacity in [('before',0.),('glow',0.),('after',mask)]:
        expected = source if tag == 'before' else read(folder/(tag+'11145.exr'))
        for key in ('cold','warm'):
            pixels = source.copy()
            start = time.perf_counter()
            fn(pixels.ctypes.data,-1. if tag=='before' else amount,opacity)
            results.setdefault(tag,{})[key+'_ms'] = round(1000*(time.perf_counter()-start),3)
        diff = np.abs(expected-pixels)
        results[tag].update(mean_abs=float(diff.mean()),max_abs=float(diff.max()))
        assert diff.mean() < 5e-7 and diff.max() < .0005
    return results


if __name__ == '__main__':
    scale = int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 1
    assert scale in (1,2)
    with tempfile.TemporaryDirectory() as stage:
        print('Linear RGB agreement at scale',scale,
              json.dumps(compare(Path(stage),scale),sort_keys=True))
