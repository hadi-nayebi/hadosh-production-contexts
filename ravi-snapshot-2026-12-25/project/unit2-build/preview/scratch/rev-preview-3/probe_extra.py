import os, struct, sys, zlib
P_DIR = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/preview')
sys.path.insert(0, P_DIR); import preview as P
b = open(os.path.join(P_DIR, 'tests/smpte-1280x720-rgba.png'), 'rb').read()
def chunks(b):
    i, out = 8, []
    while i < len(b):
        ln, = struct.unpack('>I', b[i:i+4]); out.append((b[i+4:i+8], b[i+8:i+8+ln])); i += 12 + ln
    return out
def build(cs):
    return P.PNG_SIG + b''.join(struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff) for t, d in cs)
cs = chunks(b)
ihdr = cs[0]; rest = cs[1:]
first_idat = next(k for k, (t, _) in enumerate(cs) if t == b'IDAT')
cases = {
 'control (rebuilt, must pass)': build(cs),
 'C3 type "a1b{" non-letter, CRC valid': build(cs[:1] + [(b'a1b{', b'x')] + cs[1:]),
 'H0 tEXt before IHDR': build([(b'tEXt', b'k\x00v')] + cs),
 'H0 IHDR length 14': build([(b'IHDR', ihdr[1] + b'\x00')] + rest),
 'O4 two PLTE before IDAT': build(cs[:first_idat] + [(b'PLTE', b'\x00' * 3), (b'PLTE', b'\x00' * 3)] + cs[first_idat:]),
 'one PLTE before IDAT (spec-legal, allowed)': build(cs[:first_idat] + [(b'PLTE', b'\x00' * 3)] + cs[first_idat:]),
}
for k, v in cases.items():
    print('%-45s %s' % (k, P.png_check_bytes(v)))
