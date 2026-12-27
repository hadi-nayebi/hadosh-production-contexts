"""U3-DUMP-EXTRAS-2: pure-Python, read-only SDNA extraction from the Unit 3 v6 .blend (no Blender).

Closes the three dump-source gaps U3-SPEC-FILL-PREP found (SPEC-FILL-MAP.md): dump_build.py writes no
mesh geometry, no sequencer fade fields and no rotation values (rot_mode only). Method = the Unit 2
precedent (unit2-build/extract_spec.py sdna_objects: exact stored float32 values parsed from the .blend
SDNA, Blender file-format docs https://developer.blender.org/docs/features/core/blend_file/), reusing
unit2-build/blendread.py's reader. Never writes the .blend; a zstd file is decompressed to a scratch copy
under unit3-build/dump/ (never /tmp, never the source).

Writes (one JSON):
  objects{name: {type, data, parent, rotmode, rot, drot, quat, dquat, rot_axis, rot_angle, drot_axis,
                 drot_angle, loc, dloc, scale, dscale, parentinv, modifiers[[name, type]]}}
  meshes{object name: {mesh, totvert, totpoly, bbox_min, bbox_max, dims, shape_keys}}   base mesh, LOCAL
            space; shape_keys is null (declared absence) or {key, reference, blocks[{name, curval}],
            animated[key_blocks paths from the Key datablock's action + drivers]}: a non-reference
            keyblock with curval != 0 deforms the evaluated mesh with no modifier (KIT-EXTRAS2-SHAPEKEYS)
  surfaces{object name: {verts, tris}}    full triangle geometry, only for --surface objects (the tray)
  sequencer{strips[{name, type, channel, start, startofs, endofs, len, final_start, final_end, volume,
            volume_keys[[frame, value]] | [] , volume_animated}], scene_action}
  scene{engine, use_nodes, frame_start, frame_end, fps, cycles_written, compositor_written}
Absence is declared, never zero: a strip with no volume F-curve has volume_keys [] and
volume_animated False (the stored volume is the whole-strip level); a mesh with no position layer is a
named error. Pure helpers rod_diameter() and surface_z() are what the spec fill uses (world extent per
axis = local extent x matrix column length; never local extent alone).

Run: python3 unit3-build/sdna_u3.py <in.blend> <out.json> [--surface NAME ...]
"""
import json
import math
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'unit2-build'))
from blendread import Blend  # noqa: E402

ROT_MODES = {0: 'QUATERNION', 1: 'XYZ', 2: 'XZY', 3: 'YXZ', 4: 'YZX', 5: 'ZXY', 6: 'ZYX', -1: 'AXIS_ANGLE'}
POSITION = 'position'          # Blender 4.x vertex position attribute (CustomData vdata, CD_PROP_FLOAT3)
CORNER_VERT = '.corner_vert'   # face corner -> vertex index (ldata)
CD_PROP_FLOAT3 = 48
CD_PROP_INT32 = 11
SEQ_SOUND = 4                  # Sequence.type SEQ_TYPE_SOUND_RAM


class ExtractError(Exception):
    pass


def open_blend(path, scratch_dir):
    with open(path, 'rb') as fh:
        head = fh.read(7)
    if head == b'BLENDER':
        return Blend(path)
    os.makedirs(scratch_dir, exist_ok=True)
    tmp = os.path.join(scratch_dir, os.path.basename(path) + '.raw')
    with open(tmp, 'wb') as out:
        r = subprocess.run(['zstd', '-dc', path], stdout=out, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise ExtractError('%s: zstd decompress failed (truncated or corrupt?): %s'
                           % (path, r.stderr.decode('utf-8', 'replace').strip()[-200:]))
    return Blend(tmp)


class Reader:
    def __init__(self, B):
        self.B = B
        self.ID = B.field('ID', 'name')
        self.LB = B.field('ListBase', 'first')

    def f(self, s, n):
        try:
            return self.B.field(s, n)
        except KeyError:
            raise ExtractError('SDNA has no field %s.%s (Blender version differs from 4.3?)' % (s, n))

    def name(self, at):
        return self.B.cstr(at + self.ID['off'])[2:]

    def ptr_at(self, at, s, n):
        return self.B.ptr(at + self.f(s, n)['off'])

    def data(self, p):
        blk = self.B.byptr.get(p) if p else None
        return blk['data'] if blk and blk['code'] != b'ENDB' else None

    def code(self, p):
        blk = self.B.byptr.get(p) if p else None
        return blk['code'].rstrip(b'\0').decode() if blk and blk['code'] != b'ENDB' else None

    def floats(self, at, s, n, k):
        return list(self.B.rd(at + self.f(s, n)['off'], '%df' % k))

    def scalar(self, at, s, n, fmt):
        return self.B.rd(at + self.f(s, n)['off'], fmt)[0]

    def listbase(self, at, s, n, item, nxt='next'):
        p = self.B.ptr(at + self.f(s, n)['off'] + self.LB['off'])
        seen = set()
        while p and p not in seen:
            seen.add(p)
            d = self.data(p)
            if d is None:
                break
            yield d
            p = self.B.ptr(d + self.f(item, nxt)['off'])

    def layers(self, me, cdname):
        B = self.B
        cd = me + self.f('Mesh', cdname)['off']
        n = B.rd(cd + self.f('CustomData', 'totlayer')['off'], 'i')[0]
        base = self.data(B.ptr(cd + self.f('CustomData', 'layers')['off']))
        if base is None or n <= 0:
            return {}
        sz = B.tlen[B.types.index('CustomDataLayer')]
        out = {}
        for i in range(n):
            at = base + i * sz
            out[B.cstr(at + self.f('CustomDataLayer', 'name')['off'])] = (
                B.rd(at + self.f('CustomDataLayer', 'type')['off'], 'i')[0],
                self.data(B.ptr(at + self.f('CustomDataLayer', 'data')['off'])))
        return out


def objects(R):
    out = {}
    for blk in R.B.blocks:
        if blk['code'] != b'OB\0\0':
            continue
        at = blk['data']
        nm = R.name(at)
        if nm in out:
            raise ExtractError('duplicate object name %r' % nm)
        par = R.ptr_at(at, 'Object', 'parent')
        dat = R.ptr_at(at, 'Object', 'data')
        rm = R.scalar(at, 'Object', 'rotmode', 'h')
        if rm not in ROT_MODES:
            raise ExtractError('%s: unknown rotmode %r' % (nm, rm))
        mods = [[R.B.cstr(m + R.f('ModifierData', 'name')['off']), R.B.rd(m + R.f('ModifierData', 'type')['off'], 'i')[0]]
                for m in R.listbase(at, 'Object', 'modifiers', 'ModifierData')]
        pi = R.floats(at, 'Object', 'parentinv', 16)
        out[nm] = dict(
            type=R.scalar(at, 'Object', 'type', 'h'),
            data=R.name(R.data(dat)) if R.data(dat) is not None else None,
            data_code=R.code(dat),
            parent=R.name(R.data(par)) if R.data(par) is not None else None,
            rotmode=ROT_MODES[rm],
            rot=R.floats(at, 'Object', 'rot', 3), drot=R.floats(at, 'Object', 'drot', 3),
            quat=R.floats(at, 'Object', 'quat', 4), dquat=R.floats(at, 'Object', 'dquat', 4),
            rot_axis=R.floats(at, 'Object', 'rotAxis', 3), rot_angle=R.scalar(at, 'Object', 'rotAngle', 'f'),
            drot_axis=R.floats(at, 'Object', 'drotAxis', 3), drot_angle=R.scalar(at, 'Object', 'drotAngle', 'f'),
            loc=R.floats(at, 'Object', 'loc', 3), dloc=R.floats(at, 'Object', 'dloc', 3),
            scale=R.floats(at, 'Object', 'size', 3), dscale=R.floats(at, 'Object', 'dscale', 3),
            parentinv=[pi[i * 4:(i + 1) * 4] for i in range(4)],
            modifiers=mods)
    return out


def _mesh_at(R, obname):
    for blk in R.B.blocks:
        if blk['code'] == b'OB\0\0' and R.name(blk['data']) == obname:
            p = R.ptr_at(blk['data'], 'Object', 'data')
            if R.code(p) != 'ME':
                raise ExtractError('%s: object data is %r, not a mesh' % (obname, R.code(p)))
            return R.data(p)
    raise ExtractError('object %r not in the file' % obname)


def positions(R, me, label):
    n = R.scalar(me, 'Mesh', 'totvert', 'i')
    lay = R.layers(me, 'vdata')
    if POSITION not in lay:
        raise ExtractError('%s: no %r vertex layer' % (label, POSITION))
    t, d = lay[POSITION]
    if t != CD_PROP_FLOAT3 or d is None:
        raise ExtractError('%s: %r layer type %r / data %r' % (label, POSITION, t, d))
    flat = R.B.rd(d, '%df' % (3 * n))
    return [flat[i * 3:i * 3 + 3] for i in range(n)]


def _fcurve_paths(R, act):
    rp = R.f('FCurve', 'rna_path')
    out = []
    for fc in R.listbase(act, 'bAction', 'curves', 'FCurve'):
        p = R.data(R.B.ptr(fc + rp['off']))
        out.append(R.B.cstr(p) if p is not None else '')
    return out


def shape_keys(R, me, label):
    """Mesh.key (Key datablock) as {key, reference, blocks[{name, curval}], animated[key_blocks paths]},
    or None when the mesh has no shape keys (declared absence). Animated paths come from the Key
    datablock's own AnimData (action + drivers): shape-key animation lives there, never on the object
    or mesh-data actions dump_u3_geometry.collect() read before (KIT-EXTRAS2-SHAPEKEYS)."""
    kp = R.ptr_at(me, 'Mesh', 'key')
    if not kp:
        return None
    if R.code(kp) != 'KE' or R.data(kp) is None:
        raise ExtractError('%s: Mesh.key is %r, not a Key datablock' % (label, R.code(kp)))
    key = R.data(kp)
    name_off = R.f('KeyBlock', 'name')['off']
    blocks = [dict(name=R.B.cstr(kb + name_off), curval=R.scalar(kb, 'KeyBlock', 'curval', 'f'))
              for kb in R.listbase(key, 'Key', 'block', 'KeyBlock')]
    if not blocks:
        raise ExtractError('%s: Key %r has no keyblocks' % (label, R.name(key)))
    refp = R.ptr_at(key, 'Key', 'refkey')
    if not refp or R.data(refp) is None:
        raise ExtractError('%s: Key %r has no reference keyblock' % (label, R.name(key)))
    paths = []
    adt = R.data(R.ptr_at(key, 'Key', 'adt'))
    if adt is not None:
        act = R.data(R.B.ptr(adt + R.f('AnimData', 'action')['off']))
        if act is not None:
            paths += _fcurve_paths(R, act)
        rp = R.f('FCurve', 'rna_path')
        for fc in R.listbase(adt, 'AnimData', 'drivers', 'FCurve'):
            p = R.data(R.B.ptr(fc + rp['off']))
            paths.append(R.B.cstr(p) if p is not None else '')
    return dict(key=R.name(key), reference=R.B.cstr(R.data(refp) + name_off), blocks=blocks,
                animated=sorted({p for p in paths if p.startswith('key_blocks[')}))


def meshes(R, objs):
    out = {}
    for nm, o in sorted(objs.items()):
        if o['data_code'] != 'ME':
            continue
        me = _mesh_at(R, nm)
        v = positions(R, me, nm)
        sk = shape_keys(R, me, nm)
        if not v:
            out[nm] = dict(mesh=o['data'], totvert=0, totpoly=R.scalar(me, 'Mesh', 'totpoly', 'i'),
                           bbox_min=None, bbox_max=None, dims=None, shape_keys=sk)
            continue
        lo = [min(p[k] for p in v) for k in range(3)]
        hi = [max(p[k] for p in v) for k in range(3)]
        out[nm] = dict(mesh=o['data'], totvert=len(v), totpoly=R.scalar(me, 'Mesh', 'totpoly', 'i'),
                       bbox_min=lo, bbox_max=hi, dims=[hi[k] - lo[k] for k in range(3)], shape_keys=sk)
    return out


def surface(R, obname):
    """Triangulated base mesh (local space): verts + fan triangles from poly_offset_indices/.corner_vert."""
    me = _mesh_at(R, obname)
    v = positions(R, me, obname)
    npoly = R.scalar(me, 'Mesh', 'totpoly', 'i')
    nloop = R.scalar(me, 'Mesh', 'totloop', 'i')
    offs = R.data(R.ptr_at(me, 'Mesh', 'poly_offset_indices'))
    lay = R.layers(me, 'ldata')
    if CORNER_VERT not in lay or offs is None:
        raise ExtractError('%s: no face topology (%r / poly_offset_indices)' % (obname, CORNER_VERT))
    t, d = lay[CORNER_VERT]
    if t != CD_PROP_INT32 or d is None:
        raise ExtractError('%s: %r layer type %r' % (obname, CORNER_VERT, t))
    po = R.B.rd(offs, '%di' % (npoly + 1))
    cv = R.B.rd(d, '%di' % nloop)
    tris = []
    for i in range(npoly):
        c = cv[po[i]:po[i + 1]]
        for k in range(1, len(c) - 1):
            tris.append([c[0], c[k], c[k + 1]])
    return dict(verts=[list(p) for p in v], tris=tris)


def sequencer(R):
    sc = next((b['data'] for b in R.B.blocks if b['code'] == b'SC\0\0'), None)
    if sc is None:
        raise ExtractError('no scene block')
    keys, act_name = {}, None
    adt = R.data(R.ptr_at(sc, 'Scene', 'adt'))
    if adt is not None:
        act = R.data(R.B.ptr(adt + R.f('AnimData', 'action')['off']))
        if act is not None:
            act_name = R.name(act)
            rp = R.f('FCurve', 'rna_path')
            for fc in R.listbase(act, 'bAction', 'curves', 'FCurve'):
                p = R.data(R.B.ptr(fc + rp['off']))
                path = R.B.cstr(p) if p is not None else ''
                if path.startswith('sequence_editor.sequences_all["') and path.endswith('"].volume'):
                    n = R.B.rd(fc + R.f('FCurve', 'totvert')['off'], 'I')[0]
                    bz = R.data(R.B.ptr(fc + R.f('FCurve', 'bezt')['off']))
                    bsz = R.B.tlen[R.B.types.index('BezTriple')]
                    vec = R.f('BezTriple', 'vec')['off']
                    k = [list(R.B.rd(bz + i * bsz + vec + 12, 'ff')) for i in range(n)] if bz is not None else []
                    keys[path[len('sequence_editor.sequences_all["'):-len('"].volume')]] = k
    strips = []
    ed = R.data(R.ptr_at(sc, 'Scene', 'ed'))
    if ed is not None:
        stack = list(R.listbase(ed, 'Editing', 'seqbase', 'Sequence'))
        while stack:
            s = stack.pop(0)
            g = lambda n, fmt: R.scalar(s, 'Sequence', n, fmt)  # noqa: E731
            nm = R.B.cstr(s + R.f('Sequence', 'name')['off'])[2:]
            start, so, eo, ln = g('start', 'f'), g('startofs', 'f'), g('endofs', 'f'), g('len', 'i')
            strips.append(dict(name=nm, type=g('type', 'i'), channel=g('machine', 'i'), start=start,
                               startofs=so, endofs=eo, len=ln, final_start=start + so,
                               final_end=start + ln - eo, volume=g('volume', 'f'),
                               volume_keys=keys.get(nm, []), volume_animated=nm in keys))
            stack.extend(R.listbase(s, 'Sequence', 'seqbase', 'Sequence'))
    orphan = sorted(set(keys) - {s['name'] for s in strips})
    if orphan:
        raise ExtractError('volume F-curves for strips not in the sequencer: %r' % orphan)
    strips.sort(key=lambda s: (s['channel'], s['final_start'], s['name']))
    return dict(strips=strips, scene_action=act_name)


def scene_info(R):
    sc = next(b['data'] for b in R.B.blocks if b['code'] == b'SC\0\0')
    r = sc + R.f('Scene', 'r')['off']
    eng = R.B.cstr(r + R.f('RenderData', 'engine')['off'])
    use_nodes = R.B.b[sc + R.f('Scene', 'use_nodes')['off']]
    return dict(engine=eng, use_nodes=bool(use_nodes),
                frame_start=R.B.rd(r + R.f('RenderData', 'sfra')['off'], 'i')[0],
                frame_end=R.B.rd(r + R.f('RenderData', 'efra')['off'], 'i')[0],
                frame_current=R.B.rd(r + R.f('RenderData', 'cfra')['off'], 'i')[0],
                fps=R.B.rd(r + R.f('RenderData', 'frs_sec')['off'], 'h')[0],
                # dump_build.py writes scene.cycles only for CYCLES and scene.compositor_nodes only
                # with use_nodes: declare which, so a fill row can tell absent from missed.
                cycles_written=eng == 'CYCLES', compositor_written=bool(use_nodes),
                sequencer_present=R.data(R.ptr_at(sc, 'Scene', 'ed')) is not None,
                sound_datablocks=sum(1 for b in R.B.blocks if b['code'] == b'SO\0\0'))


def extract(path, scratch_dir, surface_names=()):
    R = Reader(open_blend(path, scratch_dir))
    objs = objects(R)
    out = dict(source=os.path.abspath(path), objects=objs, meshes=meshes(R, objs),
               surfaces={n: surface(R, n) for n in surface_names},
               sequencer=sequencer(R), scene=scene_info(R))
    return out


def dependency_census(path, scratch_dir, scripts):
    """Every file the v6 .blend can pull in at load (linked libraries, images, fonts; packed or external),
    read from its own SDNA, plus the scripts that read it. Census for the claim gate (G5) and the dump log."""
    import hashlib
    R = Reader(open_blend(path, scratch_dir))
    B = R.B

    def ids(code, st, field):
        out = []
        for b in B.blocks:
            if b['code'] == code:
                at = b['data']
                pf = R.data(B.ptr(at + R.f(st, 'packedfile')['off'])) if st != 'Library' else None
                out.append(dict(name=R.name(at), path=B.cstr(at + R.f(st, field)['off']), packed=pf is not None))
        return out

    def digest(p):
        h = hashlib.sha256()
        with open(p, 'rb') as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b''):
                h.update(chunk)
        return h.hexdigest()
    libs = ids(b'LI\0\0', 'Library', 'filepath')
    files = [dict(kind='blend', path=os.path.abspath(path), sha256=digest(path), bytes=os.path.getsize(path))]
    files += [dict(kind='image', **d) for d in ids(b'IM\0\0', 'Image', 'name')]
    files += [dict(kind='font', **d) for d in ids(b'VF\0\0', 'VFont', 'name')]
    return check_census(dict(libraries=libs, files=files,
                             scripts=[dict(path=os.path.abspath(q), sha256=digest(q)) for q in scripts]))


def check_census(d):
    """Shape of a dependency census: libraries/files/scripts lists; files[0] is the hashed .blend itself;
    at least one script. A malformed census is a named error, never written."""
    if not isinstance(d, dict):
        raise ExtractError('census: not an object')
    for k in ('libraries', 'files', 'scripts'):
        if k not in d:
            raise ExtractError('census: missing %r' % k)
        if not isinstance(d[k], list) or not all(isinstance(e, dict) for e in d[k]):
            raise ExtractError('census: %r must be a list of records' % k)
    f0 = d['files'][0] if d['files'] else {}
    if f0.get('kind') != 'blend' or len(str(f0.get('sha256', ''))) != 64:
        raise ExtractError('census: files[0] must be the hashed .blend')
    if not d['scripts'] or any(len(str(e.get('sha256', ''))) != 64 for e in d['scripts']):
        raise ExtractError('census: scripts must list at least one hashed script')
    return d


# ---------------- pure helpers used by the spec fill ----------------

def _finite(seq, label):
    for x in seq:
        if not isinstance(x, (int, float)) or not math.isfinite(x):
            raise ExtractError('%s: non-finite value %r' % (label, x))


def col_lengths(mw):
    """Length of each basis column of a 4x4 row-major world matrix (world scale per local axis)."""
    if len(mw) != 4 or any(len(r) != 4 for r in mw):
        raise ExtractError('world matrix must be 4x4')
    for r in mw:
        _finite(r, 'world matrix')
    return [math.sqrt(sum(mw[i][k] ** 2 for i in range(3))) for k in range(3)]


def rod_diameter(local_dims, mw, rel_tol=0.02):
    """Diameter of a round rod: the two smaller WORLD extents (local extent x column length) must agree
    within rel_tol, else it is not a round rod seen on its own axis and the fill refuses by name."""
    if local_dims is None or len(local_dims) != 3:
        raise ExtractError('rod dims missing')
    _finite(local_dims, 'rod dims')
    w = sorted(local_dims[k] * c for k, c in enumerate(col_lengths(mw)))
    if w[0] <= 0:
        raise ExtractError('rod has a zero world extent %r' % w)
    if abs(w[1] - w[0]) > rel_tol * w[1]:
        raise ExtractError('rod cross-section not round: %r' % w[:2])
    if w[2] < w[1] * 1.5:
        raise ExtractError('rod long axis not clear: %r' % w)
    return (w[0] + w[1]) / 2.0


def _xf(mw, p):
    return [sum(mw[i][k] * p[k] for k in range(3)) + mw[i][3] for i in range(3)]


def surface_z(surf, mw, x, y):
    """Highest world z where a vertical line at (x, y) meets the surface's triangles (top surface under a
    point). None if the line misses the mesh: the caller must treat that as a named miss, never 0."""
    _finite((x, y), 'query point')
    col_lengths(mw)
    if not isinstance(surf, dict) or 'verts' not in surf or 'tris' not in surf:
        raise ExtractError('surface needs verts and tris')
    verts, tris = surf['verts'], surf['tris']
    if not isinstance(verts, list) or not isinstance(tris, list) or not verts or not tris:
        raise ExtractError('surface verts/tris must be non-empty lists')
    for p in verts:
        if not isinstance(p, (list, tuple)) or len(p) != 3:
            raise ExtractError('surface vertex %r is not xyz' % (p,))
        _finite(p, 'surface vertex')
    for t in tris:
        if (not isinstance(t, (list, tuple)) or len(t) != 3
                or not all(isinstance(i, int) and not isinstance(i, bool) and 0 <= i < len(verts) for i in t)):
            raise ExtractError('surface triangle %r is not 3 vertex indices in range' % (t,))
    V = [_xf(mw, p) for p in verts]
    best = None
    for a, b, c in tris:
        A, Bp, C = V[a], V[b], V[c]
        d = (Bp[1] - C[1]) * (A[0] - C[0]) + (C[0] - Bp[0]) * (A[1] - C[1])
        if abs(d) < 1e-15:
            continue
        l1 = ((Bp[1] - C[1]) * (x - C[0]) + (C[0] - Bp[0]) * (y - C[1])) / d
        l2 = ((C[1] - A[1]) * (x - C[0]) + (A[0] - C[0]) * (y - C[1])) / d
        l3 = 1.0 - l1 - l2
        if min(l1, l2, l3) < -1e-9:
            continue
        z = l1 * A[2] + l2 * Bp[2] + l3 * C[2]
        best = z if best is None else max(best, z)
    return best


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    if argv[0] == '--census':
        src, out = argv[1], argv[2]
        res = dependency_census(src, os.path.join(os.path.dirname(os.path.abspath(out)), 'scratch'), argv[3:])
        with open(out + '.part', 'w') as fh:
            json.dump(res, fh, indent=1)
        os.replace(out + '.part', out)
        print('CENSUS OK libraries=%d files=%d scripts=%d' % (len(res['libraries']), len(res['files']), len(res['scripts'])))
        return
    src, out = argv[0], argv[1]
    surf = []
    if '--surface' in argv:
        surf = argv[argv.index('--surface') + 1:]
    res = extract(src, os.path.join(os.path.dirname(os.path.abspath(out)), 'scratch'), surf)
    tmp = out + '.part'
    with open(tmp, 'w') as fh:
        json.dump(res, fh)
    os.replace(tmp, out)
    print('SDNA OK objects=%d meshes=%d strips=%d surfaces=%s' % (
        len(res['objects']), len(res['meshes']), len(res['sequencer']['strips']), sorted(res['surfaces'])))


if __name__ == '__main__':
    main(sys.argv[1:])
