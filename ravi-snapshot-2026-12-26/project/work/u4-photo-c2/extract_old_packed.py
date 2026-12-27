"""Step 3: extract the old packed picture before apply (U4-PHOTO-C2-REDO,
REV-U4-PHOTO-C2 must-fix 3). Runs INSIDE Blender on the pristine pre-apply
blend, never saves the blend (asserted by sha before/after).

Writes into the spec exposure_dir:
  old-packed.png   the image the print material shows before apply
                   (the pixel known-bad candidate)
  old-packed.json  {blend, blend_sha256, material, old_image{name,
                   filepath, packed, size}, old_packed_sha256,
                   surface{name, bbox_min, bbox_max, uv_corners}}
                   -- the surface record quad_from_dump.py consumes and
                   hash_check.py binds to the apply record.

Refuses by name: no blend open, reference file, surface count != 1,
surface carrying no/other material, image nodes showing != 1 distinct
picture, old image already named as an exposure (already applied --
extraction must run on the pristine copy), output already exists
(never silently overwrite the known-bad), mesh not a 4-vertex quad,
UVs not at the four corners, UV orientation not TL=(-x,+y) TR=(+x,+y)
BR=(+x,-y) BL=(-x,-y) (the orientation quad_from_dump.py assumes),
blend bytes changed during the run.

Image save: Image.filepath_raw + file_format + save() writes the image
datablock itself (Blender manual, Image.save / filepath_raw); the blend
is never saved, so the in-memory filepath change cannot leak into it.

Run (under blender.lock only, on the PRISTINE copy, before any apply):
  flock -w 1800 render-slot/blender.lock \
    ~/workspace/tools/blender-4.3.2/blender \
    -b unit4-build/Picture-04-GEN-whole-preapply.blend \
    --factory-startup -t 2 --python-exit-code 1 \
    -P work/u4-photo-c2/extract_old_packed.py -- \
    --spec unit4-build/spec/photo.json
"""
import argparse
import hashlib
import json
import os
import sys

import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import photo_apply as pa  # noqa: E402

UV_TOL = 0.01
CO_TOL = 1e-4


def refuse(msg):
    raise SystemExit('EXTRACT-OLD-PACKED REFUSE: ' + msg)


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--spec', default='unit4-build/spec/photo.json')
    a = ap.parse_args(argv)
    blend = bpy.data.filepath
    if not blend:
        refuse('no blend open: extraction runs on the pristine pre-apply blend file')
    if os.path.basename(blend).startswith(('Atelier-Ravi-FINAL', 'Atelier-Ravi-FIX1')):
        refuse('refusing to read a reference file as the pristine blend: %s' % blend)
    blend_sha_before = sha(blend)
    spec = pa.load_spec(os.path.join(ROOT, a.spec))
    out_dir = os.path.join(ROOT, spec['exposure_dir'])
    out_png = os.path.join(out_dir, 'old-packed.png')
    out_json = os.path.join(out_dir, 'old-packed.json')
    for p in (out_png, out_json):
        if os.path.exists(p):
            refuse('output already exists, never overwrite the known-bad: %s' % p)

    if len(spec['surfaces']) != 1:
        refuse('spec surfaces %r: extraction is written for exactly 1 print surface'
               % (spec['surfaces'],))
    name = spec['surfaces'][0]
    hits = [o for o in bpy.data.objects if o.name == name and o.library is None]
    if len(hits) != 1:
        refuse('surface %r: %d editable objects in the shot, need exactly 1'
               % (name, len(hits)))
    surface = hits[0]
    slots = [s for s in surface.material_slots
             if s.material is not None and s.material.name == spec['material']]
    if not slots:
        refuse('surface %r carries no material %r (slots: %s)'
               % (name, spec['material'],
                  [s.material.name if s.material else None
                   for s in surface.material_slots]))
    materials = {s.material.name: s.material for s in slots}
    if len(materials) != 1:
        refuse('surface carries %d distinct %r materials, need 1'
               % (len(materials), spec['material']))
    material = next(iter(materials.values()))
    nodes = pa._tex_image_nodes(material)
    if not nodes:
        refuse('material %r has no image node: the picture is not an image swap'
               % material.name)
    old_images = {(n.image.name if n.image else None) for n in nodes}
    if len(old_images) != 1 or None in old_images:
        refuse('material %r image nodes show %s: need exactly one picture'
               % (material.name, sorted(str(x) for x in old_images)))
    old = nodes[0].image
    if old.name in (spec['images']['draft'], spec['images']['final']):
        refuse('old image %r is already an exposure name: this blend is already '
               'applied, extraction must run on the pristine pre-apply copy'
               % old.name)

    # Surface geometry + UV orientation proof (quad_from_dump assumes it).
    mesh = surface.data
    if mesh is None or len(mesh.vertices) != 4:
        refuse('surface %r mesh has %r vertices, need a 4-vertex quad'
               % (name, len(mesh.vertices) if mesh else None))
    bb = [tuple(c) for c in surface.bound_box]
    lo = [min(c[i] for c in bb) for i in range(3)]
    hi = [max(c[i] for c in bb) for i in range(3)]
    uv_layer = mesh.uv_layers.active
    if uv_layer is None:
        refuse('surface %r mesh has no active UV layer' % name)
    vert_uv = {}
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            v = mesh.loops[li].vertex_index
            uv = tuple(uv_layer.data[li].uv)
            if v in vert_uv and vert_uv[v] != uv:
                refuse('vertex %d has inconsistent UVs %r / %r' % (v, vert_uv[v], uv))
            vert_uv[v] = uv
    if sorted(vert_uv) != [0, 1, 2, 3]:
        refuse('UVs cover vertices %r, need all 4' % sorted(vert_uv))
    want = {'TL': ((0.0, 1.0), (lo[0], hi[1])),
            'TR': ((1.0, 1.0), (hi[0], hi[1])),
            'BR': ((1.0, 0.0), (hi[0], lo[1])),
            'BL': ((0.0, 0.0), (lo[0], lo[1]))}
    uv_corners = {}
    for label, (want_uv, want_xy) in want.items():
        hits_v = [v for v, uv in vert_uv.items()
                  if abs(uv[0] - want_uv[0]) <= UV_TOL
                  and abs(uv[1] - want_uv[1]) <= UV_TOL]
        if len(hits_v) != 1:
            refuse('UV corner %s %r matches %d vertices, need exactly 1 (UVs %r)'
                   % (label, want_uv, len(hits_v), vert_uv))
        co = mesh.vertices[hits_v[0]].co
        if abs(co.x - want_xy[0]) > CO_TOL or abs(co.y - want_xy[1]) > CO_TOL:
            refuse('UV corner %s vertex at local (%.4f, %.4f), expected bbox '
                   'corner (%.4f, %.4f): orientation is not TL=(-x,+y) '
                   'TR=(+x,+y) BR=(+x,-y) BL=(-x,-y), quad_from_dump.py '
                   'must not be used' % (label, co.x, co.y, want_xy[0], want_xy[1]))
        uv_corners[label] = {'uv': list(want_uv), 'co': [co.x, co.y, co.z]}

    os.makedirs(out_dir, exist_ok=True)
    old.filepath_raw = out_png
    old.file_format = 'PNG'
    old.save()
    if not os.path.isfile(out_png) or os.path.getsize(out_png) == 0:
        refuse('old packed image did not save to %s' % out_png)
    record = {
        'job': 'U4-PHOTO-C2-REDO',
        'blend': os.path.relpath(blend, ROOT),
        'blend_sha256': blend_sha_before,
        'material': spec['material'],
        'old_image': {'name': old.name,
                      'filepath': getattr(old, 'filepath', ''),
                      'packed': getattr(old, 'packed_file', None) is not None,
                      'size': list(old.size)},
        'old_packed': os.path.relpath(out_png, ROOT),
        'old_packed_sha256': sha(out_png),
        'surface': {'name': name, 'bbox_min': lo, 'bbox_max': hi,
                    'uv_corners': uv_corners,
                    'uv_orientation': 'TL=(-x,+y) TR=(+x,+y) BR=(+x,-y) BL=(-x,-y)'},
    }
    with open(out_json, 'w') as f:
        json.dump(record, f, indent=1, sort_keys=True)
    if sha(blend) != blend_sha_before:
        refuse('blend bytes changed during extraction (must never save): %s' % blend)
    print('EXTRACT-OLD-PACKED OK old=%r size=%s packed=%s -> %s record=%s'
          % (old.name, list(old.size), record['old_image']['packed'],
             out_png, out_json))


if __name__ == '__main__':
    main()
