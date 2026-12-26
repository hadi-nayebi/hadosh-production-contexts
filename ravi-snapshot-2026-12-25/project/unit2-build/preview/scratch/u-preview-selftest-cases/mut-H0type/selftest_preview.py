"""Self-test for preview.py + stutter_scan.py (plain Python, seconds). Exit 1 on any failure."""
import json, os, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import preview as P, stutter_scan as S

fails = []
REAL = open(os.path.join(HERE, 'tests', 'smpte-1280x720-rgba.png'), 'rb').read()  # real ffmpeg 1280x720 RGBA8 PNG (= render preset)
RGB = open(os.path.join(HERE, 'tests', 'smpte-1280x720.png'), 'rb').read()        # same picture, real ffmpeg RGB8 (wrong format)
U1 = os.path.join(HERE, '..', '..', 'unit1-final', 'render-gen')
def ok(c, msg):
    print(('PASS ' if c else 'FAIL ') + msg)
    if not c: fails.append(msg)

# 1. Enumeration: every n in 1..3000 -> permutation, odd-first, resumable from any done prefix.
bad = 0
for n in range(1, 3001):
    o = P.order(n)
    try: P.validate_order(o, n)
    except ValueError: bad += 1; continue
    for cut in {0, 1, len(o) // 2, len(o) - 1, len(o)}:
        if P.remaining(n, o[:cut]) != o[cut:]: bad += 1; break
ok(bad == 0, 'order(n) permutation, odd-first, resumable for n=1..3000 (%d bad)' % bad)
ok(P.pass_frames(1356, 'A')[:3] == [1, 3, 5] and len(P.pass_frames(1356, 'A')) == 678, 'U1 n=1356 pass A = 678 odd frames')
ok(len(P.pass_frames(2748, 'B')) == 1374, 'U2 n=2748 pass B = 1374 even frames')

# 2. Known-bads refused.
def refused(fn):
    try: fn(); return False
    except ValueError: return True
ok(refused(lambda: P.validate_order([1, 3, 2], 4)), 'known-bad: missing frame refused')
ok(refused(lambda: P.validate_order([1, 3, 3, 2, 4], 4)), 'known-bad: duplicate frame refused')
ok(refused(lambda: P.validate_order([1, 2, 3, 4], 4)), 'known-bad: even pass before odd pass complete refused')
ok(refused(lambda: P.remaining(10, [11])), 'known-bad: done frame outside range refused')

# 3. Preview assembler refuses a missing odd frame / placeholder; accepts a complete pass A.
with tempfile.TemporaryDirectory() as t:
    fr = os.path.join(t, 'fr'); os.makedirs(fr)
    for f in range(1, 11, 2):
        open(os.path.join(fr, P.PATTERN % f), 'wb').write(REAL)
    open(os.path.join(fr, P.PATTERN % 7), 'wb').write(b'')  # 0-byte placeholder (killed render)
    r, miss = P.preview_ready(fr, 10)
    ok((not r) and miss == [7], 'known-bad: 0-byte placeholder odd frame -> preview refused (%s)' % miss)
    ok(refused(lambda: P.preview_args(fr, 10, 'a.wav', 'o.mp4', os.path.join(t, 'w'))), 'known-bad: preview_args refuses')
    open(os.path.join(fr, P.PATTERN % 7), 'wb').write(REAL)
    a = P.preview_args(fr, 10, 'a.wav', 'o.mp4', os.path.join(t, 'w'))
    links = sorted(os.listdir(os.path.join(t, 'w')))
    ok(links == ['p_%05d.png' % k for k in range(1, 6)] and os.readlink(os.path.join(t, 'w', 'p_00004.png')).endswith('f_0007.png'),
       'complete pass A -> 5 links in order, p_00004 -> f_0007')
    ok(a[a.index('-framerate') + 1] == '15' and 'bt709' in ' '.join(a) and a[a.index('-r') + 1] == '30', 'argv: 15 in, 30 out, BT.709')

# 4. Stutter classifier boundary at limit-1 / limit / limit+1 (strictly greater flags).
rows = [dict(f=1 + 2 * i, cam=v, obj=0, obj_name=None) for i, v in enumerate([0, S.PAN_LIMIT - 1, S.PAN_LIMIT, S.PAN_LIMIT + 1, 0])]
st = S.stretches(rows, 'cam', S.PAN_LIMIT)
ok(len(st) == 1 and st[0]['f0'] == 7, 'classifier: only limit+1 flags (%s)' % st)
ok(S.stretches([dict(f=1, cam=0, obj=0, obj_name=None)], 'cam', S.PAN_LIMIT) == [], 'classifier: 0 px not flagged')

# 5. Synthetic dump: camera at origin looking -Z (identity), one static point, one object jumping 200 px.
with tempfile.TemporaryDirectory() as t:
    F, N = 7, 5
    keys = ['cam', 's1', 's2', 's3', 'mover']
    mw = np.zeros((F, N, 12), np.float32)
    for f in range(F):
        for i in range(N): mw[f, i] = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]
        for i, x in ((1, -0.5), (2, 0.0), (3, 0.5)): mw[f, i, 3] = x; mw[f, i, 11] = -5
        fpx = 35 / 36 * 1280; z = 5.0
        mw[f, 4, 3] = (-300 + (200 * f if f >= 4 else 0)) / fpx * z if f < 4 else (-300 + 200 * (f - 3)) / fpx * z
        mw[f, 4, 11] = -5
    pres = np.ones((F, N), np.uint8); ch = np.full((F, 1), 35, np.float32)
    meta = dict(keys=keys, channels=['camera|lens'], camera_key='cam', frames=[1, F],
                shapes={'mw.f32': [F, N, 12], 'pres.u8': [F, N], 'ch.f32': [F, 1]})
    json.dump(meta, open(os.path.join(t, 'x.json'), 'w')); mw.tofile(os.path.join(t, 'x.mw.f32'))
    pres.tofile(os.path.join(t, 'x.pres.u8')); ch.tofile(os.path.join(t, 'x.ch.f32'))
    rows = S.measure(t, 'x', step=2)
    mx = max(r['obj'] for r in rows); cam = max(r['cam'] for r in rows)
    ok(abs(mx - 400) < 1 and cam < 1e-3, 'synthetic: 200 px/frame jump measured 400 px per preview image, static camera 0 (%.1f, %.3f)' % (mx, cam))
    st = S.stretches(rows, 'obj', 100)
    ok(len(st) == 1 and st[0]['who'] == 'mover', 'known-bad: 200 px/frame jump flagged as stutter (%s)' % st)

# 6. PNG validity (U-PREVIEW-MODE-2): reference passes, every damage class fails.
import struct, zlib, shutil
ok(P.png_check_bytes(REAL) == (True, 'ok'), 'reference: real 1280x720 PNG done')
# 6a. enumeration: EVERY truncation length 0..len-1 of the real PNG is not done
tr = [L for L in range(len(REAL)) if P.png_check_bytes(REAL[:L])[0]]
ok(tr == [], 'enumeration: all %d truncation lengths of real PNG judged not done (%d passed)' % (len(REAL), len(tr)))
ok(len(REAL[:3508]) > 1024 and not P.png_check_bytes(REAL[:3508])[0], 'known-bad: reviewer case, truncated >1 kB (3508 B) not done')
# 6b. enumeration: every single-byte flip anywhere after the signature is caught (CRC/length/type/IHDR)
flips = 0
for i in range(8, len(REAL)):
    bb = bytearray(REAL); bb[i] ^= 0x01
    if P.png_check_bytes(bytes(bb))[0]: flips += 1
ok(flips == 0, 'enumeration: every single-byte flip after signature judged not done (%d passed)' % flips)
bb = bytearray(REAL); bb[0] ^= 1
ok(not P.png_check_bytes(bytes(bb))[0], 'known-bad: bad signature')
# 6c. wrong size with valid CRC; missing IEND; data after IEND
def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
ihdr_end = 8 + 12 + 13
d = bytearray(REAL[16:29]); d[0:8] = struct.pack('>II', 1920, 1080)
wrong = REAL[:8] + chunk(b'IHDR', bytes(d)) + REAL[ihdr_end:]
ok(P.png_check_bytes(wrong)[1].startswith('size 1920x1080'), 'known-bad: wrong IHDR size with valid CRC')
ok(P.png_check_bytes(REAL[:-12])[1] == 'no IEND', 'known-bad: IEND chunk removed (clean chunk boundary)')
ok(not P.png_check_bytes(REAL + b'\0' * 2000)[0], 'known-bad: trailing bytes after IEND')
ok(not P.png_check_bytes(b'')[0], 'known-bad: 0-byte')
# 6d. resume: damaged frame -> not done, quarantined (recoverable), listed in remaining; reuse copies first
with tempfile.TemporaryDirectory() as t:
    for f in range(1, 9): open(os.path.join(t, P.PATTERN % f), 'wb').write(REAL)
    open(os.path.join(t, P.PATTERN % 3), 'wb').write(REAL[:3508])       # truncated mid-write
    bb = bytearray(REAL); bb[200] ^= 0xff; open(os.path.join(t, P.PATTERN % 6), 'wb').write(bytes(bb))  # bad CRC
    ok(P.preview_ready(t, 8) == (False, [3]), 'known-bad: truncated odd frame -> preview refused')
    ok(P.remaining(8, P.done_frames(t, 8)) == [3, 6], 'resume: damaged frames 3, 6 listed for re-render')
    moved = P.quarantine(t, 8)
    ok(moved == [3, 6] and not os.path.exists(os.path.join(t, P.PATTERN % 3)) and len(os.listdir(os.path.join(t, '_damaged'))) == 2,
       'quarantine moves damaged to _damaged/ (no-overwrite render then re-renders them)')
    # reuse: 3 <- 1 (identical), 5 <- 4 (odd dst, even src: src promoted into pass A)
    os.remove(os.path.join(t, P.PATTERN % 4)); os.remove(os.path.join(t, P.PATTERN % 5))
    reuse = {3: 1, 5: 4}
    w = P.apply_reuse(t, 8, reuse)
    ok(w == [3] and P.png_check(os.path.join(t, P.PATTERN % 3))[0], 'reuse: dst 3 copied from done src 1 before listing')
    ok(P.remaining(8, P.done_frames(t, 8), reuse) == [4, 6], 'reuse: dst 5 never rendered, even src 4 promoted into pass A, then 6')
ok(refused(lambda: P.remaining(8, [], {3: 3})) and refused(lambda: P.remaining(8, [], {3: 5, 5: 1})), 'known-bad: self or chained reuse refused')
# 6e. property test: reuse ordering for every n 1..300 with a deterministic reuse map
badr = 0
import random; rng = random.Random(7)
for n in range(1, 301):
    reuse = {}
    for d in range(2, n + 1):
        if rng.random() < 0.3 and d - 1 not in reuse: reuse[d] = d - 1
    reuse = {d: s for d, s in reuse.items() if s not in reuse}
    o = P.remaining(n, [], reuse)
    a_end = len([f for f in o if f % 2 == 1]) + len({s for d, s in reuse.items() if d % 2 == 1 and s % 2 == 0})
    need = set(range(1, n + 1)) - set(reuse)
    srcA = {s for d, s in reuse.items() if d % 2 == 1}
    if sorted(o) != sorted(need) or len(o) != len(set(o)) or not srcA <= set(o[:a_end]): badr += 1
ok(badr == 0, 'property: n=1..300 random reuse -> renders exactly non-reused frames once, odd-dst sources in pass A (%d bad)' % badr)

# 7. U-PREVIEW-MODE-3: whole IHDR + chunk order + IDAT stream (every case of scratch/rev-preview-2/probe.py).
def chunks(b):
    i = 8; out = []
    while i < len(b):
        ln, = struct.unpack('>I', b[i:i+4]); out.append((b[i+4:i+8], b[i+8:i+8+ln])); i += 12 + ln
    return out
def build(chs): return P.PNG_SIG + b''.join(chunk(t, d) for t, d in chs)
def must_fail(b, label, why=None):
    r = P.png_check_bytes(b)
    ok((not r[0]) and (why is None or why in r[1]), 'known-bad: %s -> not done (%s)' % (label, r[1]))
def ihdr_cases(src, tag):
    C = chunks(src); ih = C[0][1]
    ok(P.png_check_bytes(src) == (True, 'ok'), '%s control: real RGBA8 frame done' % tag)
    for ct, bd, lab in [(2, 8, 'RGB 8-bit'), (6, 16, 'RGBA 16-bit'), (0, 8, 'grey 8-bit'), (3, 8, 'palette'), (4, 8, 'grey+alpha')]:
        must_fail(build([(b'IHDR', ih[:8] + bytes([bd, ct]) + ih[10:])] + C[1:]), '%s IHDR %s, valid CRC' % (tag, lab), 'IHDR')
    must_fail(build([(b'IHDR', ih[:10] + b'\x01' + ih[11:])] + C[1:]), '%s IHDR compression 1' % tag, 'compression')
    must_fail(build([(b'IHDR', ih[:11] + b'\x01' + ih[12:])] + C[1:]), '%s IHDR filter method 1' % tag, 'filter')
    must_fail(build([(b'IHDR', ih[:12] + b'\x01')] + C[1:]), '%s IHDR interlaced' % tag, 'interlace')
    must_fail(build([C[0], (b'tEXt', b'k\x00' + b'x' * 4000), (b'IEND', b'')]), '%s no IDAT' % tag, 'no IDAT')
    idat = [c for c in C if c[0] == b'IDAT']
    must_fail(build([C[0], (b'IDAT', idat[0][1][:len(idat[0][1]) // 2]), (b'IEND', b'')]), '%s IDAT zlib stream cut, CRC recomputed' % tag)
    must_fail(build([C[0], (b'acTL', struct.pack('>II', 2, 0))] + C[1:]), '%s APNG acTL' % tag, 'APNG')
    must_fail(build([C[0], (b'fcTL', b'\0' * 26)] + C[1:]), '%s APNG fcTL' % tag, 'APNG')
    must_fail(build(C[:-1] + [(b'fdAT', b'\0' * 8), C[-1]]), '%s APNG fdAT' % tag, 'APNG')
    must_fail(src + chunk(b'IDAT', b'x'), '%s IDAT after IEND' % tag, 'after IEND')
    must_fail(build([C[0]] + C[1:-1] + [C[0]] + [C[-1]]), '%s second IHDR mid-file' % tag, 'second IHDR')
    if len(idat) >= 1:
        ii = [k for k, c in enumerate(C) if c[0] == b'IDAT']
        must_fail(build(C[:ii[0] + 1] + [(b'tEXt', b'k\x00v')] + C[ii[0] + 1:]) if len(ii) > 1 else
                  build(C[:ii[0]] + [(b'IDAT', idat[0][1][:10])] + [(b'tEXt', b'k\x00v')] + [(b'IDAT', idat[0][1][10:])] + C[ii[0] + 1:]),
                  '%s IDATs not consecutive' % tag, 'consecutive')
        must_fail(build(C[:ii[0]] + C[ii[0]:ii[-1] + 1] + [(b'PLTE', b'\0\0\0')] + C[ii[-1] + 1:]), '%s PLTE after IDAT' % tag, 'PLTE')
        raw = zlib.decompress(b''.join(c[1] for c in idat))
        bad = bytearray(raw); bad[0] = 9
        must_fail(build([C[0], (b'IDAT', zlib.compress(bytes(bad)))] + [(b'IEND', b'')]), '%s scanline filter byte 9' % tag, 'filter byte')
        must_fail(build([C[0], (b'IDAT', zlib.compress(raw[:-5121]))] + [(b'IEND', b'')]), '%s one scanline short' % tag, 'inflates')
        must_fail(build([C[0], (b'IDAT', zlib.compress(raw + raw[:5121]))] + [(b'IEND', b'')]), '%s one scanline extra' % tag)
        must_fail(build([C[0], (b'IDAT', zlib.compress(raw) + b'junk')] + [(b'IEND', b'')]), '%s bytes after zlib end' % tag)
        ok(P.png_check_bytes(build([C[0], (b'IDAT', zlib.compress(raw))] + [(b'IEND', b'')]))[0],
           '%s must-pass: same pixels re-framed as one IDAT, no ancillaries' % tag)
        ok(P.png_check_bytes(build([C[0], (b'zzZz', b'x')] + C[1:]))[0], '%s must-pass: unknown ANCILLARY chunk ignored' % tag)
        must_fail(build([C[0], (b'ZZZZ', b'x')] + C[1:]), '%s unknown CRITICAL chunk' % tag, 'critical')
    must_fail(C and build(C[:-1] + [(b'IEND', b'x')]), '%s IEND with data' % tag, 'IEND')
ihdr_cases(REAL, 'fixture')
must_fail(RGB, 'real ffmpeg RGB8 1280x720 PNG (wrong output format)', 'color_type')

# 7b. REV-U-PREVIEW-MODE-3 probe_extra.py cases: rules C3/H0/O4, valid CRCs throughout.
C = chunks(REAL); first_idat = next(k for k, (t, _) in enumerate(C) if t == b'IDAT')
ok(P.png_check_bytes(build(C)) == (True, 'ok'), 'probe control: rebuilt chunk-for-chunk frame done')
must_fail(build(C[:1] + [(b'a1b{', b'x')] + C[1:]), 'C3 chunk type "a1b{" non-letter, CRC valid', 'bad chunk type')
must_fail(build([(b'tEXt', b'k\x00v')] + C), 'H0 tEXt before IHDR', 'first chunk not IHDR')
must_fail(build([(b'IHDR', C[0][1] + b'\x00')] + C[1:]), 'H0 IHDR length 14', 'first chunk not IHDR')
must_fail(build(C[:first_idat] + [(b'PLTE', b'\x00' * 3), (b'PLTE', b'\x00' * 3)] + C[first_idat:]),
          'O4 two PLTE before IDAT', 'PLTE repeated')
ok(P.png_check_bytes(build(C[:first_idat] + [(b'PLTE', b'\x00' * 3)] + C[first_idat:]))[0],
   'must-pass: one PLTE before IDAT (spec-legal, allowed)')

# 8. Reuse after every pass (defect 2): sources rendered IN a pass are copied by after_pass, no manual rerun.
def render(folder, frames):
    for f in frames: open(os.path.join(folder, P.PATTERN % f), 'wb').write(REAL)
for label, reuse in [('odd dst <- even src {3: 2}', {3: 2}), ('even dst <- even src {6: 4}', {6: 4}),
                     ('mixed {3: 2, 6: 4, 7: 5, 8: 1}', {3: 2, 6: 4, 7: 5, 8: 1})]:
    with tempfile.TemporaryDirectory() as t:
        n = 8
        st = P.after_pass(t, n, reuse)                              # resume on an empty folder
        todo = P.remaining(n, P.done_frames(t, n), reuse)
        a = [f for f in todo if f % 2 == 1 or f in {s for d, s in reuse.items() if d % 2 == 1}]
        render(t, a)                                                # pass A as listed
        st = P.after_pass(t, n, reuse)                              # after pass A
        ok(st['preview_ready'], 'after pass A + after_pass, preview ready with no manual rerun: %s (missing %s)' % (label, st['preview_missing']))
        render(t, [f for f in todo if f not in a])                  # pass B
        st = P.after_pass(t, n, reuse)
        ok(st['final_ready'] and not set(reuse) & set(todo), 'after pass B + after_pass, final complete, reuse dsts never rendered: %s' % label)
# The reviewer's exact probe: without after_pass the preview is refused (fail-closed), with it ready.
with tempfile.TemporaryDirectory() as t:
    render(t, (1, 5, 7)); open(os.path.join(t, P.PATTERN % 2), 'wb').write(REAL[:5000])
    ok(P.apply_reuse(t, 8, {3: 2}) == [], 'damaged reuse source never copied')
    P.after_pass(t, 8, {3: 2}); rem = P.remaining(8, P.done_frames(t, 8), {3: 2})
    ok(rem == [2, 4, 6, 8], 'reviewer probe: after_pass quarantines 2, lists [2,4,6,8] (%s)' % rem)
    render(t, rem); st = P.after_pass(t, 8, {3: 2})
    ok(st['preview_ready'] and st['final_ready'] and st['copied'] == [3], 'reviewer probe: after_pass copies dst 3 once its src renders')
# CLI 'ready' applies reuse too
import subprocess
with tempfile.TemporaryDirectory() as t:
    render(t, (1, 2, 5, 7)); json.dump({'3': 2}, open(os.path.join(t, 'r.json'), 'w'))
    out = json.loads(subprocess.check_output([sys.executable, os.path.join(HERE, 'preview.py'), 'ready', '8', '--folder', t, '--reuse', os.path.join(t, 'r.json')]))
    ok(out['ready'] and out['copied'] == 1, 'CLI ready runs after_pass: copied 1, preview ready (%s)' % out)

# 6f. live shape: every real Unit 1 GEN frame judged done (opt-in, ~1356 x 1.6 MB CRC)
if '--live' in sys.argv:
    nd = len(P.done_frames(U1, 1356))
    ok(nd == 1356 and P.damaged_frames(U1, 1356) == {}, 'live: Unit 1 render-gen %d/1356 done, 0 damaged' % nd)
    U1B = open(os.path.join(U1, 'f_0001.png'), 'rb').read()
    cuts = sorted({L for i in range(8, len(U1B), 8204) for L in range(max(0, i - 20), min(len(U1B), i + 20))} | set(range(len(U1B) - 2000, len(U1B))))
    ok(not any(P.png_check_bytes(U1B[:L])[0] for L in cuts), 'live: %d truncations of real Unit 1 frame (every chunk edge +-20, last 2000) not done' % len(cuts))
    ihdr_cases(U1B, 'live U1 f_0001')

print('PREVIEW SELFTEST %s %d failures' % ('PASS' if not fails else 'FAIL', len(fails)))
sys.exit(1 if fails else 0)
