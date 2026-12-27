"""Pure-Python (no Blender) extract of F-curve keys and selected object/curve data from a .blend.
Reused parser pattern from unit5-ravi-v2/fix-v8/snapshot_old_grids.py (streams zstd .blend, reads SDNA).
Usage: python3 extract_keys.py SRC.blend OUT.json
Writes (default name keys-FIX1-camrig.json; keys-FIX1.json belongs to read_keys.py): actions {name: [ {path,index,keys:[[x,y,ipo,hl_x,hl_y,hr_x,hr_y,easing]]} ]},
        objects {name: {loc,rot,scale,parent,action,data_name,constraints_count}},
        curves  {name: {splines:[{type,points:[[x,y,z,...]], bezier:[[hl,co,hr]]}], path_len, bevel_factor...}}
Read-only: SRC is never written."""
import subprocess, struct, sys, re, json

SRC, OUT = sys.argv[1], sys.argv[2]


def stream():
    p = subprocess.Popen(['zstd', '-dc', SRC], stdout=subprocess.PIPE, bufsize=1 << 20)
    f = p.stdout

    def rd(n):
        b = f.read(n)
        while len(b) < n:
            c = f.read(n - len(b))
            if not c:
                break
            b += c
        return b
    hdr = rd(12)
    assert hdr[:7] == b'BLENDER', hdr
    while True:
        bh = rd(24)
        if len(bh) < 24:
            break
        code = bh[:4].decode('latin1').rstrip('\0')
        size = struct.unpack('<I', bh[4:8])[0]
        addr = int.from_bytes(bh[8:16], 'little')
        sdna, count = struct.unpack('<II', bh[16:24])
        yield code, addr, sdna, count, rd(size)
        if code == 'ENDB':
            break
    p.wait()


blocks = []
dna = None
for code, addr, sdna, count, body in stream():
    if code == 'DNA1':
        dna = body
    blocks.append((code, addr, sdna, count, body))

o = 4


def u32():
    global o
    v = struct.unpack('<I', dna[o:o + 4])[0]; o += 4; return v


def strs(n):
    global o
    out = []
    for _ in range(n):
        e = dna.index(b'\0', o); out.append(dna[o:e].decode()); o = e + 1
    o = (o + 3) & ~3
    return out


o += 4; names = strs(u32()); o += 4; types = strs(u32()); o += 4
tlens = [struct.unpack('<H', dna[o + 2 * i:o + 2 * i + 2])[0] for i in range(len(types))]
o += 2 * len(types); o = (o + 3) & ~3
o += 4; n = u32(); structs = []
for _ in range(n):
    ti, fc = struct.unpack('<HH', dna[o:o + 4]); o += 4; fl = []
    for _ in range(fc):
        ft, fn = struct.unpack('<HH', dna[o:o + 4]); o += 4; fl.append((types[ft], names[fn]))
    structs.append((types[ti], fl))
SIDX = {s[0]: i for i, s in enumerate(structs)}
PTR = 8


def fsize(t, nm):
    cnt = 1
    for x in re.findall(r'\[(\d+)\]', nm):
        cnt *= int(x)
    if nm.startswith('*') or nm.startswith('(*'):
        return PTR * cnt
    return tlens[types.index(t)] * cnt


_OFF = {}


def off(sn):
    if sn not in _OFF:
        d = {}; a = 0
        for t, nm in structs[SIDX[sn]][1]:
            d[re.sub(r'\[.*', '', nm).lstrip('*').replace('(', '').replace(')', '')] = (a, t, nm); a += fsize(t, nm)
        _OFF[sn] = (d, a)
    return _OFF[sn]


def ptr(b, o_): return int.from_bytes(b[o_:o_ + 8], 'little')
def fl(b, o_, k): return list(struct.unpack('<%df' % k, b[o_:o_ + 4 * k]))
def i32(b, o_): return struct.unpack('<i', b[o_:o_ + 4])[0]
def i16(b, o_): return struct.unpack('<h', b[o_:o_ + 2])[0]


BY_ADDR = {a: (c, s, n_, b) for c, a, s, n_, b in blocks}
IDo = off('ID')[0]['name'][0]
def idname(b): return b[IDo + 2:IDo + 66].split(b'\0')[0].decode('utf8', 'replace')


OBd = off('Object')[0]; ADd = off('AnimData')[0]; ACd = off('bAction')[0]
FCd = off('FCurve')[0]; BZd, BZsz = off('BezTriple')
LBd = off('ListBase')[0]
SCALE = 'scale' if 'scale' in OBd else 'size'

# ---- actions
actions = {}
for c, a, s, n_, b in blocks:
    if c != 'AC':
        continue
    nm = idname(b)
    curves = []
    p = ptr(b, ACd['curves'][0]); seen = 0
    while p and seen < 5000:
        seen += 1
        _, _, _, fb = BY_ADDR[p]
        pp = ptr(fb, FCd['rna_path'][0])
        path = BY_ADDR[pp][3].split(b'\0')[0].decode() if pp in BY_ADDR else None
        idx = i32(fb, FCd['array_index'][0])
        tot = struct.unpack('<I', fb[FCd['totvert'][0]:FCd['totvert'][0] + 4])[0]
        extend = i16(fb, FCd['extend'][0]) if 'extend' in FCd else None
        keys = []
        bz = BY_ADDR.get(ptr(fb, FCd['bezt'][0]))
        if bz:
            bb = bz[3]; vo = BZd['vec'][0]; io = BZd['ipo'][0]
            eo = BZd['easing'][0] if 'easing' in BZd else None
            for i in range(tot):
                base = i * BZsz
                v = struct.unpack('<9f', bb[base + vo:base + vo + 36])
                keys.append([v[3], v[4], bb[base + io], v[0], v[1], v[6], v[7],
                             bb[base + eo] if eo is not None else 0])
        curves.append({'path': path, 'index': idx, 'extend': extend, 'keys': keys})
        p = ptr(fb, FCd['next'][0])
    actions[nm] = curves

# ---- objects
addr_name = {}
for c, a, s, n_, b in blocks:
    if c == 'OB':
        addr_name[a] = idname(b)
data_name = {}
for c, a, s, n_, b in blocks:
    if c in ('CU', 'CV', 'ME', 'CA', 'AC'):
        data_name[a] = idname(b)
objects = {}
for c, a, s, n_, b in blocks:
    if c != 'OB':
        continue
    adt_p = ptr(b, OBd['adt'][0]); act = None
    if adt_p in BY_ADDR:
        act = data_name.get(ptr(BY_ADDR[adt_p][3], ADd['action'][0]))
    objects[idname(b)] = {
        'loc': fl(b, OBd['loc'][0], 3), 'rot': fl(b, OBd['rot'][0], 3), 'scale': fl(b, OBd[SCALE][0], 3),
        'rotmode': i16(b, OBd['rotmode'][0]), 'parent': addr_name.get(ptr(b, OBd['parent'][0])),
        'parentinv': fl(b, OBd['parentinv'][0], 16), 'action': act,
        'data': data_name.get(ptr(b, OBd['data'][0])),
        'constraints_first': ptr(b, OBd['constraints'][0] + LBd['first'][0])}

# ---- curves (legacy Curve datablock)
curves_out = {}
CUd = off('Curve')[0]; NUd = off('Nurb')[0]; BPd, BPsz = off('BPoint')
for c, a, s, n_, b in blocks:
    if c != 'CU':
        continue
    nm = idname(b)
    rec = {'splines': []}
    for k in ('bevfac1', 'bevfac2', 'bevfac1_mapping', 'bevfac2_mapping', 'pathlen', 'ext2', 'ext1', 'flag'):
        if k in CUd:
            t = CUd[k][1]
            if t == 'float':
                rec[k] = fl(b, CUd[k][0], 1)[0]
            elif t == 'short':
                rec[k] = i16(b, CUd[k][0])
            elif t == 'char':
                rec[k] = b[CUd[k][0]]
            elif t == 'int':
                rec[k] = i32(b, CUd[k][0])
    p = ptr(b, CUd['nurb'][0] + LBd['first'][0]); seen = 0
    while p and seen < 1000 and p in BY_ADDR:
        seen += 1
        nb = BY_ADDR[p][3]
        typ = i16(nb, NUd['type'][0]); pu = i16(nb, NUd['pntsu'][0])
        sp = {'type': typ, 'pntsu': pu, 'resolu': i16(nb, NUd['resolu'][0]), 'flagu': i16(nb, NUd['flagu'][0])}
        bzp = BY_ADDR.get(ptr(nb, NUd['bezt'][0]))
        if bzp:
            bb = bzp[3]; vo = BZd['vec'][0]
            sp['bezier'] = [list(struct.unpack('<9f', bb[i * BZsz + vo:i * BZsz + vo + 36])) for i in range(pu) if len(bb) >= i * BZsz + vo + 36]
        bpp = BY_ADDR.get(ptr(nb, NUd['bp'][0]))
        if bpp:
            bb = bpp[3]; vo = BPd['vec'][0]
            sp['points'] = [fl(bb, i * BPsz + vo, 4) for i in range(pu) if len(bb) >= i * BPsz + vo + 16]
            if 'radius' in BPd:
                ro = BPd['radius'][0]
                sp['radius'] = [fl(bb, i * BPsz + ro, 1)[0] for i in range(pu) if len(bb) >= i * BPsz + ro + 4]
        rec['splines'].append(sp)
        p = ptr(nb, NUd['next'][0])
    curves_out[nm] = rec

json.dump({'source': SRC, 'actions': actions, 'objects': objects, 'curves': curves_out}, open(OUT, 'w'))
print('EXTRACT OK actions', len(actions), 'objects', len(objects), 'curves', len(curves_out))
