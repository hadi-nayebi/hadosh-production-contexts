"""Tests for U3-DUMP-EXTRAS-2 (sdna_u3.py, dump_u3_geometry.py, compare_extras2.py). Plain Python, no Blender.

Real-file part: the SDNA extractor runs on the actual Unit 3 v6 reference (read-only; SHA-256 checked before
and after). Known-bad part: every extractor/helper/acceptance rule is shown to FAIL on its broken case, and
compare() runs the known-bad shape catalogue (ops/known_bad_shapes.assert_all_fail).
Run: python3 unit3-build/test_dump_extras2.py   (heavy: under cpu.lock while a render runs)
"""
import copy
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import sdna_u3 as S  # noqa: E402
import compare_extras2 as C  # noqa: E402
import dump_u3_geometry as G  # noqa: E402
from known_bad_shapes import assert_all_fail  # noqa: E402

V6 = os.path.join(PROJ, 'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend')
V6_SHA = 'a61a5be80de42cdcf7fe87afacce37402bce094fe0b8551ccb2f9c2fd44a3c7a'
TRAY = 'B008 | Tray • fluted stoneware'
SCRATCH = os.path.join(HERE, 'extras2-work', 'test-scratch')
I4 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
FAILS = []
N = [0]


def ok(cond, name):
    N[0] += 1
    if not cond:
        FAILS.append(name)
        print('FAIL', name)


def raises(fn, exc, name, needle=None):
    try:
        fn()
    except exc as e:
        ok(needle is None or needle in str(e), name + ' (message names %r: %s)' % (needle, e))
        return
    except Exception as e:  # wrong exception type = unnamed crash
        ok(False, name + ' crashed %r' % e)
        return
    ok(False, name + ' did not raise')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


# ---------------- real v6 file ----------------
def t_real():
    ok(sha(V6) == V6_SHA, 'real: v6 sha before')
    sd = S.extract(V6, SCRATCH, [TRAY])
    ok(sha(V6) == V6_SHA, 'real: v6 sha after (read-only)')
    ok(len(sd['objects']) == 1626 and len(sd['meshes']) == 1218, 'real: census 1626 objects / 1218 meshes')
    ok(C.check_sdna(sd, 4084)['objects'] == 1626, 'real: check_sdna PASS frames 4084')
    raises(lambda: C.check_sdna(sd, 4085), C.Fail, 'real: frame_end != 4085 refused', 'frame_end')
    sc = sd['scene']
    ok(sc['engine'] == 'CYCLES' and sc['use_nodes'] is True and sc['cycles_written'] and sc['compositor_written'],
       'real: conditional dump fields declared (cycles + compositor written)')
    ok(sc['sequencer_present'] is True and sd['sequencer']['strips'] == [] and sc['sound_datablocks'] == 0,
       'real: v6 sequencer present but EMPTY, no sounds (end_fade/takes/gain have no blend source)')
    from collections import Counter
    ok(Counter(o['rotmode'] for o in sd['objects'].values()) == Counter({'XYZ': 1625, 'QUATERNION': 1}),
       'real: rotation modes census XYZ 1625 / QUATERNION 1')
    m = sd['meshes']
    ok(m['Shaft | canoe']['dims'][2] == 1.0 and abs(m['Shaft | canoe']['dims'][0] - 0.018) < 1e-7, 'real: canoe shaft 0.018 x 1.0')
    ok(abs(m['History cue']['dims'][0] - 0.028) < 1e-7 and abs(m['History cue.001']['dims'][0] - 0.028) < 1e-7,
       'real: history cue rods 0.028 local')
    ok(abs(m['Arrowhead']['dims'][2] - 0.268) < 1e-7 and abs(m['Arrowhead']['dims'][0] - 0.24) < 1e-7,
       'real: B023 head 0.24 x 0.268 (FIX-PATTERNS P1 fault value)')
    ok(sd['objects']['Arrowhead']['parent'] == 'B023 | Read history', 'real: head parent read')
    ok(abs(m[TRAY]['bbox_max'][2] - 0.199) < 1e-7, 'real: tray bbox top 0.199 (rim, not floor)')
    t = sd['surfaces'][TRAY]
    ok(abs(S.surface_z(t, I4, 0.0, 0.0) - 0.082) < 1e-7, 'real: tray floor local z 0.082 at centre')
    ok(S.surface_z(t, I4, 2.1, 0.0) > 0.15, 'real: tray rim higher than floor')
    ok(S.surface_z(t, I4, 3.0, 0.0) is None, 'real: off-tray query is a named miss (None), never 0')
    ok(all(len(tr) == 3 and max(tr) < len(t['verts']) for tr in t['tris']), 'real: triangle indices in range')
    keyed = {n: m['shape_keys'] for n, m in m.items() if m['shape_keys'] is not None}
    ok(sorted(keyed) == ['B002 | turning leaf 1', 'B002 | turning leaf 2', 'B002 | turning leaf 3',
                         'Dictionary | Left signatures', 'Dictionary | Left typeset leaf',
                         'Dictionary | Right signatures', 'Dictionary | Right typeset leaf'],
       'real: exactly 7 meshes carry shape keys (3 turning leaves + 4 dictionary)')
    ok(all(sk['blocks'][-1]['curval'] == 1.0 and sk['animated'] == [] for sk in keyed.values()),
       'real: each keyed mesh held at curval 1 with no Key animation (static cause)')
    ok(keyed['B002 | turning leaf 1']['key'] == 'Key.004'
       and keyed['B002 | turning leaf 1']['reference'] == 'At rest'
       and [b['name'] for b in keyed['B002 | turning leaf 1']['blocks']][-1] == 'Curl 09',
       'real: turning leaf 1 Key.004, reference At rest, Curl 09 last')
    return sd


def t_zstd():
    os.makedirs(SCRATCH, exist_ok=True)
    z = os.path.join(SCRATCH, 'v6copy.blend')
    subprocess.run(['zstd', '-q', '-f', '-1', V6, '-o', z], check=True)
    try:
        sd = S.extract(z, SCRATCH)
        ok(len(sd['objects']) == 1626, 'zstd: compressed copy reads the same census')
    finally:
        os.remove(z)
        raw = os.path.join(SCRATCH, 'v6copy.blend.raw')
        if os.path.exists(raw):
            os.remove(raw)


def t_extract_knownbad(sd):
    R = S.Reader(S.open_blend(V6, SCRATCH))
    raises(lambda: S._mesh_at(R, 'No such object'), S.ExtractError, 'kb: unknown object refused by name', 'No such object')
    raises(lambda: S._mesh_at(R, 'History axis'), S.ExtractError, 'kb: empty is not a mesh', 'not a mesh')
    real_layers = R.layers
    R.layers = lambda me, cd: {}
    raises(lambda: S.surface(R, TRAY), S.ExtractError, 'kb: missing position layer refused', 'position')
    R.layers = lambda me, cd: {k: (99, v[1]) for k, v in real_layers(me, cd).items()}
    raises(lambda: S.surface(R, TRAY), S.ExtractError, 'kb: wrong position layer type refused', 'layer type')
    R.layers = lambda me, cd: {k: v for k, v in real_layers(me, cd).items() if k != S.CORNER_VERT}
    raises(lambda: S.surface(R, TRAY), S.ExtractError, 'kb: missing corner_vert refused', 'topology')
    R.layers = real_layers
    real_scalar = R.scalar
    R.scalar = lambda at, s, n, fmt: 7 if n == 'rotmode' else real_scalar(at, s, n, fmt)
    raises(lambda: S.objects(R), S.ExtractError, 'kb: unknown rotmode refused', 'rotmode')
    R.scalar = real_scalar


def t_helpers():
    ok(abs(S.rod_diameter([0.018, 0.018, 1.0], I4) - 0.018) < 1e-12, 'rod: valid round rod')
    sc = [[0.5, 0, 0, 0], [0, 0.5, 0, 0], [0, 0, 2, 0], [0, 0, 0, 1]]
    ok(abs(S.rod_diameter([0.018, 0.018, 1.0], sc) - 0.009) < 1e-12, 'rod: world scale applied per column')
    rot = [[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1]]
    ok(abs(S.rod_diameter([0.018, 0.018, 1.0], rot) - 0.018) < 1e-12, 'rod: rotation does not change diameter')
    wide = [[100, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    raises(lambda: S.rod_diameter([0.018, 0.018, 1.0], wide), S.ExtractError, 'rod kb: wrong-axis (local pick) refused', 'not round')
    raises(lambda: S.rod_diameter([3.46, 0.014, 0.008], I4), S.ExtractError, 'rod kb: rectangular bar (Major axis) is not a round rod', 'not round')
    raises(lambda: S.rod_diameter([0.02, 0.02, 0.025], I4), S.ExtractError, 'rod kb: no clear long axis', 'long axis')
    raises(lambda: S.rod_diameter([0.0, 0.018, 1.0], I4), S.ExtractError, 'rod kb: zero extent', 'zero')
    raises(lambda: S.rod_diameter(None, I4), S.ExtractError, 'rod kb: missing dims', 'missing')
    raises(lambda: S.rod_diameter([0.018, float('nan'), 1.0], I4), S.ExtractError, 'rod kb: nan dims', 'non-finite')
    bad = copy.deepcopy(I4)
    bad[0][0] = float('inf')
    raises(lambda: S.rod_diameter([0.018, 0.018, 1.0], bad), S.ExtractError, 'rod kb: inf matrix', 'non-finite')
    raises(lambda: S.rod_diameter([0.018, 0.018, 1.0], I4[:3]), S.ExtractError, 'rod kb: 3x4 matrix', '4x4')
    sq = dict(verts=[[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1], [0, 0, 3], [1, 0, 3], [1, 1, 3]],
              tris=[[0, 1, 2], [0, 2, 3], [4, 5, 6]])
    ok(S.surface_z(sq, I4, 0.2, 0.8) == 1.0, 'surf: single layer')
    ok(S.surface_z(sq, I4, 0.8, 0.2) == 3.0, 'surf: highest of two layers (top surface)')
    tr = [[1, 0, 0, 5], [0, 1, 0, 0], [0, 0, 1, 0.5], [0, 0, 0, 1]]
    ok(S.surface_z(sq, tr, 5.2, 0.8) == 1.5, 'surf: world matrix translation applied')
    ok(S.surface_z(sq, I4, 0.2, 0.8) != S.surface_z(sq, tr, 0.2, 0.8), 'surf kb: local-space answer differs from world')
    ok(S.surface_z(sq, I4, 2.0, 2.0) is None, 'surf kb: miss is None, not 0')
    raises(lambda: S.surface_z(sq, I4, float('nan'), 0), S.ExtractError, 'surf kb: nan query', 'non-finite')


class _Strip:
    def __init__(self, name, ch, a, b, vol=1.0):
        self.name, self.type, self.channel = name, 'SOUND', ch
        self.frame_final_start, self.frame_final_end, self.volume = a, b, vol


class _Scene:
    def __init__(self, eng='CYCLES', nodes=True, seq=True):
        self.render = types.SimpleNamespace(engine=eng, fps=30)
        self.use_nodes, self.frame_start, self.frame_end = nodes, 1, 4084
        self.sequence_editor = object() if seq else None


def t_bpy_side():
    st = [_Strip('Music', 1, 1, 4085, 0.8), _Strip('B021', 2, 10, 90)]
    fc = [('sequence_editor.sequences_all["Music"].volume', [(4000, 0.8), (4084, 0.0)]), ('location', [(1, 0)])]
    r = G.strip_records(st, fc)
    mus = next(x for x in r if x['name'] == 'Music')
    b21 = next(x for x in r if x['name'] == 'B021')
    ok(mus['volume_animated'] and mus['volume_keys'] == [[4000, 0.8], [4084, 0.0]], 'bpy: fade keys read')
    ok(b21['volume_animated'] is False and b21['volume_keys'] == [] and b21['volume'] == 1.0,
       'bpy kb: absent fade declared absent (not zero)')
    raises(lambda: G.strip_records(st, [('sequence_editor.sequences_all["Ghost"].volume', [(1, 1)])]), RuntimeError,
           'bpy kb: fade curve for a missing strip refused', 'Ghost')
    s1 = G.scene_record(_Scene(), 0)
    ok(s1['cycles_written'] and s1['compositor_written'] and s1['sequencer_present'], 'bpy: scene flags')
    s2 = G.scene_record(_Scene('BLENDER_EEVEE_NEXT', False, False), 2)
    ok(not s2['cycles_written'] and not s2['compositor_written'] and not s2['sequencer_present'] and s2['sound_datablocks'] == 2,
       'bpy kb: non-cycles / no nodes declared absent')
    ok(G.animated_geometry_paths(['location', 'modifiers["Bevel"].width', 'data.vertices[0].co', 'scale']) ==
       ['data.vertices[0].co', 'modifiers["Bevel"].width'], 'bpy: animated geometry paths found, transforms ignored')
    me = types.SimpleNamespace(name='T', vertices=[types.SimpleNamespace(co=c) for c in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0))],
                               polygons=[types.SimpleNamespace(vertices=(0, 1, 2, 3))])
    ok(G.surface_record(me) == dict(verts=[[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], polys=[[0, 1, 2, 3]]), 'bpy: surface record')
    raises(lambda: G.surface_record(types.SimpleNamespace(name='E', vertices=[], polygons=[])), RuntimeError,
           'bpy kb: empty surface mesh refused', 'no vertices')
    ok(G.bbox([]) is None and G.bbox([(0, 0, 0), (1, 2, 3)])['dims'] == [1, 2, 3], 'bpy: bbox')
    ob = types.SimpleNamespace(rotation_mode='XYZ', rotation_euler=(1, 2, 3), delta_rotation_euler=(0, 0, 0),
                               rotation_quaternion=(1, 0, 0, 0), delta_rotation_quaternion=(1, 0, 0, 0),
                               rotation_axis_angle=(0, 0, 1, 0), matrix_parent_inverse=I4)
    ok(G.rotation_record(ob)['rot'] == [1, 2, 3] and G.rotation_record(ob)['rot_axis_angle'] == [0, 0, 1, 0], 'bpy: rotation record')


def mini():
    o = lambda rm, rot, mods=(): dict(rotmode=rm, rot=list(rot), drot=[0.0, 0.0, 0.0], quat=[1.0, 0.0, 0.0, 0.0],  # noqa: E731
                                      dquat=[1.0, 0.0, 0.0, 0.0], rot_axis=[0.0, 1.0, 0.0], rot_angle=0.0,
                                      parentinv=[r[:] for r in I4], modifiers=[list(m) for m in mods],
                                      data_code='ME', data='%s mesh' % rm, loc=[0.5, 0.0, 0.1], scale=[1.0, 1.0, 1.0])
    sd = dict(source='/x/v6.blend', surfaces={'Tray': dict(verts=[[-2.0, -1.5, 0.0], [2.0, -1.5, 0.2], [-2.0, 1.5, 0.2]], tris=[[0, 1, 2]])},
              objects={'Rod': o('XYZ', [1.5707963, 0.0, 0.0]), 'Tray': o('QUATERNION', [0.0, 0.0, 0.0], [['Roundover', 24]])},
              meshes={'Rod': dict(mesh='XYZ mesh', bbox_min=[-0.009, -0.009, -0.5], bbox_max=[0.009, 0.009, 0.5], dims=[0.018, 0.018, 1.0], shape_keys=None),
                      'Tray': dict(mesh='QUATERNION mesh', bbox_min=[-2.0, -1.5, 0.0], bbox_max=[2.0, 1.5, 0.2], dims=[4.0, 3.0, 0.2], shape_keys=None)},
              sequencer=dict(strips=[dict(name='Music', channel=1, final_start=1, final_end=4085, volume=0.8,
                                          volume_keys=[[4000.0, 0.8], [4084.0, 0.0]], volume_animated=True)]),
              scene=dict(engine='CYCLES', use_nodes=True, frame_start=1, frame_end=4084, frame_current=1, fps=30, cycles_written=True,
                         compositor_written=True, sequencer_present=True, sound_datablocks=1))
    ge = dict(source='/x/v6.blend', surfaces={'Tray': dict(verts=copy.deepcopy(sd['surfaces']['Tray']['verts']), polys=[[0, 1, 2]])},
              objects={}, meshes={}, sequencer=copy.deepcopy(sd['sequencer']), scene=copy.deepcopy(sd['scene']))
    for n, a in sd['objects'].items():
        ge['objects'][n] = dict(rotmode=a['rotmode'], rot=a['rot'][:], drot=a['drot'][:], quat=a['quat'][:],
                                dquat=a['dquat'][:], parentinv=[r[:] for r in a['parentinv']],
                                rot_axis_angle=[a['rot_angle']] + a['rot_axis'], modifiers=[[m[0], 'BEVEL'] for m in a['modifiers']],
                                animated_geometry=[])
    for n, m in sd['meshes'].items():
        b = dict(bbox_min=m['bbox_min'][:], bbox_max=m['bbox_max'][:])
        ge['meshes'][n] = dict(base=b, evaluated=copy.deepcopy(b), shape_keys=copy.deepcopy(m['shape_keys']))
    ge['meshes']['Tray']['evaluated']['bbox_max'] = [1.99, 1.49, 0.2]   # bevel shrinks: allowed, listed
    db = dict(objects=[dict(name=n, rot_mode=a['rotmode'], loc=a['loc'][:], scale=a['scale'][:]) for n, a in sd['objects'].items()])
    return dict(sdna=sd, geom=ge, dump_build=db)


# G1 field partitions: every field the compare/check reads has a valid, a missing and a malformed case.
# (field, path in mini(), malformed value, case ids valid/missing/malformed). Missing/malformed must FAIL
# with a message naming the field; valid = the field present with a good value, whole bundle accepted.
FIELD_CASES = [
    ('objects', 'sdna.objects', [], 'fc-objects-valid', 'fc-objects-missing', 'fc-objects-malformed'),
    ('meshes', 'sdna.meshes', [], 'fc-meshes-valid', 'fc-meshes-missing', 'fc-meshes-malformed'),
    ('sequencer', 'sdna.sequencer', [], 'fc-sequencer-valid', 'fc-sequencer-missing', 'fc-sequencer-malformed'),
    ('scene', 'sdna.scene', [], 'fc-scene-valid', 'fc-scene-missing', 'fc-scene-malformed'),
    ('source', 'sdna.source', 5, 'fc-source-valid', 'fc-source-missing', 'fc-source-malformed'),
    ('surfaces', 'sdna.surfaces', [], 'fc-surfaces-valid', 'fc-surfaces-missing', 'fc-surfaces-malformed'),
    ('verts', 'sdna.surfaces.Tray.verts', 'x', 'fc-verts-valid', 'fc-verts-missing', 'fc-verts-malformed'),
    ('tris', 'sdna.surfaces.Tray.tris', [[0, 1, 9]], 'fc-tris-valid', 'fc-tris-missing', 'fc-tris-malformed'),
    ('rotmode', 'sdna.objects.Rod.rotmode', 5, 'fc-rotmode-valid', 'fc-rotmode-missing', 'fc-rotmode-malformed'),
    ('rot_axis', 'sdna.objects.Rod.rot_axis', [0.0, 1.0], 'fc-rot_axis-valid', 'fc-rot_axis-missing', 'fc-rot_axis-malformed'),
    ('rot_angle', 'sdna.objects.Rod.rot_angle', 'x', 'fc-rot_angle-valid', 'fc-rot_angle-missing', 'fc-rot_angle-malformed'),
    ('loc', 'sdna.objects.Rod.loc', None, 'fc-loc-valid', 'fc-loc-missing', 'fc-loc-malformed'),
    ('scale', 'sdna.objects.Rod.scale', [1.0, 'x', 1.0], 'fc-scale-valid', 'fc-scale-missing', 'fc-scale-malformed'),
    ('modifiers', 'sdna.objects.Tray.modifiers', [['Roundover', 'BEVEL']], 'fc-modifiers-valid', 'fc-modifiers-missing', 'fc-modifiers-malformed'),
    ('data_code', 'sdna.objects.Rod.data_code', 5, 'fc-data_code-valid', 'fc-data_code-missing', 'fc-data_code-malformed'),
    ('data', 'sdna.objects.Rod.data', None, 'fc-data-valid', 'fc-data-missing', 'fc-data-malformed'),
    ('bbox_min', 'sdna.meshes.Rod.bbox_min', [0.0, 0.0], 'fc-bbox_min-valid', 'fc-bbox_min-missing', 'fc-bbox_min-malformed'),
    ('bbox_max', 'sdna.meshes.Rod.bbox_max', [-1.0, -1.0, -1.0], 'fc-bbox_max-valid', 'fc-bbox_max-missing', 'fc-bbox_max-malformed'),
    ('dims', 'sdna.meshes.Rod.dims', [0.5, 0.5, 0.5], 'fc-dims-valid', 'fc-dims-missing', 'fc-dims-malformed'),
    ('strips', 'sdna.sequencer.strips', {}, 'fc-strips-valid', 'fc-strips-missing', 'fc-strips-malformed'),
    ('name', 'sdna.sequencer.strips.0.name', '', 'fc-name-valid', 'fc-name-missing', 'fc-name-malformed'),
    ('channel', 'sdna.sequencer.strips.0.channel', 1.5, 'fc-channel-valid', 'fc-channel-missing', 'fc-channel-malformed'),
    ('final_start', 'sdna.sequencer.strips.0.final_start', 5000, 'fc-final_start-valid', 'fc-final_start-missing', 'fc-final_start-malformed'),
    ('final_end', 'sdna.sequencer.strips.0.final_end', 'x', 'fc-final_end-valid', 'fc-final_end-missing', 'fc-final_end-malformed'),
    ('volume', 'sdna.sequencer.strips.0.volume', float('nan'), 'fc-volume-valid', 'fc-volume-missing', 'fc-volume-malformed'),
    ('volume_keys', 'sdna.sequencer.strips.0.volume_keys', [[4000.0]], 'fc-volume_keys-valid', 'fc-volume_keys-missing', 'fc-volume_keys-malformed'),
    ('volume_animated', 'sdna.sequencer.strips.0.volume_animated', 1, 'fc-volume_animated-valid', 'fc-volume_animated-missing', 'fc-volume_animated-malformed'),
    ('engine', 'sdna.scene.engine', 5, 'fc-engine-valid', 'fc-engine-missing', 'fc-engine-malformed'),
    ('use_nodes', 'sdna.scene.use_nodes', 1, 'fc-use_nodes-valid', 'fc-use_nodes-missing', 'fc-use_nodes-malformed'),
    ('frame_end', 'sdna.scene.frame_end', 4084.5, 'fc-frame_end-valid', 'fc-frame_end-missing', 'fc-frame_end-malformed'),
    ('cycles_written', 'sdna.scene.cycles_written', False, 'fc-cycles_written-valid', 'fc-cycles_written-missing', 'fc-cycles_written-malformed'),
    ('compositor_written', 'sdna.scene.compositor_written', 'yes', 'fc-compositor_written-valid', 'fc-compositor_written-missing', 'fc-compositor_written-malformed'),
    ('sequencer_present', 'sdna.scene.sequencer_present', False, 'fc-sequencer_present-valid', 'fc-sequencer_present-missing', 'fc-sequencer_present-malformed'),
    ('sound_datablocks', 'sdna.scene.sound_datablocks', True, 'fc-sound_datablocks-valid', 'fc-sound_datablocks-missing', 'fc-sound_datablocks-malformed'),
    ('animated_geometry', 'geom.objects.Rod.animated_geometry', ['location'], 'fc-animated_geometry-valid', 'fc-animated_geometry-missing', 'fc-animated_geometry-malformed'),
    ('rot_mode', 'dump_build.objects.0.rot_mode', 'ZYX', 'fc-rot_mode-valid', 'fc-rot_mode-missing', 'fc-rot_mode-malformed'),
    ('mesh', 'sdna.meshes.Rod.mesh', 'Other mesh', 'fc-mesh-valid', 'fc-mesh-missing', 'fc-mesh-malformed'),
    ('polys', 'geom.surfaces.Tray.polys', [[0, 1]], 'fc-polys-valid', 'fc-polys-missing', 'fc-polys-malformed'),
    ('shape_keys', 'sdna.meshes.Rod.shape_keys', 'Key.004', 'fc-shape_keys-valid', 'fc-shape_keys-missing', 'fc-shape_keys-malformed'),
    ('shape_keys', 'geom.meshes.Rod.shape_keys', [['Curl 09', 1.0]], 'fc-geom_shape_keys-valid', 'fc-geom_shape_keys-missing', 'fc-geom_shape_keys-malformed'),
]


def _walk(x, path):
    parts = path.split('.')
    for k in parts[:-1]:
        x = x[int(k)] if isinstance(x, list) else x[k]
    return x, (int(parts[-1]) if isinstance(x, list) else parts[-1])


def t_fields():
    base = mini()
    C.compare_bundle(base)
    for field, path, badv, cv, cm, cf in FIELD_CASES:
        x = copy.deepcopy(base)
        par, k = _walk(x, path)
        ok(k in par if isinstance(par, dict) else k < len(par), cv + ': field present in the accepted bundle')
        try:
            C.compare_bundle(x)
            ok(True, cv)
        except C.Fail as e:
            ok(False, '%s: valid bundle refused: %s' % (cv, e))
        for cid, mut in ((cm, lambda d, kk: d.pop(kk)), (cf, lambda d, kk: d.__setitem__(kk, copy.deepcopy(badv)))):
            x = copy.deepcopy(base)
            par, k = _walk(x, path)
            mut(par, k)
            raises(lambda: C.compare_bundle(x), C.Fail, cid, field if not path.startswith('dump_build') else 'dump_build')


# G1 census fields (sdna_u3.check_census guards every census write)
CENSUS_CASES = [
    ('libraries', 'fc-libraries-valid', 'fc-libraries-missing', 'fc-libraries-malformed'),
    ('files', 'fc-files-valid', 'fc-files-missing', 'fc-files-malformed'),
    ('scripts', 'fc-scripts-valid', 'fc-scripts-missing', 'fc-scripts-malformed'),
]


def t_census_fields():
    good = dict(libraries=[], files=[dict(kind='blend', path='/x/v6.blend', sha256='a' * 64)],
                scripts=[dict(path='/x/s.py', sha256='b' * 64)])
    for field, cv, cm, cf in CENSUS_CASES:
        ok(S.check_census(copy.deepcopy(good)) == good and field in good, cv)
        x = copy.deepcopy(good)
        x.pop(field)
        raises(lambda: S.check_census(x), S.ExtractError, cm, field)
        x = copy.deepcopy(good)
        x[field] = 'not a list'
        raises(lambda: S.check_census(x), S.ExtractError, cf, field)
    # files[0].kind / sha256 (fc-kind-*, fc-sha256-*): valid blend record, field removed, field malformed
    ok(good['files'][0]['kind'] == 'blend' and len(good['files'][0]['sha256']) == 64 and S.check_census(copy.deepcopy(good)) == good,
       'fc-kind-valid fc-sha256-valid')
    for cid, fld, val in (('fc-kind-missing', 'kind', None), ('fc-kind-malformed', 'kind', 5),
                          ('fc-sha256-missing', 'sha256', None), ('fc-sha256-malformed', 'sha256', 'abc')):
        x = copy.deepcopy(good)
        if val is None:
            x['files'][0].pop(fld)
        else:
            x['files'][0][fld] = val
        raises(lambda: S.check_census(x), S.ExtractError, cid, 'files[0]')
    # lifecycle:changed:param:d -> a changed census record is what gets returned/written, never the old one
    x = copy.deepcopy(good)
    x['scripts'][0]['sha256'] = 'c' * 64
    ok(S.check_census(copy.deepcopy(x)) == x and x != good, 'lifecycle:changed:param:d changed census -> changed result')
    x = copy.deepcopy(good)
    x['files'][0]['kind'] = 'image'
    raises(lambda: S.check_census(x), S.ExtractError, 'census kb: files[0] not the blend', 'files[0]')
    x = copy.deepcopy(good)
    x['scripts'] = []
    raises(lambda: S.check_census(x), S.ExtractError, 'census kb: no scripts', 'scripts')


# G4 pair compare(sd, ge): the two readers agree / disagree / one side missing
def t_pair():
    b = mini()
    ok(isinstance(C.compare_bundle(b), dict), 'pair-gesd-agree')
    x = mini()
    x['geom']['objects']['Rod']['quat'][0] = 0.5
    raises(lambda: C.compare_bundle(x), C.Fail, 'pair-gesd-disagree', 'quat')
    x = mini()
    x.pop('sdna')
    raises(lambda: C.compare_bundle(x), C.Fail, 'pair-gesd-missing_a', 'sdna')
    x = mini()
    x.pop('geom')
    raises(lambda: C.compare_bundle(x), C.Fail, 'pair-gesd-missing_b', 'geom')


# G5 lifecycle of the three writers (sdna_u3 main / --census, compare main): fresh write, identical rerun,
# and a changed input (record params sd, surf, sc) changes the written result or removes a stale one.
def t_lifecycle():
    d = os.path.join(SCRATCH, 'life')
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    out = os.path.join(d, 'sdna.json')
    run = lambda *a: subprocess.run([sys.executable] + list(a), capture_output=True, text=True)  # noqa: E731
    r1 = run(os.path.join(HERE, 'sdna_u3.py'), V6, out, '--surface', TRAY)
    ok(r1.returncode == 0 and 'SDNA OK' in r1.stdout and os.path.getsize(out) > 0, 'lifecycle:fresh sdna_u3 writes a new file')
    b1 = open(out, 'rb').read()
    r2 = run(os.path.join(HERE, 'sdna_u3.py'), V6, out, '--surface', TRAY)
    ok(r2.returncode == 0 and open(out, 'rb').read() == b1, 'lifecycle:unchanged identical rerun -> identical bytes')
    ok(not os.path.exists(out + '.part'), 'lifecycle: no partial file left')
    cen = os.path.join(d, 'deps.json')
    r3 = run(os.path.join(HERE, 'sdna_u3.py'), '--census', V6, cen, os.path.join(HERE, 'sdna_u3.py'))
    dc = json.load(open(cen)) if r3.returncode == 0 else {}
    ok(dc.get('libraries') == [] and dc['files'][0]['sha256'] == V6_SHA and len(dc['scripts']) == 1,
       'lifecycle: dependency census fresh (no libraries, v6 sha, script listed)')
    # changed:param:sd -> compare result follows its sdna input; a FAIL removes the older AGREE file
    b = mini()
    paths = {k: os.path.join(d, k + '.json') for k in ('sd', 'ge', 'db')}
    for k, v in (('sd', b['sdna']), ('ge', b['geom']), ('db', b['dump_build'])):
        json.dump(v, open(paths[k], 'w'))
    agree = os.path.join(d, 'agree.json')
    cmp_ = lambda: run(os.path.join(HERE, 'compare_extras2.py'), paths['sd'], paths['ge'], paths['db'], agree)  # noqa: E731
    ok(cmp_().returncode == 0 and os.path.exists(agree), 'lifecycle:fresh compare writes agree')
    a1 = open(agree, 'rb').read()
    ok(cmp_().returncode == 0 and open(agree, 'rb').read() == a1, 'lifecycle:unchanged compare rerun identical')
    b['sdna']['objects']['Rod']['rotmode'] = 'ZYX'
    json.dump(b['sdna'], open(paths['sd'], 'w'))
    r = cmp_()
    ok(r.returncode == 1 and 'EXTRAS2 FAIL' in r.stdout and not os.path.exists(agree),
       'lifecycle:changed:param:sd changed sdna -> FAIL and the stale agree file is removed')
    # changed:param:ge -> a changed Blender dump also turns AGREE into FAIL and removes the stale file
    b['sdna']['objects']['Rod']['rotmode'] = 'XYZ'
    json.dump(b['sdna'], open(paths['sd'], 'w'))
    ok(cmp_().returncode == 0 and os.path.exists(agree), 'lifecycle: restored inputs agree again')
    b['geom']['scene']['frame_end'] = 4000
    json.dump(b['geom'], open(paths['ge'], 'w'))
    r = cmp_()
    ok(r.returncode == 1 and 'frame_end' in r.stdout and not os.path.exists(agree),
       'lifecycle:changed:param:ge changed geom -> FAIL and the stale agree file is removed')
    # changed:param:surf -> a changed surface changes the floor height read
    s = copy.deepcopy(b['sdna']['surfaces']['Tray'])
    z1 = S.surface_z(s, I4, -1.0, 0.0)
    s['verts'][0][2] = 0.3
    ok(z1 is not None and S.surface_z(s, I4, -1.0, 0.0) != z1, 'lifecycle:changed:param:surf changed surface -> changed z')
    # changed:param:sc -> scene_record follows the scene
    ok(G.scene_record(_Scene(), 0) != G.scene_record(_Scene('BLENDER_EEVEE_NEXT', True, True), 0),
       'lifecycle:changed:param:sc changed scene -> changed record')
    shutil.rmtree(d, ignore_errors=True)


def t_shape_keys():
    """KIT-EXTRAS2-SHAPEKEYS plants: static curval and animated key_blocks are named causes for
    evaluated != base; all-zero curvals with no animation still FAIL; malformed records refuse."""
    leaf = dict(key='Key.004', reference='At rest',
                blocks=[dict(name='At rest', curval=0.0), dict(name='Curl 09', curval=1.0)], animated=[])

    def with_leaf(sk_sd, sk_ge, diff=True):
        x = mini()
        x['sdna']['meshes']['Rod']['shape_keys'] = copy.deepcopy(sk_sd)
        x['geom']['meshes']['Rod']['shape_keys'] = copy.deepcopy(sk_ge)
        if diff:
            x['geom']['meshes']['Rod']['evaluated']['bbox_max'][2] = 0.6
        return x

    def bad(x, name, needle):
        raises(lambda: C.compare(x['sdna'], x['geom'], x['dump_build']), C.Fail, 'sk kb: ' + name, needle)

    r = C.compare(*[with_leaf(leaf, leaf)[k] for k in ('sdna', 'geom', 'dump_build')])
    ok(dict(name='Rod', causes=['shape_key:Curl 09=1.0']) in r['evaluated_differs'],
       'sk: static curval!=0, no action -> allowed, cause named (the v6 turning-leaf shape)')
    anim = copy.deepcopy(leaf)
    anim['blocks'][1]['curval'] = 0.0
    anim['animated'] = ['key_blocks["Curl 09"].value']
    r = C.compare(*[with_leaf(anim, anim)[k] for k in ('sdna', 'geom', 'dump_build')])
    ok(dict(name='Rod', causes=['shape_key_animated:key_blocks["Curl 09"].value']) in r['evaluated_differs'],
       'sk: animated key_blocks, curval 0 -> allowed, cause named')
    zero = copy.deepcopy(leaf)
    zero['blocks'][1]['curval'] = 0.0
    bad(with_leaf(zero, zero), 'evaluated diff, all curvals 0, no animation', 'no modifier/animated')
    refonly = dict(key='Key', reference='At rest', blocks=[dict(name='At rest', curval=1.0)], animated=[])
    bad(with_leaf(refonly, refonly), 'reference keyblock curval is not a cause', 'no modifier/animated')
    bad(with_leaf(leaf, None), 'geom reader missed the Key datablock', 'one reader missed')
    bad(with_leaf(None, leaf), 'sdna reader missed the Key datablock', 'one reader missed')
    other = copy.deepcopy(leaf)
    other['blocks'][1]['curval'] = 0.5
    bad(with_leaf(leaf, other), 'curval disagreement between readers', 'curval')
    other = copy.deepcopy(leaf)
    other['animated'] = ['key_blocks["Curl 09"].value']
    bad(with_leaf(leaf, other), 'animated disagreement between readers', 'animated')
    for name, sk in (('record is a string', 'Key.004'),
                     ('record is a list of pairs', [['Curl 09', 1.0]]),
                     ('blocks not a list', dict(leaf, blocks={'Curl 09': 1.0})),
                     ('block entry unhashable list', dict(leaf, blocks=[['At rest', 0.0]])),
                     ('block name unhashable', dict(leaf, blocks=[dict(name=['At rest'], curval=0.0)])),
                     ('curval bool', dict(leaf, blocks=[dict(name='At rest', curval=0.0),
                                                       dict(name='Curl 09', curval=True)])),
                     ('curval nan', dict(leaf, blocks=[dict(name='At rest', curval=0.0),
                                                      dict(name='Curl 09', curval=float('nan'))])),
                     ('duplicate keyblock', dict(leaf, blocks=[dict(name='At rest', curval=0.0),
                                                               dict(name='At rest', curval=1.0)])),
                     ('reference not a keyblock', dict(leaf, reference='Basis')),
                     ('animated non-key_blocks path', dict(leaf, animated=['location'])),
                     ('animated duplicates', dict(leaf, animated=['key_blocks["A"].value'] * 2)),
                     ('extra field', dict(leaf, bogus=1)),
                     ('empty blocks', dict(leaf, blocks=[]))):
        bad(with_leaf(sk, leaf), 'sdna ' + name, 'shape_keys')
        bad(with_leaf(leaf, sk), 'geom ' + name, 'shape_keys')
    # bpy-side record from duck-typed fakes: action + driver paths, absence declared
    kb = lambda n, v: types.SimpleNamespace(name=n, value=v)  # noqa: E731
    fc = lambda p: types.SimpleNamespace(data_path=p)  # noqa: E731
    sk = types.SimpleNamespace(name='Key.004', reference_key=kb('At rest', 0.0),
                               key_blocks=[kb('At rest', 0.0), kb('Curl 09', 1.0)],
                               animation_data=types.SimpleNamespace(
                                   action=types.SimpleNamespace(fcurves=[fc('key_blocks["Curl 09"].value'), fc('location')]),
                                   drivers=[fc('key_blocks["Curl 08"].value')]))
    me = types.SimpleNamespace(name='Leaf', shape_keys=sk)
    ok(G.shape_key_record(me) == dict(key='Key.004', reference='At rest',
                                      blocks=[dict(name='At rest', curval=0.0), dict(name='Curl 09', curval=1.0)],
                                      animated=['key_blocks["Curl 08"].value', 'key_blocks["Curl 09"].value']),
       'sk bpy: record reads blocks + action/driver key_blocks paths')
    ok(G.shape_key_record(types.SimpleNamespace(name='Plain', shape_keys=None)) is None,
       'sk bpy: no shape keys declared null')
    raises(lambda: G.shape_key_record(types.SimpleNamespace(
        name='Bad', shape_keys=types.SimpleNamespace(name='Key', reference_key=kb('At rest', 0.0), key_blocks=[],
                                                     animation_data=None))),
        RuntimeError, 'sk bpy kb: empty key_blocks refused', 'no keyblocks')


def t_compare():
    base = mini()
    r = C.compare(base['sdna'], base['geom'], base['dump_build'])
    ok(r['evaluated_differs'] == [dict(name='Tray', causes=['modifier:Roundover'])],
       'cmp: modifier object listed as evaluated-differs with its cause named')
    def bad(mut, name, needle):
        x = mini()
        mut(x)
        raises(lambda: C.compare(x['sdna'], x['geom'], x['dump_build']), C.Fail, 'cmp kb: ' + name, needle)
    bad(lambda x: x['geom']['objects']['Rod'].__setitem__('rotmode', 'ZYX'), 'rotation mode mismatch silent', 'rotmode')
    bad(lambda x: x['geom']['objects']['Rod']['rot'].__setitem__(0, 1.6), 'rotation value', 'rot')
    bad(lambda x: x['geom']['objects']['Rod'].__setitem__('rot_axis_angle', [0.0, 0.0, 0.0, 1.0]), 'axis-angle order', 'axis_angle')
    bad(lambda x: x['geom']['objects'].pop('Rod'), 'object dropped', 'object sets')
    bad(lambda x: x['geom']['objects'].__setitem__('Extra', x['geom']['objects']['Rod']), 'object invented', 'object sets')
    bad(lambda x: x['geom']['meshes']['Rod']['base']['bbox_max'].__setitem__(0, 0.01), 'base bbox wrong axis', 'base')
    bad(lambda x: x['geom']['meshes']['Rod']['evaluated']['bbox_max'].__setitem__(2, 0.6), 'evaluated differs without modifier', 'no modifier/animated')
    bad(lambda x: x['geom']['sequencer']['strips'][0]['volume_keys'].pop(), 'fade key dropped', 'volume_keys')
    bad(lambda x: x['geom']['sequencer']['strips'].pop(), 'strip dropped', 'strip sets')
    bad(lambda x: x['sdna']['sequencer']['strips'][0].__setitem__('volume_animated', False), 'animated flag lies', 'volume_animated')
    bad(lambda x: x['geom']['scene'].__setitem__('frame_end', 4085), 'scene frame_end differs', 'scene.frame_end')
    bad(lambda x: x['geom']['scene'].__setitem__('use_nodes', False), 'scene flag (named by declared-written rule)', 'declared-written')
    bad(lambda x: x['geom']['objects']['Tray']['modifiers'][0].__setitem__(1, 'SOLIDIFY'), 'modifier type pair', 'modifier type')
    bad(lambda x: x['geom']['objects']['Rod'].__setitem__('animated_geometry', ['location']), 'animated_geometry non-geometry path', 'animated_geometry')
    bad(lambda x: x['sdna']['objects']['Rod'].__setitem__('rot_mode_typo', 'XYZ'), 'unknown field', 'unknown field')
    bad(lambda x: x['sdna']['scene'].__setitem__('cycles_written', False), 'declared-written flag lies', 'declared-written')
    bad(lambda x: x['dump_build']['objects'][0].__setitem__('rot_mode', 'ZYX'), 'dump_build rot_mode vs SDNA', 'rot_mode')
    bad(lambda x: x['dump_build']['objects'].pop(), 'dump_build object missing', 'dump_build object set')
    bad(lambda x: x['dump_build']['objects'][0].pop('rot_mode'), 'dump_build field missing', 'rot_mode')
    bad(lambda x: x['dump_build']['objects'][0]['loc'].__setitem__(0, 0.6), 'dump_build loc vs SDNA', 'loc')
    bad(lambda x: x['sdna']['objects']['Rod']['rot'].__setitem__(1, float('nan')), 'non-finite rotation', 'finite')
    bad(lambda x: x['geom'].pop('scene'), 'geom section missing', 'scene')
    bad(lambda x: x['sdna'].__setitem__('objects', {}), 'empty objects (vacuous)', 'no objects')
    bad(lambda x: x['geom']['surfaces']['Tray']['verts'][0].__setitem__(0, 2.0), 'tray vertex differs between readers', 'surfaces[Tray].verts')
    bad(lambda x: x['geom']['surfaces']['Tray'].__setitem__('polys', [[0, 2, 1]]), 'tray winding/topology differs', 'fan')
    bad(lambda x: x['sdna'].__setitem__('surfaces', {}), 'no tray surface (vacuous)', 'surfaces')

    def check(inp):
        try:
            C.compare_bundle(inp)
            return True
        except C.Fail:
            return False
    try:
        rep = assert_all_fail(check, base, allow_surviving=ALLOW, allow_not_applicable=NA)
        ok(True, 'catalogue: compare kills every mutant (allowed survivors named)')
        return rep
    except AssertionError as e:
        ok(False, 'catalogue: %s' % str(e)[:3000])


EV_REASON = ('evaluated bbox of a MODIFIER object (Tray: Bevel) has no second source: Blender\'s depsgraph '
             'evaluation is the only reader of modifier output (SDNA holds the base mesh). compare proves it may '
             'differ only where a modifier/animated geometry exists and lists it in evaluated_differs; its value is '
             'consumed as Blender evaluated it (recorded limit, U3-DUMP-EXTRAS-2)')
DB_EXTRA = ('dump_build.py schema is owned by unit1-inventory/inv_method/dump_build.py (25+ fields, many sections); '
            'compare reads only objects[].name/rot_mode/loc/scale, extra fields are equivalent')
ALLOW = {}
for _k in ('bbox_min.0', 'bbox_min.1', 'bbox_max.0', 'bbox_max.1', 'bbox_max.2'):
    ALLOW[('proof_not_content_bound', 'geom.meshes.Tray.evaluated.%s data mutated, proof untouched' % _k)] = EV_REASON
    for _f in ('0.0005', '0.004'):
        ALLOW[('tolerance_perturbation', 'geom.meshes.Tray.evaluated.%s value x(1+%s)' % (_k, _f))] = EV_REASON
ALLOW[('set_equality_both_ways', 'dump_build extra entry invented')] = DB_EXTRA
ALLOW[('set_equality_both_ways', 'dump_build.objects.0 extra entry invented')] = DB_EXTRA
ALLOW[('set_equality_both_ways', 'dump_build.objects.1 extra entry invented')] = DB_EXTRA
ALLOW[('identity_swap_count_preserving', 'dump_build.objects entries 0/1 swapped')] = (
    'dump_build objects are matched by name (set equality both ways enforced), list order carries no meaning')
NA = ('declared_evidence_skipped', 'boundary_and_span', 'timestamp_value', 'extent_vs_origin')
# NA reasons: no declared-evidence/waiver fields; no frame spans or bounds in the compared records (strip
# final_start/end are compared as set identity, mutated by other shapes); no timestamps; no extent/origin pairs.


def main():
    sd = t_real()
    t_zstd()
    t_extract_knownbad(sd)
    t_helpers()
    t_bpy_side()
    t_shape_keys()
    t_compare()
    t_fields()
    t_census_fields()
    t_pair()
    t_lifecycle()
    shutil.rmtree(SCRATCH, ignore_errors=True)
    print('%d checks, %d FAIL' % (N[0], len(FAILS)))
    print('ALL PASS' if not FAILS else 'FAILURES')
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
