"""Pure-Python, read-only dump of every Action's F-curve keys in a .blend (no Blender). Streams the
zstd-compressed file and parses SDNA (method reused from unit5-ravi-v2/fix-v8/snapshot_old_grids.py), but keeps
EVERY key unrounded: frame, value, interpolation, both handle positions and handle types.
Run: python3 read_keys.py SRC.blend OUT.json"""
import subprocess, struct, sys, re, json
SRC, OUT = sys.argv[1], sys.argv[2]
def stream():
    p = subprocess.Popen(['zstd', '-dc', SRC], stdout=subprocess.PIPE, bufsize=1 << 20); f = p.stdout
    def rd(n):
        b = f.read(n)
        while len(b) < n:
            c = f.read(n - len(b))
            if not c: break
            b += c
        return b
    hdr = rd(12); assert hdr[7:8] == b'-' and hdr[8:9] == b'v', hdr
    while True:
        bh = rd(24)
        if len(bh) < 24: break
        code = bh[:4].decode('latin1').rstrip('\0'); size = struct.unpack('<I', bh[4:8])[0]
        addr = int.from_bytes(bh[8:16], 'little'); sdna, count = struct.unpack('<II', bh[16:24])
        yield code, addr, sdna, count, rd(size)
        if code == 'ENDB': break
    p.wait()
blocks = list(stream())
dna = next(b for c, a, s, n, b in blocks if c == 'DNA1')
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
    cnt = 1
    for x in re.findall(r'\[(\d+)\]', nm): cnt *= int(x)
    if nm.startswith('*') or nm.startswith('(*'): return 8 * cnt
    return tlens[types.index(t)] * cnt
def off(sn):
    d = {}; a = 0
    for t, nm in structs[SIDX[sn]][1]:
        d[re.sub(r'\[.*', '', nm).lstrip('*').replace('(', '').replace(')', '')] = a; a += fsize(t, nm)
    return d, a
ptr = lambda b, o_: int.from_bytes(b[o_:o_ + 8], 'little')
IDo = off('ID')[0]['name']
idname = lambda b: b[IDo + 2:IDo + 66].split(b'\0')[0].decode('utf8', 'replace')
ACd = off('bAction')[0]; FCd = off('FCurve')[0]; BZd, BZsz = off('BezTriple'); OBd = off('Object')[0]; ADd = off('AnimData')[0]
bymem = {a: (c, b) for c, a, s, n, b in blocks}
IPO = {0: 'CONSTANT', 1: 'LINEAR', 2: 'BEZIER'}
HT = {0: 'FREE', 1: 'AUTO', 2: 'VECTOR', 3: 'ALIGN', 4: 'AUTO_CLAMPED'}
acts = {}
for c, a, s, n, b in blocks:
    if c != 'AC': continue
    curves = []; fp = ptr(b, ACd['curves']); seen = 0
    while fp and seen < 100000:
        seen += 1
        fb = bymem[fp][1]
        pp = ptr(fb, FCd['rna_path']); path = bymem[pp][1].split(b'\0')[0].decode() if pp in bymem else None
        idx = struct.unpack('<i', fb[FCd['array_index']:FCd['array_index'] + 4])[0]
        tot = struct.unpack('<I', fb[FCd['totvert']:FCd['totvert'] + 4])[0]
        ext = struct.unpack('<h', fb[FCd['extend']:FCd['extend'] + 2])[0] if 'extend' in FCd else None
        bz = bymem.get(ptr(fb, FCd['bezt']))
        keys = []
        if bz:
            bb = bz[1]
            for i in range(tot):
                base = i * BZsz; v = struct.unpack('<9f', bb[base + BZd['vec']:base + BZd['vec'] + 36])
                keys.append(dict(hl=[v[0], v[1]], co=[v[3], v[4]], hr=[v[6], v[7]], ipo=IPO.get(bb[base + BZd['ipo']], bb[base + BZd['ipo']]),
                                 h1=HT.get(bb[base + BZd['h1']]), h2=HT.get(bb[base + BZd['h2']])))
        curves.append(dict(path=path, index=idx, extend=ext, keys=keys))
        fp = ptr(fb, FCd['next'])
    acts[idname(b)] = curves
objs = {}
for c, a, s, n, b in blocks:
    if c != 'OB': continue
    adt = ptr(b, OBd['adt'])
    if adt in bymem:
        act = ptr(bymem[adt][1], ADd['action'])
        if act in bymem: objs[idname(b)] = idname(bymem[act][1])
json.dump(dict(source=SRC, object_action=objs, actions=acts), open(OUT, 'w'))
print('KEYS', len(acts), 'actions', sum(len(v) for v in acts.values()), 'fcurves', len(objs), 'animated objects')
