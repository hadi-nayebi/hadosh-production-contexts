"""Minimal read-only .blend reader (plain Python, no Blender) for U2-INV-FADES-18.
Reads the file-block list and SDNA (Blender file format: header, BHead blocks, DNA1 catalog;
https://developer.blender.org/docs/features/core/blend_file/ and Jeroen Bakker's "The mystery of the blend")
and decodes FCurve keyframes and named IDProperty int arrays. Never writes the .blend.
Usage: python3 blendread.py <uncompressed.blend>  (zstd files: `zstd -dc f.blend > /tmp/x.blend` first)

Fail-closed (KIT-SDNA-GEN-BLEND, Dec 26 2026): a truncated or corrupt file raises
BlendError naming the file and the malformed part, never a bare assert and never
silently empty geometry. SDNA sections pad to 4-byte alignment relative to the
DNA1 block's data start, not the file start: u3_props.blend's DNA1 data begins at
file offset 2 mod 4, and absolute alignment overshot the TYPE tag by 2 bytes, so
the reader refused a good library (GEN chunk blends happened to start aligned).
kit/blend_census.py already aligns this way; this reader now matches it.
"""
import struct, re, sys


class BlendError(ValueError):
    """The .blend is truncated or corrupt; the message names the file and part."""


class Blend:
    def __init__(self, path):
        self.path = path
        with open(path, 'rb') as fh:
            self.b = fh.read()
        h = self.b[:12]
        if len(self.b) < 12 or h[:7] != b'BLENDER':
            raise BlendError('%s: not an uncompressed .blend (zstd? decompress first)' % path)
        self.ps = 8 if h[7:8] == b'-' else 4
        self.e = '<' if h[8:9] == b'v' else '>'
        self.blocks = []; off = 12; self.byptr = {}
        hs = 16 + self.ps
        dna = []
        while True:
            if off + hs > len(self.b):
                raise BlendError('%s: truncated at offset %d: no ENDB block' % (path, off))
            code = self.b[off:off + 4]
            ln, = struct.unpack(self.e + 'i', self.b[off + 4:off + 8])
            ptr, = struct.unpack(self.e + ('Q' if self.ps == 8 else 'I'), self.b[off + 8:off + 8 + self.ps])
            sdna, cnt = struct.unpack(self.e + 'ii', self.b[off + 8 + self.ps:off + hs])
            if ln < 0 or cnt < 0 or off + hs + ln > len(self.b):
                raise BlendError('%s: corrupt block %r at offset %d (len %d, count %d, file %d bytes)'
                                 % (path, code, off, ln, cnt, len(self.b)))
            blk = dict(code=code, len=ln, ptr=ptr, sdna=sdna, cnt=cnt, data=off + hs)
            self.blocks.append(blk); self.byptr[ptr] = blk
            if code == b'DNA1':
                dna.append(blk)
            off += hs + ln
            if code == b'ENDB':
                break
        if len(dna) != 1:
            raise BlendError('%s: %d DNA1 blocks, want exactly 1' % (path, len(dna)))
        self._dna(dna[0]['data'], dna[0]['data'] + dna[0]['len'])

    def _dna(self, o, end):
        b, e, path = self.b, self.e, self.path
        base = o

        def align(x):
            # Padding is relative to the DNA1 data start (see module docstring).
            return base + ((x - base + 3) & ~3)

        def need(cond, what):
            if not cond:
                raise BlendError('%s: malformed SDNA (%s)' % (path, what))

        def strs(o, tag):
            need(b[o:o + 4] == tag, 'expected %s tag at DNA offset %d, found %r'
                 % (tag.decode(), o - base, b[o:o + 4]))
            o += 4
            need(o + 4 <= end, tag.decode() + ' count past DNA block end')
            n, = struct.unpack(e + 'i', b[o:o + 4]); o += 4
            need(0 <= n <= 100000, '%s count %d' % (tag.decode(), n))
            out = []
            for _ in range(n):
                j = b.find(b'\0', o, end)
                need(j >= 0, tag.decode() + ' string unterminated in DNA block')
                out.append(b[o:j].decode('utf-8', 'replace')); o = j + 1
            return out, align(o)

        need(b[o:o + 4] == b'SDNA', 'expected SDNA tag, found %r' % b[o:o + 4]); o += 4
        self.names, o = strs(o, b'NAME')
        self.types, o = strs(o, b'TYPE')
        need(b[o:o + 4] == b'TLEN', 'expected TLEN tag at DNA offset %d, found %r' % (o - base, b[o:o + 4]))
        o += 4
        nt = len(self.types)
        need(o + 2 * nt <= end, 'TLEN past DNA block end')
        self.tlen = list(struct.unpack(e + '%dh' % nt, b[o:o + 2 * nt])); o = align(o + 2 * nt)
        need(b[o:o + 4] == b'STRC', 'expected STRC tag at DNA offset %d, found %r' % (o - base, b[o:o + 4]))
        o += 4
        need(o + 4 <= end, 'STRC count past DNA block end')
        ns, = struct.unpack(e + 'i', b[o:o + 4]); o += 4
        need(0 <= ns <= 100000, 'STRC count %d' % ns)
        self.structs = []; self.sidx = {}
        for i in range(ns):
            need(o + 4 <= end, 'STRC entry %d past DNA block end' % i)
            t, nf = struct.unpack(e + 'hh', b[o:o + 4]); o += 4
            need(0 <= t < nt and 0 <= nf <= 10000,
                 'STRC entry %d type %d fields %d' % (i, t, nf))
            fields = []; off = 0
            for _ in range(nf):
                need(o + 4 <= end, 'STRC field past DNA block end')
                ft, fn = struct.unpack(e + 'hh', b[o:o + 4]); o += 4
                need(0 <= ft < nt and 0 <= fn < len(self.names),
                     'STRC field type %d name %d out of range' % (ft, fn))
                name = self.names[fn]
                dims = [int(x) for x in re.findall(r'\[(\d+)\]', name)]
                n = 1
                for d in dims: n *= d
                isptr = name.startswith('*') or name.startswith('(*')
                size = (self.ps if isptr else self.tlen[ft]) * n
                base_name = re.sub(r'\[.*', '', name).lstrip('*').replace('(', '').replace(')', '')
                fields.append(dict(type=self.types[ft], name=name, base=base_name, off=off, size=size, ptr=isptr, dims=dims))
                off += size
            self.structs.append((self.types[t], fields)); self.sidx[self.types[t]] = i

    def field(self, sname, fname):
        for f in self.structs[self.sidx[sname]][1]:
            if f['base'] == fname: return f
        raise KeyError((sname, fname))

    def rd(self, at, fmt):
        n = struct.calcsize(self.e + fmt)
        if at < 0 or at + n > len(self.b):
            raise BlendError('%s: read of %d bytes at offset %d past end of file (%d bytes)'
                             % (self.path, n, at, len(self.b)))
        return struct.unpack(self.e + fmt, self.b[at:at + n])

    def ptr(self, at): return self.rd(at, 'Q' if self.ps == 8 else 'I')[0]

    def cstr(self, at):
        if at < 0 or at >= len(self.b):
            raise BlendError('%s: string read at offset %d past end of file (%d bytes)'
                             % (self.path, at, len(self.b)))
        j = self.b.find(b'\0', at)
        if j < 0:
            raise BlendError('%s: unterminated string at offset %d' % (self.path, at))
        return self.b[at:j].decode('utf-8', 'replace')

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
