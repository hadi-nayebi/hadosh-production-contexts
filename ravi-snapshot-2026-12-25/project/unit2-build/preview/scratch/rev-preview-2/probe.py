"""REV-U-PREVIEW-MODE-2 reviewer probe (Dec 25 2026). Plain Python; each case states expected verdict."""
import os, sys, struct, zlib, tempfile, shutil, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import preview as P

U1 = os.path.join(HERE, '..', '..', '..', '..', 'unit1-final', 'render-gen')
REAL = open(os.path.join(U1, 'f_0001.png'), 'rb').read()

def chunks(b):
    i = 8; out = []
    while i < len(b):
        ln, = struct.unpack('>I', b[i:i+4]); t = b[i+4:i+8]; d = b[i+8:i+8+ln]
        out.append((t, d)); i += 12 + ln
    return out

def build(chs):
    o = P.PNG_SIG
    for t, d in chs:
        o += struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return o

C = chunks(REAL)
ihdr = C[0][1]
results = []
def case(name, b, expect_done):
    ok, why = P.png_check_bytes(b)
    good = (ok == expect_done)
    results.append((name, ok, why, 'OK' if good else 'MISS'))

case('control: real U1 frame', REAL, True)
# colour type / bit depth changed, CRC recomputed (a frame from a wrong render preset / format)
for ct, bd, lab in [(2, 8, 'RGB 8-bit'), (6, 16, 'RGBA 16-bit'), (0, 8, 'grey 8-bit'), (3, 8, 'palette')]:
    h = ihdr[:8] + bytes([bd, ct]) + ihdr[10:]
    case('IHDR colour %s (valid CRC) vs U1 RGBA8' % lab, build([(b'IHDR', h)] + C[1:]), False)
# interlace flag
case('IHDR interlaced (valid CRC)', build([(b'IHDR', ihdr[:12] + b'\x01')] + C[1:]), False)
# no IDAT at all: IHDR + padding text + IEND
case('no IDAT (IHDR+tEXt pad+IEND)', build([C[0], (b'tEXt', b'k\x00' + b'x' * 4000), (b'IEND', b'')]), False)
# IDAT data truncated but chunk re-framed with valid CRC (zlib stream incomplete) - not natural, out of claim
idat = [c for c in C if c[0] == b'IDAT']
case('IDAT zlib stream cut, CRC recomputed', build([C[0], (b'IDAT', idat[0][1][:len(idat[0][1]) // 2]), (b'IEND', b'')]), False)
# APNG chunks before IEND
case('APNG acTL before IDAT', build([C[0], (b'acTL', struct.pack('>II', 2, 0))] + C[1:]), False)
# IDAT after IEND (bytes after IEND)
case('IDAT after IEND', REAL + build([(b'IDAT', b'x')])[8:], False)
# duplicate IHDR
case('second IHDR mid-file', build([C[0]] + C[1:-1] + [C[0]] + [C[-1]]), False)
for r in results: print('%-4s done=%-5s %-45s %s' % (r[3], r[1], r[0], r[2]))

# Reuse/ordering probes
print('--- reuse / workflow')
with tempfile.TemporaryDirectory() as t:
    n = 8
    # damaged reuse source: src 2 truncated, dst 3 <- 2
    for f in (1, 5, 7):
        open(os.path.join(t, P.PATTERN % f), 'wb').write(REAL)
    open(os.path.join(t, P.PATTERN % 2), 'wb').write(REAL[:5000])
    wrote = P.apply_reuse(t, n, {3: 2})
    print('damaged src 2 -> dst 3 copied?', wrote, '(expect [])')
    rem = P.remaining(n, P.done_frames(t, n), {3: 2})
    print('remaining with damaged src (no quarantine yet):', rem, ' 2 present?', 2 in rem)
    # simulate run order: CLI quarantines, applies, lists; render renders the list; then 'ready'
    moved = P.quarantine(t, n); P.apply_reuse(t, n, {3: 2})
    rem = P.remaining(n, P.done_frames(t, n), {3: 2}); print('after quarantine remaining:', rem)
    for f in rem:  # pretend render writes every frame in list
        open(os.path.join(t, P.PATTERN % f), 'wb').write(REAL)
    r, miss = P.preview_ready(t, n)
    print('after rendering the list, preview_ready =', r, 'missing', miss, '(odd dst 3 needs a second apply_reuse)')
    P.apply_reuse(t, n, {3: 2}); print('after 2nd apply_reuse ready =', P.preview_ready(t, n)[0])
    print('final complete =', P.done_frames(t, n) == set(range(1, n + 1)))
