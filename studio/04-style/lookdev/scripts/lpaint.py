"""The painted finish test: Blender's compositor on a finished render (what the film's comp stage would run).

  Kuwahara (anisotropic): flattens small value changes into brush-like strokes that follow the image's own structure
  (edges stay, gradients break into directional dabs: the concept paintings' hand).
  Canvas: a fixed woven texture (numpy, no random generator: two crossed sine weaves of 5 and 7 px plus a low
  hash-lattice blotch at 90 px) mixed in with Overlay at a low factor, so flat areas carry tooth, as on canvas.

python3.13 lpaint.py IN.png OUT.png [--size 10] [--canvas 0.08] [--under 0.26] [--sharp 0.7] [--ecc 2.0]
Writes OUT.png and prints the compositor time. Settings tested and written down in lookdev.md."""
import os
import sys
import time
import math
import numpy as np
import bpy

LOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXD = os.path.join(LOOK, 'bake', 'tex')
os.makedirs(TEXD, exist_ok=True)


def arg(k, d):
    return type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d


def _hash(i, j, k=0.0):
    v = np.sin(i * 12.9898 + j * 78.233 + k * 37.719) * 43758.5453
    return v - np.floor(v)


def _vnoise(x, y, cell, k, cell_y=None):
    gx, gy = x / cell, y / (cell_y or cell)
    ix, iy = np.floor(gx), np.floor(gy)
    fx, fy = gx - ix, gy - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    return (_hash(ix, iy, k) * (1 - fx) * (1 - fy) + _hash(ix + 1, iy, k) * fx * (1 - fy)
            + _hash(ix, iy + 1, k) * (1 - fx) * fy + _hash(ix + 1, iy + 1, k) * fx * fy)


def _save(name, v, w, h):
    path = os.path.join(TEXD, '%s_%dx%d.png' % (name, w, h))
    if os.path.exists(path):
        return path
    img = bpy.data.images.new(name, w, h, alpha=False)
    px = np.stack([v, v, v, np.ones_like(v)], -1)[::-1].astype(np.float32)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    return path


def canvas_image(w, h):
    """the fine tooth laid over the finished picture: a 2 px hash grain and 90 px blotches (no regular weave: a sine
    weave read as a screen pattern in the first test)"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 0.5 + 0.20 * (_hash(np.floor(x / 2), np.floor(y / 2), 3.0) - 0.5) + 0.25 * (_vnoise(x, y, 90.0, 5.0) - 0.5)
    return _save('canvas2', np.clip(v, 0, 1), w, h)


def dab_image(w, h):
    """the underpainting the filter strokes: value noise in cells 44 x 14 px and 18 x 7 px, i.e. short horizontal
    dabs (the concept paintings' strokes are 15-35 px long, mostly laid across; round cells gave a camouflage mottle
    in the sky); the Kuwahara then bends them along each form's own edges"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 0.5 + 0.55 * (_vnoise(x, y, 44.0, 1.0, 14.0) - 0.5) + 0.25 * (_vnoise(x + 0.37 * y, y, 18.0, 2.0, 7.0) - 0.5)
    return _save('dab3', np.clip(v, 0, 1), w, h)


def paint(src, dst, size=6.0, canvas=0.10, sharp=0.6, ecc=1.0, uni=4, under=0.0):
    sc = bpy.context.scene
    im = bpy.data.images.load(src)
    w, h = im.size
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.use_compositing = True
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    im.colorspace_settings.name = 'sRGB'
    ng = bpy.data.node_groups.new('paint', 'CompositorNodeTree')
    sc.compositing_node_group = ng
    N, L = ng.nodes, ng.links.new
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    ni = N.new('CompositorNodeImage'); ni.image = im
    kw = N.new('CompositorNodeKuwahara')
    kw.inputs['Type'].default_value = 'Anisotropic'
    kw.inputs['Size'].default_value = size
    kw.inputs['Uniformity'].default_value = uni
    kw.inputs['Sharpness'].default_value = sharp
    kw.inputs['Eccentricity'].default_value = ecc
    kw.inputs['High Precision'].default_value = True
    ci = bpy.data.images.load(canvas_image(w, h)); ci.colorspace_settings.name = 'Non-Color'
    nc = N.new('CompositorNodeImage'); nc.image = ci
    di = bpy.data.images.load(dab_image(w, h)); di.colorspace_settings.name = 'Non-Color'
    nd = N.new('CompositorNodeImage'); nd.image = di
    src_sock = ni.outputs['Image']
    if under > 0:
        # the underpainting: the canvas's blotches and tooth overlaid BEFORE the filter, so the Kuwahara turns them
        # into directional dabs that follow each form (a smooth render alone gives the filter nothing to stroke)
        mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'OVERLAY'
        mu.inputs['Factor'].default_value = under
        L(src_sock, mu.inputs[6]); L(nd.outputs['Image'], mu.inputs[7])
        src_sock = mu.outputs[2]
    L(src_sock, kw.inputs['Image'])
    out_sock = kw.outputs[0]
    if canvas > 0:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'
        mx.inputs['Factor'].default_value = canvas
        L(out_sock, mx.inputs[6]); L(nc.outputs['Image'], mx.inputs[7])
        out_sock = mx.outputs[2]
    go = N.new('NodeGroupOutput')
    L(out_sock, go.inputs[0])
    sc.render.filepath = dst
    sc.render.image_settings.file_format = 'PNG'
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    print('PAINT %s %.1f s (size %.1f canvas %.2f under %.2f sharp %.2f ecc %.2f)' % (os.path.basename(dst), dt, size, canvas, under, sharp, ecc), flush=True)
    return dt


if __name__ == '__main__':
    # the settings kept after the tests (lookdev.md 01-01): size 10, canvas 0.08, underpainting 0.26, sharpness 0.7,
    # eccentricity 2.0 at 1920x1080 (halve the size for a 960 px render)
    paint(sys.argv[1], sys.argv[2], arg('--size', 10.0), arg('--canvas', 0.08), arg('--sharp', 0.7), arg('--ecc', 2.0),
          arg('--uni', 4), arg('--under', 0.26))
