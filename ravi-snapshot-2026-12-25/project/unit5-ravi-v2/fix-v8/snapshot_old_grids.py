"""Pure-Python snapshot of the baked grid/dash objects in Direction-05-Ravi-v8.blend (no Blender, streams the file).
Hadi 23:22: keep a position/alpha snapshot of the old grids before deleting them, so the new linked grid asset
and the researched dashes can be verified against it.  For every object whose name starts with
'Origin grid', 'Common grid', 'Dash | ' or 'Landed axis ' it records: parent, rotmode, loc/rot/quat/scale,
parentinv, mesh name, and every F-curve (path, index, keys [frame, value] + interpolation).
Output: old_grids_snapshot.json.gz (v8 itself stays on disk untouched as the full-fidelity source)."""
import subprocess, struct, sys, re, json, gzip, os
SRC = sys.argv[1]; OUT = sys.argv[2]
PREF = ('Origin grid', 'Common grid', 'Dash | ', 'Landed axis ')
def stream():
    p = subprocess.Popen(['zstd', '-dc', SRC], stdout=subprocess.PIPE, bufsize=1 << 20); f = p.stdout
    def rd(n):
        b = f.read(n)
        while len(b) < n:
            c = f.read(n - len(b))
            if not c: break
            b += c
        return b
    hdr = rd(12); assert hdr[7:8] == b'-' and hdr[8:9] == b'v'
    while True:
        bh = rd(24)
        if len(bh) < 24: break
        code = bh[:4].decode('latin1').rstrip('\0'); size = struct.unpack('<I', bh[4:8])[0]
        addr = int.from_bytes(bh[8:16], 'little'); sdna, count = struct.unpack('<II', bh[16:24])
        yield code, addr, sdna, count, rd if False else None, size, rd
        if code == 'ENDB': break
    p.wait()
PTR = 8
def ptr(b, o): return int.from_bytes(b[o:o + 8], 'little')
dna = None
for code, addr, sdna, count, _, size, rd in stream():
    if code == 'DNA1': dna = rd(size)
    else:
        left = size
        while left > 0: left -= len(rd(min(left, 1 << 20)))
# ---- DNA
o = 4
def u32():
    global o; v = struct.unpack('<I', dna[o:o + 4])[0]; o += 4; return v
def strs(n):
    global o; out = []
    for _ in range(n):
        e = dna.index(b'\0', o); out.append(dna[o:e].decode()); o = e + 1
    o = (o + 3) & ~3; return out
o += 4; names = strs(u32()); o += 4; types = strs(u32()); o += 4
tlens = [struct.unpack('<H', dna[o + 2 * i:o + 2 * i + 2])[0] for i in range(len(types))]; o += 2 * len(types); o = (o + 3) & ~3
o += 4; n = u32(); structs = []
for _ in range(n):
    ti, fc = struct.unpack('<HH', dna[o:o + 4]); o += 4; fl = []
    for _ in range(fc):
        ft, fn = struct.unpack('<HH', dna[o:o + 4]); o += 4; fl.append((types[ft], names[fn]))
    structs.append((types[ti], fl))
SIDX = {s[0]: i for i, s in enumerate(structs)}
def fsize(t, nm):
    m = re.findall(r'\[(\d+)\]', nm); cnt = 1
    for x in m: cnt *= int(x)
    if nm.startswith('*') or nm.startswith('(*'): return PTR * cnt
    return tlens[types.index(t)] * cnt
_OFF = {}
def off(sn):
    if sn not in _OFF:
        d = {}; a = 0
        for t, nm in structs[SIDX[sn]][1]:
            d[re.sub(r'\[.*', '', nm).lstrip('*').replace('(', '').replace(')', '')] = (a, t, nm); a += fsize(t, nm)
        _OFF[sn] = (d, a)
    return _OFF[sn]
def floats(b, o_, k): return list(struct.unpack('<%df' % k, b[o_:o_ + 4 * k]))
IDo = off('ID')[0]['name'][0]
def idname(b): return b[IDo + 2:IDo + 66].split(b'\0')[0].decode('utf8', 'replace')
OBd = off('Object')[0]
print('fields ok', [k for k in ('parent', 'adt', 'loc', 'rot', 'quat', 'scale', 'parentinv', 'rotmode', 'data') if k in OBd])
SCALE = 'scale' if 'scale' in OBd else 'size'
ADd = off('AnimData')[0]; ACd = off('bAction')[0]; FCd = off('FCurve')[0]; BZd, BZsz = off('BezTriple')
IDNAME_OFF = IDo
def sparsify(keys):
    if len(keys) < 3: return keys
    out = [keys[0]]
    for i in range(1, len(keys) - 1):
        x0, y0, _ = out[-1]; x1, y1, i1 = keys[i]; x2, y2, _ = keys[i + 1]
        lin = y0 + (y2 - y0) * (x1 - x0) / (x2 - x0) if x2 != x0 else y1
        if abs(lin - y1) > 1e-6 or i1 != 1 or out[-1][2] != 1: out.append(keys[i])
    out.append(keys[-1]); return out
def action_curves_from(g):
    blocks = {a: (s, c, b) for a, s, c, b in g[3]}
    first = ptr(g[1], ACd['curves'][0])
    out = []; seen = 0
    while first and seen < 10000:
        seen += 1
        s, c, b = blocks[first]
        path_p = ptr(b, FCd['rna_path'][0]); path = blocks[path_p][2].split(b'\0')[0].decode() if path_p in blocks else None
        idx = struct.unpack('<i', b[FCd['array_index'][0]:FCd['array_index'][0] + 4])[0]
        tot = struct.unpack('<I', b[FCd['totvert'][0]:FCd['totvert'][0] + 4])[0]
        bz = blocks.get(ptr(b, FCd['bezt'][0]))
        keys = []
        if bz:
            vo = BZd['vec'][0]; io = BZd['ipo'][0]
            for i in range(tot):
                base = i * BZsz
                x, y = struct.unpack('<ff', bz[2][base + vo + 12:base + vo + 20])
                keys.append([round(x, 3), round(y, 7), bz[2][base + io]])
        out.append({'path': path, 'index': idx, 'nkeys_orig': tot, 'keys': sparsify(keys)})
        first = ptr(b, FCd['next'][0])
    return out
OUTF = gzip.open(OUT, 'wt')
OUTF.write(json.dumps({'type': 'header', 'source': os.path.basename(SRC), 'prefixes': PREF,
    'note': 'JSON lines. object.action = action addr; action lines carry fcurves with sparsified keys [frame, value, ipo] (ipo 0 const 1 linear 2 bezier; linear-redundant keys dropped at 1e-6); nkeys_orig = stored key count. v8 .blend stays on disk as the full-fidelity source.'}) + '\n')
addr_name = {}; obj_recs = []; counts = {}; nact = 0
def finish(g):
    global nact
    if g is None: return
    if g[0] == 'AC':
        OUTF.write(json.dumps({'type': 'action', 'addr': g[2], 'name': idname(g[1]), 'fcurves': action_curves_from(g)}) + '\n'); nact += 1
    else:
        b = g[1]; nm = idname(b); addr_name[g[2]] = nm
        if not nm.startswith(PREF): return
        blocks = {a_: bb for a_, s_, c_, bb in g[3]}
        adt = blocks.get(ptr(b, OBd['adt'][0]))
        obj_recs.append({'type': 'object', 'name': nm, 'parent_addr': ptr(b, OBd['parent'][0]),
           'rotmode': struct.unpack('<h', b[OBd['rotmode'][0]:OBd['rotmode'][0] + 2])[0],
           'loc': floats(b, OBd['loc'][0], 3), 'rot': floats(b, OBd['rot'][0], 3), 'quat': floats(b, OBd['quat'][0], 4),
           'scale': floats(b, OBd[SCALE][0], 3), 'parentinv': floats(b, OBd['parentinv'][0], 16),
           'action': ptr(adt, ADd['action'][0]) if adt else None})
        k = 'Landed axis' if nm.startswith('Landed') else nm.split(' |')[0]; counts[k] = counts.get(k, 0) + 1
cur = None
for code, addr, sdna, count, _, size, rd in stream():
    body = rd(size)
    if code == 'DATA':
        if cur is not None: cur[3].append((addr, sdna, count, body))
        continue
    finish(cur); cur = None
    if code == 'OB': cur = ['OB', body, addr, []]
    elif code == 'AC' and idname(body).startswith(PREF): cur = ['AC', body, addr, []]
finish(cur)
for r in obj_recs:
    r['parent'] = addr_name.get(r.pop('parent_addr')); OUTF.write(json.dumps(r) + '\n')
OUTF.write(json.dumps({'type': 'counts', 'objects': counts, 'actions': nact}) + '\n'); OUTF.close()
print('SNAPSHOT', counts, 'actions', nact, 'bytes', os.path.getsize(OUT))
