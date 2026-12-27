"""U3-DUMP-EXTRAS-2 acceptance: the SDNA extraction (sdna_u3.py) and the in-Blender dump
(dump_u3_geometry.py) must agree, and the build-method dump (dump_build.py) must agree with both on what
it does carry. Plain Python, run by run_u3_dump.sh (step 0b on the SDNA file alone, step 5b on all three
after the Blender work so a disagreement is named in RESULT without losing the session).

Every input is schema-checked first: a missing or wrong-typed section/field FAILS by name (never an unnamed
crash, never skipped). Agreement rules (float32 floor F32_TOL, values read from the same stored float32):
  objects: same name set; rotmode equal; rot/drot/quat/dquat equal; axis-angle = [rot_angle]+rot_axis;
           parentinv equal; modifier names equal (types are enums vs ints: names only).
  meshes:  same mesh-object set; dims == bbox_max - bbox_min; base bbox equal to SDNA bbox; shape_keys
           (null, or {key, reference, blocks[{name, curval}], animated[key_blocks paths]}) equal between
           the two readers; evaluated bbox may differ only with a named cause (modifier, animated
           geometry, a non-reference keyblock curval != 0, or animated key_blocks), listed by name with
           its causes in evaluated_differs (the fill must use the evaluated value for them).
  strips:  same set of (name, channel, final_start, final_end); volume, volume_keys, volume_animated equal;
           volume_animated == bool(volume_keys) (absence declared, never read as zero).
  scene:   SCENE_KEYS equal; cycles_written/compositor_written agree with engine/use_nodes.
  dump_build.py: same object set; rot_mode == SDNA rotmode; loc/scale == SDNA (extract_spec precedent).

Run: python3 compare_extras2.py SDNA.json GEOM.json DUMPBUILD.json OUT.json
     python3 compare_extras2.py --sdna-only SDNA.json [--frames 4084]
"""
import json
import math
import os
import sys

SCENE_KEYS = ('engine', 'use_nodes', 'frame_start', 'frame_end', 'frame_current', 'fps', 'cycles_written',
              'compositor_written', 'sequencer_present', 'sound_datablocks')
F32_TOL = 2e-7  # relative float32 floor
# Modifier type pairs both readers must agree on (Blender eModifierType int in SDNA vs bpy identifier).
# 24 = eModifierType_Bevel (DNA_modifier_types.h); v6 'Roundover' modifiers carry 24. The pair is first
# confirmed against Blender in the admitted session (a wrong table value FAILS there by name). Unlisted
# pairs (v6: 54 'Surface normals') are reported in modifier_types and must be one-to-one across the file.
MOD_TYPES = {24: 'BEVEL'}
GEO_PREFIXES = ('modifiers[', 'data.', 'key_blocks[')
SDNA_OBJ = {'rotmode', 'rot', 'drot', 'quat', 'dquat', 'rot_axis', 'rot_angle', 'drot_axis', 'drot_angle', 'loc',
            'dloc', 'scale', 'dscale', 'parentinv', 'modifiers', 'type', 'data', 'data_code', 'parent'}
SDNA_MESH = {'mesh', 'totvert', 'totpoly', 'bbox_min', 'bbox_max', 'dims', 'shape_keys'}
SHAPE_KEYS = {'key', 'reference', 'blocks', 'animated'}
GEOM_OBJ = {'rotmode', 'rot', 'drot', 'quat', 'dquat', 'rot_axis_angle', 'parentinv', 'modifiers', 'animated_geometry'}
GEOM_MESH = {'mesh', 'totvert', 'base', 'evaluated', 'shape_keys'}
BBOX = {'bbox_min', 'bbox_max', 'dims'}
STRIP = {'name', 'type', 'channel', 'start', 'startofs', 'endofs', 'len', 'final_start', 'final_end', 'volume',
         'volume_keys', 'volume_animated'}
SCENE = set(SCENE_KEYS)


class Fail(Exception):
    pass


def _keys_only(d, allowed, where):
    extra = sorted(set(d) - set(allowed), key=str) if isinstance(d, dict) else []
    if extra:
        raise Fail('%s: unknown field(s) %r' % (where, extra[:5]))


def _need(d, key, where):
    if not isinstance(d, dict):
        raise Fail('%s: not an object (%s)' % (where, type(d).__name__))
    if key not in d:
        raise Fail('%s: missing %r' % (where, key))
    return d[key]


def _typed(d, key, where, kind):
    v = _need(d, key, where)
    w = '%s.%s' % (where, key)
    if kind == 'dict' and not isinstance(v, dict):
        raise Fail('%s: must be an object' % w)
    if kind == 'list' and not isinstance(v, list):
        raise Fail('%s: must be a list' % w)
    if kind == 'bool' and not isinstance(v, bool):
        raise Fail('%s: must be true/false' % w)
    if kind == 'str' and (not isinstance(v, str) or not v):
        raise Fail('%s: must be a non-empty string' % w)
    if kind == 'int' and (isinstance(v, bool) or not isinstance(v, int)):
        raise Fail('%s: must be an integer' % w)
    if kind == 'num':
        _num(v, w)
    if kind.startswith('vec'):
        _vec(v, int(kind[3:]), w)
    if kind == 'm4':
        if not isinstance(v, list) or len(v) != 4:
            raise Fail('%s: must be a 4x4 matrix' % w)
        for i, r in enumerate(v):
            _vec(r, 4, '%s[%d]' % (w, i))
    return v


def _num(v, w):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise Fail('%s: must be a finite number, got %r' % (w, v))


def _vec(v, n, w):
    if not isinstance(v, list) or len(v) != n:
        raise Fail('%s: must be a list of %d numbers' % (w, n))
    for i, x in enumerate(v):
        _num(x, '%s[%d]' % (w, i))


def _close(a, b, where):
    if isinstance(a, list) or isinstance(b, list):
        if not isinstance(a, list) or not isinstance(b, list) or len(a) != len(b):
            raise Fail('%s: shape %r vs %r' % (where, a, b))
        for i, (x, y) in enumerate(zip(a, b)):
            _close(x, y, '%s[%d]' % (where, i))
        return
    _num(a, where)
    _num(b, where)
    if abs(a - b) > F32_TOL * max(1.0, abs(a), abs(b)):
        raise Fail('%s: %r vs %r' % (where, a, b))


def _modlist(v, w, kind):
    """kind 'int' (SDNA enum) or 'str' (bpy identifier, CAPITALS/_ only)."""
    if not isinstance(v, list):
        raise Fail('%s: must be a list' % w)
    for i, m in enumerate(v):
        if not isinstance(m, list) or len(m) != 2 or not isinstance(m[0], str) or not m[0]:
            raise Fail('%s[%d]: must be [name, type]' % (w, i))
        t = m[1]
        if kind == 'int' and (isinstance(t, bool) or not isinstance(t, int) or t <= 0):
            raise Fail('%s[%d]: SDNA modifier type must be a positive integer, got %r' % (w, i, t))
        if kind == 'str' and (not isinstance(t, str) or not t or t.strip('ABCDEFGHIJKLMNOPQRSTUVWXYZ_')):
            raise Fail('%s[%d]: modifier type must be a Blender identifier, got %r' % (w, i, t))
    return v


def _bbox(b, w, allowed=BBOX):
    _keys_only(b, allowed, w)
    lo = _typed(b, 'bbox_min', w, 'vec3')
    hi = _typed(b, 'bbox_max', w, 'vec3')
    if any(hi[k] < lo[k] for k in range(3)):
        raise Fail('%s: bbox_max below bbox_min' % w)
    return lo, hi


def _keys(v, w):
    if not isinstance(v, list):
        raise Fail('%s: must be a list' % w)
    for i, k in enumerate(v):
        _vec(k, 2, '%s[%d]' % (w, i))
    return v


def _shape_keys(v, w):
    """shape_keys record: null (declared absence) or {key, reference, blocks[{name, curval}],
    animated[key_blocks paths]}. Every malformed shape refuses by name: a wrong-typed or unhashable
    record must never read as 'no shape keys' and quietly re-open the evaluated!=base blind spot."""
    if v is None:
        return None
    if not isinstance(v, dict):
        raise Fail('%s.shape_keys: must be null or an object, got %s' % (w, type(v).__name__))
    _keys_only(v, SHAPE_KEYS, w + '.shape_keys')
    _typed(v, 'key', w + '.shape_keys', 'str')
    ref = _typed(v, 'reference', w + '.shape_keys', 'str')
    blocks = _typed(v, 'blocks', w + '.shape_keys', 'list')
    if not blocks:
        raise Fail('%s.shape_keys.blocks: empty (a Key datablock always has its reference keyblock)' % w)
    names = []
    for i, b in enumerate(blocks):
        bw = '%s.shape_keys.blocks[%d]' % (w, i)
        if not isinstance(b, dict):
            raise Fail('%s: must be an object {name, curval}, got %s' % (bw, type(b).__name__))
        _keys_only(b, {'name', 'curval'}, bw)
        nm = _typed(b, 'name', bw, 'str')
        _typed(b, 'curval', bw, 'num')
        if nm in names:
            raise Fail('%s: duplicate keyblock name %r' % (bw, nm))
        names.append(nm)
    if ref not in names:
        raise Fail('%s.shape_keys.reference: %r is not one of the keyblocks %r' % (w, ref, names))
    animated = _typed(v, 'animated', w + '.shape_keys', 'list')
    for i, p in enumerate(animated):
        if not isinstance(p, str) or not p.startswith('key_blocks['):
            raise Fail('%s.shape_keys.animated[%d]: must be a key_blocks data path, got %r' % (w, i, p))
    if animated != sorted(set(animated)):
        raise Fail('%s.shape_keys.animated: must be sorted with no duplicates' % w)
    return v


def _shape_key_causes(sk):
    """Named shape-key causes for evaluated != base: a non-reference keyblock held at curval != 0
    deforms the evaluated mesh with no modifier and no action; animated key_blocks paths move it."""
    if not sk:
        return []
    out = ['shape_key:%s=%r' % (b['name'], b['curval']) for b in sk['blocks']
           if b['name'] != sk['reference'] and b['curval'] != 0]
    return out + ['shape_key_animated:%s' % p for p in sk['animated']]


def _strips(seq, where):
    _keys_only(seq, {'strips', 'scene_action'}, where)
    strips = _typed(seq, 'strips', where, 'list')
    out = {}
    for i, s in enumerate(strips):
        w = '%s.strips[%d]' % (where, i)
        _keys_only(s, STRIP, w)
        nm = _typed(s, 'name', w, 'str')
        if nm in out:
            raise Fail('%s: duplicate strip name %r' % (w, nm))
        _typed(s, 'channel', w, 'int')
        a = _typed(s, 'final_start', w, 'num')
        b = _typed(s, 'final_end', w, 'num')
        if b <= a:
            raise Fail('%s: final_end <= final_start' % w)
        _typed(s, 'volume', w, 'num')
        k = _keys(_need(s, 'volume_keys', w), w + '.volume_keys')
        if _typed(s, 'volume_animated', w, 'bool') != bool(k):
            raise Fail('%s: volume_animated disagrees with volume_keys' % w)
        out[nm] = s
    return out


def _scene(sc, where):
    _keys_only(sc, SCENE, where)
    _typed(sc, 'engine', where, 'str')
    for k in ('use_nodes', 'cycles_written', 'compositor_written', 'sequencer_present'):
        _typed(sc, k, where, 'bool')
    for k in ('frame_start', 'frame_end', 'frame_current', 'fps', 'sound_datablocks'):
        _typed(sc, k, where, 'int')
    if sc['cycles_written'] != (sc['engine'] == 'CYCLES') or sc['compositor_written'] != sc['use_nodes']:
        raise Fail('%s: declared-written flags disagree with engine/use_nodes (cycles_written=%r engine=%r, '
                   'compositor_written=%r use_nodes=%r)' % (where, sc['cycles_written'], sc['engine'],
                                                            sc['compositor_written'], sc['use_nodes']))
    return sc


def check_sdna(sd, frames=None):
    """Schema + self-consistency of the SDNA file alone (declared absence, frame range)."""
    _keys_only(sd, {'source', 'objects', 'meshes', 'surfaces', 'sequencer', 'scene'}, 'sdna')
    _typed(sd, 'source', 'sdna', 'str')
    for sn, sf in _typed(sd, 'surfaces', 'sdna', 'dict').items():
        w = 'sdna.surfaces[%s]' % sn
        _keys_only(sf, {'verts', 'tris'}, w)
        vs = _typed(sf, 'verts', w, 'list')
        ts = _typed(sf, 'tris', w, 'list')
        if not vs or not ts:
            raise Fail('%s: empty verts/tris' % w)
        for i, v in enumerate(vs):
            _vec(v, 3, '%s.verts[%d]' % (w, i))
        for i, t in enumerate(ts):
            if not isinstance(t, list) or len(t) != 3 or not all(
                    isinstance(k, int) and not isinstance(k, bool) and 0 <= k < len(vs) for k in t):
                raise Fail('%s.tris[%d]: must be 3 vertex indices in range' % (w, i))
    surfs = sd['surfaces']
    objs = _typed(sd, 'objects', 'sdna', 'dict')
    mes = _typed(sd, 'meshes', 'sdna', 'dict')
    strips = _strips(_typed(sd, 'sequencer', 'sdna', 'dict'), 'sdna.sequencer')
    scn = _scene(_typed(sd, 'scene', 'sdna', 'dict'), 'sdna.scene')
    if not objs:
        raise Fail('sdna: no objects')
    for n, o in objs.items():
        w = 'sdna.objects[%s]' % n
        _keys_only(o, SDNA_OBJ, w)
        _typed(o, 'rotmode', w, 'str')
        for k in ('rot', 'drot', 'rot_axis', 'loc', 'scale'):
            _typed(o, k, w, 'vec3')
        for k in ('quat', 'dquat'):
            _typed(o, k, w, 'vec4')
        _typed(o, 'rot_angle', w, 'num')
        _typed(o, 'parentinv', w, 'm4')
        _modlist(_need(o, 'modifiers', w), w + '.modifiers', 'int')
        dc = _need(o, 'data_code', w)
        if dc is not None and (not isinstance(dc, str) or not dc):
            raise Fail('%s.data_code: must be a block code string or null' % w)
        dn = _need(o, 'data', w)
        if (dn is None) != (dc is None) or (dn is not None and (not isinstance(dn, str) or not dn)):
            raise Fail('%s.data: must name the data block exactly when data_code is set' % w)
    for n, m in mes.items():
        w = 'sdna.meshes[%s]' % n
        _keys_only(m, SDNA_MESH, w)
        if n not in objs or objs[n]['data_code'] != 'ME':
            raise Fail('%s: not a mesh object' % w)
        if _need(m, 'mesh', w) != objs[n]['data']:
            raise Fail('%s.mesh: %r is not the object data %r' % (w, m['mesh'], objs[n]['data']))
        _shape_keys(_need(m, 'shape_keys', w), w)
        if _need(m, 'bbox_min', w) is None:
            if m.get('bbox_max') is not None or m.get('dims') is not None:
                raise Fail('%s: partial empty bbox' % w)
            continue
        lo, hi = _bbox(m, w, SDNA_MESH)
        _close(_typed(m, 'dims', w, 'vec3'), [hi[k] - lo[k] for k in range(3)], w + '.dims')
    for sn, sf in surfs.items():
        # second source for the triangle geometry: the same base mesh positions give the mesh bbox
        w = 'sdna.surfaces[%s]' % sn
        if sn not in mes or mes[sn]['bbox_min'] is None:
            raise Fail('%s: surface object is not a non-empty mesh' % w)
        vs = sf['verts']
        _close([min(v[k] for v in vs) for k in range(3)], mes[sn]['bbox_min'], w + '.verts bbox_min vs mesh')
        _close([max(v[k] for v in vs) for k in range(3)], mes[sn]['bbox_max'], w + '.verts bbox_max vs mesh')
        if len({tuple(t) for t in sf['tris']}) != len(sf['tris']) or any(len(set(t)) != 3 for t in sf['tris']):
            raise Fail('%s.tris: degenerate or duplicate triangle' % w)
    if not surfs:
        raise Fail('sdna.surfaces: empty (the tray surface is the point of the extraction; run with --surface)')
    want = {n for n, o in objs.items() if o['data_code'] == 'ME'}
    if want != set(mes):
        raise Fail('sdna: mesh set != mesh objects (missing %r, extra %r)' % (
            sorted(want - set(mes))[:5], sorted(set(mes) - want)[:5]))
    if not scn['sequencer_present'] and strips:
        raise Fail('sdna.scene: sequencer_present false but strips are listed')
    if frames is not None and scn['frame_end'] != frames:
        raise Fail('sdna.scene: frame_end %r != %r' % (scn['frame_end'], frames))
    return dict(objects=len(objs), meshes=len(mes), strips=len(strips))


def compare(sd, ge, db):
    check_sdna(sd)
    _keys_only(ge, {'source', 'objects', 'meshes', 'surfaces', 'sequencer', 'scene'}, 'geom')
    gsf = _typed(ge, 'surfaces', 'geom', 'dict')
    if set(gsf) != set(sd['surfaces']):
        raise Fail('surface sets differ: sdna %r vs geom %r' % (sorted(sd['surfaces']), sorted(gsf)))
    for sn, a in sd['surfaces'].items():
        w = 'geom.surfaces[%s]' % sn
        _keys_only(gsf[sn], {'verts', 'polys'}, w)
        _close(a['verts'], _typed(gsf[sn], 'verts', w, 'list'), 'surfaces[%s].verts' % sn)
        fan = []
        for i, pl in enumerate(_typed(gsf[sn], 'polys', w, 'list')):
            if not isinstance(pl, list) or len(pl) < 3 or not all(isinstance(k, int) and not isinstance(k, bool) for k in pl):
                raise Fail('%s.polys[%d]: must list >= 3 vertex indices' % (w, i))
            fan += [[pl[0], pl[k], pl[k + 1]] for k in range(1, len(pl) - 1)]
        if fan != a['tris']:
            raise Fail('surfaces[%s].tris: SDNA triangles differ from the fan of the Blender polygons' % sn)
    if os.path.realpath(_typed(ge, 'source', 'geom', 'str')) != os.path.realpath(sd['source']):
        raise Fail('source: geom read %r, sdna read %r (different files)' % (ge['source'], sd['source']))
    so = sd['objects']
    go = _typed(ge, 'objects', 'geom', 'dict')
    pairs = {}
    if set(so) != set(go):
        raise Fail('object sets differ: sdna-only %r, geom-only %r' % (sorted(set(so) - set(go))[:5], sorted(set(go) - set(so))[:5]))
    for n in sorted(so):
        a, b, w = so[n], go[n], 'geom.objects[%s]' % n
        _keys_only(b, GEOM_OBJ, w)
        if _typed(b, 'rotmode', w, 'str') != a['rotmode']:
            raise Fail('objects[%s]: rotmode %r vs %r' % (n, a['rotmode'], b['rotmode']))
        for k in ('rot', 'drot', 'quat', 'dquat', 'parentinv'):
            _close(a[k], _need(b, k, w), 'objects[%s].%s' % (n, k))
        _close([a['rot_angle']] + list(a['rot_axis']), _typed(b, 'rot_axis_angle', w, 'vec4'), 'objects[%s].axis_angle' % n)
        gmods = _modlist(_need(b, 'modifiers', w), w + '.modifiers', 'str')
        if [m[0] for m in a['modifiers']] != [m[0] for m in gmods]:
            raise Fail('objects[%s]: modifier names differ' % n)
        for (_, ti), (_, ts) in zip(a['modifiers'], gmods):
            if ti in MOD_TYPES and MOD_TYPES[ti] != ts:
                raise Fail('objects[%s]: modifier type %r is %r in SDNA terms, geom says %r' % (n, ti, MOD_TYPES[ti], ts))
            if pairs.setdefault(ti, ts) != ts:
                raise Fail('objects[%s]: SDNA modifier type %r maps to both %r and %r' % (n, ti, pairs[ti], ts))
        ag = _typed(b, 'animated_geometry', w, 'list')
        if not all(isinstance(p, str) and p.startswith(GEO_PREFIXES) for p in ag):
            raise Fail('%s.animated_geometry: must list geometry data paths %r' % (w, GEO_PREFIXES))
    sm = sd['meshes']
    gm = _typed(ge, 'meshes', 'geom', 'dict')
    if set(sm) != set(gm):
        raise Fail('mesh sets differ: sdna-only %r, geom-only %r' % (sorted(set(sm) - set(gm))[:5], sorted(set(gm) - set(sm))[:5]))
    evaluated_differs = []
    for n in sorted(sm):
        w = 'geom.meshes[%s]' % n
        _keys_only(gm[n], GEOM_MESH, w)
        base = _need(gm[n], 'base', w)
        ev = _need(gm[n], 'evaluated', w)
        gsk = _shape_keys(_need(gm[n], 'shape_keys', w), w)
        ssk = sm[n]['shape_keys']  # schema-checked by check_sdna above
        if (ssk is None) != (gsk is None):
            raise Fail('meshes[%s].shape_keys: sdna %r vs geom %r (one reader missed the Key datablock)'
                       % (n, ssk and ssk['key'], gsk and gsk['key']))
        if ssk is not None:
            if ssk['key'] != gsk['key'] or ssk['reference'] != gsk['reference']:
                raise Fail('meshes[%s].shape_keys: sdna key/reference %r/%r vs geom %r/%r'
                           % (n, ssk['key'], ssk['reference'], gsk['key'], gsk['reference']))
            if [b['name'] for b in ssk['blocks']] != [b['name'] for b in gsk['blocks']]:
                raise Fail('meshes[%s].shape_keys.blocks: keyblock names differ between readers' % n)
            for sb, gb in zip(ssk['blocks'], gsk['blocks']):
                _close(sb['curval'], gb['curval'], 'meshes[%s].shape_keys.blocks[%s].curval' % (n, sb['name']))
            if ssk['animated'] != gsk['animated']:
                raise Fail('meshes[%s].shape_keys.animated: sdna %r vs geom %r' % (n, ssk['animated'], gsk['animated']))
        causes = (['modifier:%s' % m[0] for m in so[n]['modifiers']]
                  + ['animated_geometry:%s' % p for p in go[n]['animated_geometry']]
                  + _shape_key_causes(ssk))
        if sm[n]['bbox_min'] is None:
            if base is not None:
                raise Fail('meshes[%s]: sdna empty, geom not' % n)
            if ev is not None:
                _bbox(ev, w + '.evaluated')
                evaluated_differs.append(dict(name=n, causes=causes or ['evaluated_present_base_empty']))
            continue
        blo, bhi = _bbox(base, w + '.base')
        _close(sm[n]['bbox_min'], blo, 'meshes[%s].base.bbox_min' % n)
        _close(sm[n]['bbox_max'], bhi, 'meshes[%s].base.bbox_max' % n)
        elo, ehi = _bbox(ev, w + '.evaluated')
        try:
            _close(blo + bhi, elo + ehi, 'x')
        except Fail:
            if not causes:
                raise Fail('meshes[%s]: evaluated bbox differs from base with no modifier/animated '
                           'geometry/shape-key cause' % n)
            evaluated_differs.append(dict(name=n, causes=causes))
    ss = _strips(sd['sequencer'], 'sdna.sequencer')
    gs = _strips(_typed(ge, 'sequencer', 'geom', 'dict'), 'geom.sequencer')
    key = lambda s: (s['name'], s['channel'], s['final_start'], s['final_end'])  # noqa: E731
    if sorted(map(key, ss.values())) != sorted(map(key, gs.values())):
        raise Fail('strip sets differ: %r vs %r' % (sorted(map(key, ss.values()))[:4], sorted(map(key, gs.values()))[:4]))
    for nm, s in ss.items():
        _close(s['volume'], gs[nm]['volume'], 'strip[%s].volume' % nm)
        _close(s['volume_keys'], gs[nm]['volume_keys'], 'strip[%s].volume_keys' % nm)
        if s['volume_animated'] != gs[nm]['volume_animated']:
            raise Fail('strip[%s].volume_animated differs' % nm)
    sc = sd['scene']
    gc = _scene(_typed(ge, 'scene', 'geom', 'dict'), 'geom.scene')
    for k in SCENE_KEYS:
        if gc[k] != sc[k]:
            raise Fail('scene.%s: sdna %r vs geom %r' % (k, sc[k], gc[k]))
    if len(set(pairs.values())) != len(pairs):
        raise Fail('modifier types not one-to-one: %r' % pairs)
    dbo = _typed(db, 'objects', 'dump_build', 'list')
    names = set()
    for i, o in enumerate(dbo):
        w = 'dump_build.objects[%d]' % i
        n = _typed(o, 'name', w, 'str')
        if n in names:
            raise Fail('%s: duplicate %r' % (w, n))
        names.add(n)
        if n not in so:
            raise Fail('dump_build object %r not in SDNA' % n)
        if _typed(o, 'rot_mode', w, 'str') != so[n]['rotmode']:
            raise Fail('objects[%s]: dump_build rot_mode %r vs sdna %r' % (n, o['rot_mode'], so[n]['rotmode']))
        _close(so[n]['loc'], _typed(o, 'loc', w, 'vec3'), 'objects[%s].loc' % n)
        _close(so[n]['scale'], _typed(o, 'scale', w, 'vec3'), 'objects[%s].scale' % n)
    if names != set(so):
        raise Fail('dump_build object set != SDNA (sdna-only %r, dump-only %r)' % (
            sorted(set(so) - names)[:5], sorted(names - set(so))[:5]))
    return dict(objects=len(so), meshes=len(sm), strips=len(ss), dump_build_objects=len(names),
                evaluated_differs=evaluated_differs, modifier_types={str(k): v for k, v in sorted(pairs.items())},
                sequencer_present=gc['sequencer_present'], sound_datablocks=gc['sound_datablocks'])


def compare_bundle(bundle):
    """compare() on {sdna, geom, dump_build}; a missing part fails by name."""
    _keys_only(bundle, {'sdna', 'geom', 'dump_build'}, 'bundle')
    return compare(_typed(bundle, 'sdna', 'bundle', 'dict'), _typed(bundle, 'geom', 'bundle', 'dict'),
                   _typed(bundle, 'dump_build', 'bundle', 'dict'))


def main(argv):
    if argv and argv[0] == '--sdna-only':
        frames = int(argv[argv.index('--frames') + 1]) if '--frames' in argv else None
        r = check_sdna(json.load(open(argv[1])), frames)
        print('EXTRAS2 SDNA OK', json.dumps(r))
        return
    if os.path.exists(argv[3]):
        os.remove(argv[3])  # a FAIL must never leave an older AGREE result standing
    sd, ge, db = (json.load(open(p)) for p in argv[:3])
    r = compare(sd, ge, db)
    with open(argv[3], 'w') as fh:
        json.dump(r, fh, indent=1)
    print('EXTRAS2 AGREE', json.dumps(r))


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except Fail as e:
        print('EXTRAS2 FAIL', e)
        sys.exit(1)
