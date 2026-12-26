"""Minimal read-only .blend reader (plain Python, no Blender) for U2-INV-FADES-18.
Reads the file-block list and SDNA (Blender file format: header, BHead blocks, DNA1 catalog;
https://developer.blender.org/docs/features/core/blend_file/ and Jeroen Bakker's "The mystery of the blend")
and decodes FCurve keyframes and named IDProperty int arrays. Never writes the .blend.
Usage: python3 blendread.py <uncompressed.blend>  (zstd files: `zstd -dc f.blend > /tmp/x.blend` first)
"""
import struct, re, sys

class Blend:
    def __init__(self, path):
        self.b = open(path, 'rb').read()
        h = self.b[:12]
        assert h[:7] == b'BLENDER', 'not an uncompressed blend (zstd? decompress first)'
        self.ps = 8 if h[7:8] == b'-' else 4
        self.e = '<' if h[8:9] == b'v' else '>'
        self.blocks = []; off = 12; self.byptr = {}
        hs = 16 + self.ps
        while off < len(self.b):
            code = self.b[off:off + 4]
            ln, = struct.unpack(self.e + 'i', self.b[off + 4:off + 8])
            ptr, = struct.unpack(self.e + ('Q' if self.ps == 8 else 'I'), self.b[off + 8:off + 8 + self.ps])
            sdna, cnt = struct.unpack(self.e + 'ii', self.b[off + 8 + self.ps:off + hs])
            blk = dict(code=code, len=ln, ptr=ptr, sdna=sdna, cnt=cnt, data=off + hs)
            self.blocks.append(blk); self.byptr[ptr] = blk
            if code == b'DNA1': self._dna(off + hs)
            if code == b'ENDB': break
            off += hs + ln

    def _dna(self, o):
        b, e = self.b, self.e
        def align(x): return (x + 3) & ~3
        assert b[o:o + 4] == b'SDNA'; o += 4
        def strs(o, tag):
            assert b[o:o + 4] == tag, tag; o += 4
            n, = struct.unpack(e + 'i', b[o:o + 4]); o += 4; out = []
            for _ in range(n):
                j = b.index(b'\0', o); out.append(b[o:j].decode()); o = j + 1
            return out, align(o)
        self.names, o = strs(o, b'NAME')
        self.types, o = strs(o, b'TYPE')
        assert b[o:o + 4] == b'TLEN'; o += 4
        nt = len(self.types)
        self.tlen = list(struct.unpack(e + '%dh' % nt, b[o:o + 2 * nt])); o = align(o + 2 * nt)
        assert b[o:o + 4] == b'STRC'; o += 4
        ns, = struct.unpack(e + 'i', b[o:o + 4]); o += 4
        self.structs = []; self.sidx = {}
        for i in range(ns):
            t, nf = struct.unpack(e + 'hh', b[o:o + 4]); o += 4
            fields = []; off = 0
            for _ in range(nf):
                ft, fn = struct.unpack(e + 'hh', b[o:o + 4]); o += 4
                name = self.names[fn]
                dims = [int(x) for x in re.findall(r'\[(\d+)\]', name)]
                n = 1
                for d in dims: n *= d
                isptr = name.startswith('*') or name.startswith('(*')
                size = (self.ps if isptr else self.tlen[ft]) * n
                base = re.sub(r'\[.*', '', name).lstrip('*').replace('(', '').replace(')', '')
                fields.append(dict(type=self.types[ft], name=name, base=base, off=off, size=size, ptr=isptr, dims=dims))
                off += size
            self.structs.append((self.types[t], fields)); self.sidx[self.types[t]] = i

    def field(self, sname, fname):
        for f in self.structs[self.sidx[sname]][1]:
            if f['base'] == fname: return f
        raise KeyError((sname, fname))

    def rd(self, at, fmt): return struct.unpack(self.e + fmt, self.b[at:at + struct.calcsize(self.e + fmt)])
    def ptr(self, at): return self.rd(at, 'Q' if self.ps == 8 else 'I')[0]
    def cstr(self, at):
        j = self.b.index(b'\0', at); return self.b[at:j].decode('utf-8', 'replace')

    def of_struct(self, sname):
        i = self.sidx[sname]; sz = self.tlen[self.types.index(sname)]
        for blk in self.blocks:
            if blk['sdna'] == i and blk['code'] not in (b'DNA1',):
                for k in range(blk['cnt']): yield blk['data'] + k * sz

    def fcurves(self):
        """Yield (rna_path, array_index, [(frame, value), ...]) for every FCurve in the file."""
        rp, ai, bz, tv = (self.field('FCurve', n) for n in ('rna_path', 'array_index', 'bezt', 'totvert'))
        bsz = self.tlen[self.types.index('BezTriple')]; vec = self.field('BezTriple', 'vec')
        for at in self.of_struct('FCurve'):
            p = self.ptr(at + rp['off']); path = self.cstr(self.byptr[p]['data']) if p in self.byptr else None
            n = self.rd(at + tv['off'], 'I')[0]; bp = self.ptr(at + bz['off'])
            keys = []
            if bp in self.byptr:
                d0 = self.byptr[bp]['data']
                for k in range(n):
                    x = d0 + k * bsz + vec['off'] + 12  # vec[1] = (frame, value, z)
                    keys.append(self.rd(x, 'ff'))
            yield path, self.rd(at + ai['off'], 'i')[0], keys

    def idprop_int_arrays(self, name):
        """Yield int lists of every IDP_ARRAY (type 5) of ints (subtype 1) named `name`."""
        fn, ft, fst, fd, fl = (self.field('IDProperty', n) for n in ('name', 'type', 'subtype', 'data', 'len'))
        dp = self.field('IDPropertyData', 'pointer')  # IDP_ARRAY length lives in IDProperty.len
        for at in self.of_struct('IDProperty'):
            if self.cstr(at + fn['off']) != name: continue
            t, st = self.b[at + ft['off']], self.b[at + fst['off']]
            if t != 5 or st != 1: continue
            p = self.ptr(at + fd['off'] + dp['off']); n = self.rd(at + fl['off'], 'i')[0]
            if p in self.byptr: yield at, list(self.rd(self.byptr[p]['data'], '%di' % n))

if __name__ == '__main__':
    B = Blend(sys.argv[1])
    for path, idx, keys in B.fcurves():
        if path and 'nodes["Mix"]' in path: print(path, idx, len(keys), keys[:4])
