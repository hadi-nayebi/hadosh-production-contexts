"""KIT-DRAFTFRAMES-PROVENANCE probe: a valid PNG older than the rebuilt blend/manifest
must refuse by name in frame_problems (draft-frames check), and quarantine must move it
so a re-draw can replace it. Honest frames (drawn after prep+bind) pass.
Run from PROJ: python3 work/kit-draftframes-provenance/probe.py"""
import json, os, shutil, struct, sys, tempfile, zlib

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'draft'))
import draft_core as D  # noqa: E402

FAILS = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else '  %r' % (extra,)))
    if not cond:
        FAILS.append(name)

def png(w, h, rgb=(200, 30, 30, 255)):
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    raw = b''.join(b'\x00' + bytes(rgb) * w for _ in range(h))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))

tmp = tempfile.mkdtemp(prefix='draftframes-prov-')
try:
    blend = os.path.join(tmp, 'u9.blend'); open(blend, 'wb').write(b'BLENDER-v2-rebuilt')
    chunk = {'id': 'c01', 'start': 1, 'end': 6}
    fo = os.path.join(tmp, 'u9', 'c01'); os.makedirs(fo)
    D.prep_chunk(fo, 'u9', chunk, blend)
    D.bind_inputs(fo, 'u9', 'c01', blend, D.collect_inputs(type('X', (), {'libraries': []})(), blend))
    DW, DH = D.draft_size()
    for f in D.render_frames(chunk):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH))
    ok('honest chunk: no frame problems', D.frame_problems(fo, chunk) == {}, D.frame_problems(fo, chunk))

    # known-bad: valid PNG from before the rebuild (mtime preserved, e.g. restored from _superseded)
    stale = os.path.join(fo, D.PATTERN % 4)
    old = os.path.getmtime(os.path.join(fo, D.MANIFEST)) - 3600
    os.utime(stale, (old, old))
    p = D.frame_problems(fo, chunk)
    ok('stale-but-valid PNG refused by frame number', list(p) == [4], p)
    ok('refusal names provenance/stale', bool(p) and ('stale' in p[4] or 'provenance' in p[4]), p)

    # quarantine (prep resume path) moves the stale frame so a re-draw replaces it; honest frames stay
    moved = D.quarantine_chunk(fo, chunk, 'u9', D.sha256_file(blend))
    ok('quarantine moves only the stale frame', moved == [4] and not os.path.exists(stale), moved)
    open(stale, 'wb').write(png(DW, DH))  # re-drawn
    ok('re-drawn frame passes', D.frame_problems(fo, chunk) == {}, D.frame_problems(fo, chunk))

    # blend path rebuilt/touched after the frames were drawn (later chunk reuses the path):
    # the manifest binds the blend by SHA, so provenance must not false-stale honest frames
    blend_t = os.path.getmtime(blend)
    man_t = os.path.getmtime(os.path.join(fo, D.MANIFEST))
    os.utime(blend, (man_t + 3600, man_t + 3600))
    ok('blend path newer than frames: honest frames still pass',
       D.frame_problems(fo, chunk) == {}, D.frame_problems(fo, chunk))
    os.utime(blend, (blend_t, blend_t))

    # missing manifest: provenance unjudged -> every frame refused by name, never a silent pass
    os.rename(os.path.join(fo, D.MANIFEST), os.path.join(fo, 'manifest.json.away'))
    p = D.frame_problems(fo, chunk)
    ok('missing manifest: all frames refused by name',
       sorted(p) == D.render_frames(chunk) and all('manifest' in v for v in p.values()), p)
    os.rename(os.path.join(fo, 'manifest.json.away'), os.path.join(fo, D.MANIFEST))

    # malformed manifest shapes refuse by name, no crash
    good = open(os.path.join(fo, D.MANIFEST)).read()
    good_t = os.path.getmtime(os.path.join(fo, D.MANIFEST))
    for bad in ('[]', '"x"', '{"blend": 3}', 'not json'):
        open(os.path.join(fo, D.MANIFEST), 'w').write(bad)
        p = D.frame_problems(fo, chunk)
        ok('malformed manifest %r refused by name' % bad, len(p) == len(D.render_frames(chunk)), p)
    open(os.path.join(fo, D.MANIFEST), 'w').write(good)
    os.utime(os.path.join(fo, D.MANIFEST), (good_t, good_t))  # restored as-was (copy2), not rewritten
    ok('restored manifest passes again', D.frame_problems(fo, chunk) == {}, D.frame_problems(fo, chunk))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print('FAILURES', FAILS if FAILS else 'none')
sys.exit(1 if FAILS else 0)
