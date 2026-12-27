"""U4-DUMP-EXTRAS derived numbers, read from the live dump files.
Run from PROJ: python3 work/u4-dump-extras/verify.py"""
import hashlib
import json
import os

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
D = os.path.join(PROJ, 'unit4-build/dump')
agree = json.load(open(os.path.join(D, 'extras2-agree.json')))
extras = json.load(open(os.path.join(D, 'extras-v3.json')))
sdna = json.load(open(os.path.join(D, 'sdna-v3.json')))
deps = json.load(open(os.path.join(D, 'deps-v3.json')))
surf = sdna['surfaces']['B008 | Tray • fluted stoneware']
ref = os.path.join(PROJ, 'unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend')
h = hashlib.sha256(open(ref, 'rb').read()).hexdigest()
print('reference sha256', h)
print('agree objects=%d meshes=%d strips=%d dump_build_objects=%d' % (
    agree['objects'], agree['meshes'], agree['strips'], agree['dump_build_objects']))
print('evaluated_differs', len(agree['evaluated_differs']),
      [(e['name'], e['causes']) for e in agree['evaluated_differs']])
print('modifier_types', agree['modifier_types'])
print('extras frames %d-%d fps %d arrows %d tethers %d missing %r' % (
    extras['frame_start'], extras['frame_end'], extras['fps'],
    len(extras['arrows']), len(extras['tethers']), extras['missing']))
print('surface verts %d tris %d' % (len(surf['verts']), len(surf['tris'])))
print('scene', sdna['scene'])
print('deps libraries %d files %d scripts %d' % (
    len(deps['libraries']), len(deps['files']), len(deps['scripts'])))
print('scratch present', os.path.exists(os.path.join(D, 'scratch')))
