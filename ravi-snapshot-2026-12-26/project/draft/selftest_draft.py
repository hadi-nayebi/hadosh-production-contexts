"""Self-test for the draft path (DRAFT-PRESET, H143). Plain Python + ffmpeg; never Blender.
Run: render-slot/cpulock -- nice -n 15 python3 draft/selftest_draft.py
"""
import json, os, shutil, struct, subprocess, sys, tempfile, types, wave, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draft_core as D  # noqa: E402
import render_preset    # noqa: E402

OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, OPS)
import known_bad_shapes as KB  # noqa: E402

RES = []
DW, DH = D.draft_size()   # default draft frame size (512x288 at percent 40)


def ok(name, cond, detail=''):
    RES.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (('  ' + str(detail)) if detail and not cond else ''))


def raises(fn):
    try:
        fn()
    except (SystemExit, RuntimeError, ValueError) as e:
        return str(e)
    return None


# ---------------- fake bpy scene (attributes render_preset.apply/check touch)
class NS(types.SimpleNamespace):
    pass


def fake_scene():
    dof = NS(use_dof=True)
    cam = NS(data=NS(dof=dof))
    return NS(render=NS(engine='BLENDER_EEVEE', resolution_x=1920, resolution_y=1080, resolution_percentage=100,
                        fps=24, use_motion_blur=True, use_persistent_data=False, threads_mode='AUTO', threads=8,
                        filepath='//x', use_overwrite=True, use_placeholder=False, use_file_extension=False),
              cycles=NS(device='GPU', samples=64, use_denoising=True, max_bounces=12, use_adaptive_sampling=True,
                        transparent_max_bounces=8, pixel_filter_type='GAUSSIAN', filter_width=1.0),
              view_settings=NS(view_transform='AgX'), camera=cam)


sys.modules.setdefault('bpy', types.ModuleType('bpy'))
import draft_preset as DP  # noqa: E402


def test_preset(tmp):
    # step default 3 is asserted in __main__ before DEFAULT_STEP is set to 2 for the older step-2 cases
    ok('default draft is 40% / samples 1 (512x288, benchmark DRAFT-BENCH-RES)',
       D.draft_size() == (512, 288) and D._pct(None) == 40 and D._samples(None) == 1,
       (D.draft_size(), D._pct(None), D._samples(None)))
    ok('only overrides are percent 40 and samples 1', D.DRAFT_OVERRIDES == {'percent': 40, 'samples': 1})
    sc = fake_scene()
    folder = DP.apply_draft(sc, 'u9', 'c01', root=tmp)
    r, c = sc.render, sc.cycles
    ok('draft folder draft/<unit>/<chunk>', folder == os.path.join(tmp, 'u9', 'c01') and os.path.isdir(folder))
    ok('output path f_ in chunk folder', r.filepath == os.path.join(folder, 'f_'))
    ok('no overwrite + placeholder + extension', (r.use_overwrite, r.use_placeholder, r.use_file_extension) ==
       (False, True, True))
    ok('percent 40 and samples 1 by default, base resolution unchanged',
       (r.resolution_x, r.resolution_y, r.resolution_percentage, c.samples) == (1280, 720, 40, 1))
    ok('draft look rows clean', D.preset_diff(render_preset.check(sc)) == [], D.preset_diff(render_preset.check(sc)))
    P = render_preset.PRESET
    same = (r.engine == P['engine'] and c.max_bounces == P['max_bounces'] and
            c.use_denoising == P['use_denoising'] and c.pixel_filter_type == P['pixel_filter_type'] and
            abs(c.filter_width - P['filter_width']) < 1e-9 and sc.view_settings.view_transform == P['view_transform']
            and r.fps == P['fps'] and c.transparent_max_bounces == P['transparent_max_bounces'] and r.threads == 2)
    ok('every Cycles look setting except percent/samples equals the final preset', same)
    # each drift from the preset after draft apply must be named
    muts = [('engine', lambda s: setattr(s.render, 'engine', 'BLENDER_EEVEE')),
            ('samples', lambda s: setattr(s.cycles, 'samples', 3)),
            ('resolution', lambda s: setattr(s.render, 'resolution_x', 640)),
            ('percent 100', lambda s: setattr(s.render, 'resolution_percentage', 100)),
            ('percent 25', lambda s: setattr(s.render, 'resolution_percentage', 25)),
            ('fps', lambda s: setattr(s.render, 'fps', 15)),
            ('filter type', lambda s: setattr(s.cycles, 'pixel_filter_type', 'BOX')),
            ('filter width', lambda s: setattr(s.cycles, 'filter_width', 1.0)),
            ('view', lambda s: setattr(s.view_settings, 'view_transform', 'AgX')),
            ('motion blur', lambda s: setattr(s.render, 'use_motion_blur', True)),
            ('denoise', lambda s: setattr(s.cycles, 'use_denoising', True)),
            ('dof', lambda s: setattr(s.camera.data.dof, 'use_dof', True))]
    for name, m in muts:
        s = fake_scene(); DP.apply_draft(s, 'u9', 'c01', root=tmp); m(s)
        ok('preset drift named: ' + name, D.preset_diff(render_preset.check(s)) != [])
    rows = render_preset.check(sc)
    ok('missing preset row named', any('missing' in b for b in D.preset_diff(rows[1:])))
    ok('unknown preset row named', any('unknown' in b for b in D.preset_diff(rows + [('new kit row', True, 1)])))
    ok('malformed row named', any('malformed' in b for b in D.preset_diff(rows + [('x', True)])))
    ok('bool percent refused', D.preset_diff([r if r[0] != 'percent' else ('percent', False, True) for r in rows]) != [])
    ok('float percent refused', D.preset_diff([r if r[0] != 'percent' else ('percent', False, 40.0) for r in rows]) != [])
    # apply_draft refuses when the kit preset itself would differ (simulate kit drift: check() reports a failing row)
    orig = render_preset.check
    sc25 = fake_scene(); DP.apply_draft(sc25, 'u9', 'c01', root=tmp, percent=25)
    ok('percent is a parameter: 25 -> 320x180 and look rows clean at 25',
       sc25.render.resolution_percentage == 25 and D.draft_size(25) == (320, 180) and
       D.preset_diff(render_preset.check(sc25), 25) == [])
    ok('percent 25 scene judged against default 40 is named', D.preset_diff(render_preset.check(sc25)) != [])
    sc50 = fake_scene(); DP.apply_draft(sc50, 'u9', 'c01', root=tmp, percent=50, samples=3)
    ok('explicit old setting percent 50 / samples 3 honoured', (sc50.render.resolution_percentage, sc50.cycles.samples) == (50, 3)
       and D.preset_diff(render_preset.check(sc50), 50, 3) == [])
    for bad in (33, 0, 101, True, 50.0, '50'):
        ok('bad percent %r refused' % (bad,), raises(lambda: D.draft_size(bad)) is not None)
    for bad in (0, 11, True, 3.0, '3'):
        ok('bad step %r refused' % (bad,), raises(lambda: D.render_frames({'start': 1, 'end': 9}, bad)) is not None)
    render_preset.check = lambda s: [('samples', False, 99)] + [x for x in orig(s) if x[0] != 'samples']
    try:
        ok('apply_draft refuses a look that differs from the final', raises(lambda: DP.apply_draft(fake_scene(), 'u9', 'c01', root=tmp)) is not None)
    finally:
        render_preset.check = orig


def u2_table():
    return {'unit': 'u2', 'frames': 2748, 'chunks': [
        {'id': 'c01', 'start': 1, 'end': 900, 'beats': ['B001', 'B002']},
        {'id': 'c02', 'start': 901, 'end': 1800},
        {'id': 'c03', 'start': 1801, 'end': 2748, 'note': 'tail'}]}


def test_chunks():
    t = u2_table()
    ok('valid table passes', D.validate_chunks(t, 2748, 'u2') == [], D.validate_chunks(t, 2748, 'u2'))
    sub = json.loads(json.dumps(t)); sub['chunks'][0]['beats'] = ['B052', 'B052.1', 'B053.1', 'B059.1', 'B035.1']
    ok('real sub-beat ids accepted (B035.1/B052.1/B053.1/B059.1, never renamed)', D.validate_chunks(sub, 2748, 'u2') == [],
       D.validate_chunks(sub, 2748, 'u2'))
    for bb in ('B052.', 'B052.x', 'B052.123', 'B52.1', 'B052-1', 'b052.1', 'B052.1 '):
        x = json.loads(json.dumps(t)); x['chunks'][0]['beats'] = [bb]
        ok('malformed sub-beat id refused: %r' % bb, D.validate_chunks(x, 2748, 'u2') != [])
    ok('table for another unit refused', D.validate_chunks(t, 2748, 'u3') != [])
    odd_end = {'unit': 'u3', 'frames': 11, 'chunks': [{'id': 'c01', 'start': 1, 'end': 6}, {'id': 'c02', 'start': 7, 'end': 11}]}
    ok('odd unit length: last chunk may end odd', D.validate_chunks(odd_end, 11) == [], D.validate_chunks(odd_end, 11))
    ev = json.loads(json.dumps(t)); ev['chunks'][0]['end'] = 899; ev['chunks'][1]['start'] = 900
    ok('no parity rule on chunk edges (H147): odd end / even start tiling accepted', D.validate_chunks(ev, 2748, 'u2') == [],
       D.validate_chunks(ev, 2748, 'u2'))
    ok('output frames exact per chunk', D.output_frames(t['chunks'][0]) == 900 and len(D.chunk_frames(t['chunks'][0])) == 450)
    ok('chunk audio window frame-exact', D.chunk_audio_window(t['chunks'][1]) == (30.0, 60.0))
    bad = {
        'even start leaving a gap': lambda t: t['chunks'][1].update(start=902),
        'gap': lambda t: t['chunks'][1].update(start=903),
        'overlap': lambda t: t['chunks'][1].update(start=899),
        'short of end': lambda t: t['chunks'][2].update(end=2746),
        'past end': lambda t: t['chunks'][2].update(end=2750),
        'duplicate id': lambda t: t['chunks'][2].update(id='c01'),
        'empty id': lambda t: t['chunks'][2].update(id=''),
        'path id': lambda t: t['chunks'][2].update(id='../x'),
        'bool start': lambda t: t['chunks'][0].update(start=True),
        'float end': lambda t: t['chunks'][0].update(end=900.0),
        'unknown chunk key': lambda t: t['chunks'][0].update(overlap=1),
        'unknown table key': lambda t: t.update(fps=15),
        'frames mismatch': lambda t: t.update(frames=2747),
        'no chunks': lambda t: t.update(chunks=[]),
        'missing end': lambda t: t['chunks'][0].pop('end'),
        'beats not list': lambda t: t['chunks'][0].update(beats='B001'),
        'reordered': lambda t: t['chunks'].reverse(),
        'unit missing': lambda t: t.pop('unit'),
        'unit spelled U2': lambda t: t.update(unit='U2'),
        'id out of order': lambda t: t['chunks'][1].update(id='c03'),
        'beat id padded': lambda t: t['chunks'][0].update(beats=[' B001']),
        'beats empty': lambda t: t['chunks'][0].update(beats=[]),
        'beats duplicate': lambda t: t['chunks'][0].update(beats=['B001', 'B001']),
        'note not text': lambda t: t['chunks'][2].update(note=[]),
    }
    for name, m in bad.items():
        x = json.loads(json.dumps(u2_table())); m(x)
        ok('chunk table refused: ' + name, D.validate_chunks(x, 2748) != [])
    ok('non-dict table refused', D.validate_chunks([], 2748) != [])
    ok('bad n refused', D.validate_chunks(u2_table(), True) != [] and D.validate_chunks(u2_table(), 1) != [])
    try:
        KB.assert_all_fail(lambda t: D.validate_chunks(t, 2748, 'u2') == [], u2_table(),
                           allow_surviving=ALLOW, allow_not_applicable=ALLOW_NA)
        ok('known-bad catalogue: every mutant of the chunk table killed (named allows only)', True)
    except Exception as e:
        ok('known-bad catalogue: every mutant of the chunk table killed (named allows only)', False, str(e)[:1500])


NOTE = 'note is optional free text; nothing reads it (render/assembly use only id/start/end)'
BEATS = 'beats is optional documentation of which beats a chunk holds; frames come only from start/end, so dropping a listed beat changes no render or encode (grammar of present entries is enforced)'
ALLOW = {
    ('missing_vs_empty', 'chunks.0.beats deleted'): BEATS,
    ('missing_vs_empty', 'chunks.2.note deleted'): NOTE,
    ('missing_vs_empty', "chunks.2.note set ''"): NOTE,
    ('proof_not_content_bound', 'chunks.2.note data mutated, proof untouched'): NOTE,
    ('enum_and_spelling', "chunks.2.note string -> 'FOO'"): NOTE,
    ('enum_and_spelling', "chunks.2.note string -> 'TAIL'"): NOTE,
    ('enum_and_spelling', "chunks.2.note string -> ' tail '"): NOTE,
    ('enum_and_spelling', "chunks.2.note string -> 'tail+x'"): NOTE,
    ('set_equality_both_ways', 'chunks.0.beats container/entry deleted'): BEATS,
    ('set_equality_both_ways', 'chunks.0.beats entry 0 dropped'): BEATS,
    ('set_equality_both_ways', 'chunks.0.beats entry 1 dropped'): BEATS,
    ('set_equality_both_ways', 'chunks.2.note container/entry deleted'): NOTE,
}
# not applicable: the chunk table holds no timestamps, matrices, typed containers beyond lists of objects, or extents
ALLOW_NA = ['timestamp_value', 'matrix_improper', 'wrong_container', 'extent_vs_origin']


# ---------------- synthetic PNG frames
def png(w, h, rgb):
    raw = b''.join(b'\x00' + bytes(rgb + (255,)) * w for _ in range(h))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(raw, 1)) + chunk(b'IEND', b''))


def colour(f):
    return ((f * 37) % 256, (f * 91) % 256, (f * 53) % 256)


def write_wav(path, seconds):
    n = int(round(seconds * 48000))
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(48000)
        w.writeframes(b'\x00\x00\x00' * 2 * n)


def frame_colours(mp4):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', mp4, '-vf',
                                   'crop=8:8:%d:%d,scale=1:1' % (DW // 2 - 4, DH // 2 - 4),
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]


def test_frames_and_assembly(tmp):
    import assemble_draft as A
    root = os.path.join(tmp, 'draft'); n = 12
    os.makedirs(os.path.join(root, 'u9'))
    table = {'unit': 'u9', 'frames': n, 'chunks': [{'id': 'c01', 'start': 1, 'end': 6}, {'id': 'c02', 'start': 7, 'end': 12}]}
    json.dump(table, open(D.table_path(root, 'u9'), 'w'))
    blend = os.path.join(tmp, 'u9.blend'); open(blend, 'wb').write(b'BLENDER-fixed')
    for c in table['chunks']:
        fo = D.chunk_folder(root, 'u9', c['id']); os.makedirs(fo)
        D.prep_chunk(fo, 'u9', c, blend)   # what render_chunk.sh does before Blender draws
        bind(fo, c, blend)                 # what draft_preset.py does inside Blender before drawing
        for f in D.chunk_frames(c):
            open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, colour(f)))
    c2 = table['chunks'][1]; fo2 = D.chunk_folder(root, 'u9', 'c02')
    ok('manifest binds frames to this blend', D.manifest_problems(fo2, 'u9', c2, D.sha256_file(blend)) == [])
    ok('complete chunk has no frame problems', D.frame_problems(fo2, c2) == {})
    wav = os.path.join(tmp, 'u9.wav'); write_wav(wav, n / 30)
    out = os.path.join(tmp, 'out')
    r = A.main(['chunk', '--root', root, '--unit', 'u9', '--chunk', 'c02', '--frames', str(n), '--wav', wav,
                '--blend', blend, '--out', os.path.join(out, 'u9-c02.mp4')])
    ok('chunk report records blend and wav SHA-256', r['blend_sha256'] == D.sha256_file(blend) and
       r['wav_sha256'] == D.sha256_file(wav))
    ok('chunk draft: 6 frames at default 512x288, BT.709, A/V matched', r['frames'] == 6 and r['percent'] == 40 and r['samples'] == 1)
    cols = frame_colours(os.path.join(out, 'u9-c02.mp4'))
    near = lambda a, b: max(abs(x - y) for x, y in zip(a, b)) <= 6
    ok('chunk draft holds each odd frame twice in order (7,7,9,9,11,11)',
       len(cols) == 6 and all(near(cols[2 * k], colour(7 + 2 * k)) and near(cols[2 * k + 1], colour(7 + 2 * k))
                              for k in range(3)), cols)
    ok('chunk audio cut to the chunk (0.2 s)', abs(r['audio_s'] - 0.2) <= 0.04, r)
    r = A.main(['unit', '--root', root, '--unit', 'u9', '--frames', str(n), '--wav', wav,
                '--blend', blend, '--out', os.path.join(out, 'u9.mp4')])
    ok('unit report: one blend, no mixed chunks, wav SHA', r['mixed_blends'] == [] and r['wav_sha256'] == D.sha256_file(wav))
    ok('unit draft: 12 frames across chunks', r['frames'] == 12)
    cols = frame_colours(os.path.join(out, 'u9.mp4'))
    ok('unit draft order 1,1,3,3,...,11,11', len(cols) == 12 and all(near(cols[i], colour(1 + 2 * (i // 2))) for i in range(12)))
    # joined: a 1280x720 locked-style part + the unit draft, published-style audio
    u1 = os.path.join(tmp, 'u1.mp4')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=s=1280x720:r=30:d=0.5',
                    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', *A.E.VIDEO, *A.E.AUDIO, u1], check=True)
    jw = os.path.join(tmp, 'joined.wav'); write_wav(jw, 27 / 30)
    r = A.main(['joined', '--parts', u1, os.path.join(out, 'u9.mp4'), '--audio', jw, '--out', os.path.join(out, 'j.mp4')])
    ok('joined draft: 15 + 12 frames, BT.709, A/V matched', r['frames'] == 27, r)
    ok('joined draft at draft size', A.size(os.path.join(out, 'j.mp4')) == (512, 288))
    ok('joined without --audio refused', raises(lambda: A.main(['joined', '--parts', u1, '--out', os.path.join(out, 'x.mp4')])) is not None)
    # refusals
    big = os.path.join(fo2, D.PATTERN % 9); keep = open(big, 'rb').read()
    open(big, 'wb').write(png(1280, 720, colour(9)))
    msg = raises(lambda: A.main(['chunk', '--root', root, '--unit', 'u9', '--chunk', 'c02', '--frames', str(n),
                                 '--wav', wav, '--blend', blend, '--out', os.path.join(out, 'bad.mp4')]))
    ok('final-size 1280x720 frame in a draft chunk refused by frame number', msg is not None and '9:' in msg, msg)
    open(big, 'wb').write(b'')
    ok('0-byte placeholder named', 9 in D.frame_problems(fo2, c2))
    moved = D.quarantine_chunk(fo2, c2, 'u9', D.sha256_file(blend))
    ok('same blend + range: only the placeholder quarantined (resume keeps good frames)', moved == [9] and
       os.path.isdir(os.path.join(fo2, '_damaged')) and not os.path.exists(big))
    msg = raises(lambda: A.main(['unit', '--root', root, '--unit', 'u9', '--frames', str(n), '--wav', wav,
                                 '--blend', blend, '--out', os.path.join(out, 'bad.mp4')]))
    ok('unit draft refused naming the chunk with a missing frame', msg is not None and 'c02' in msg and '9' in msg, msg)
    open(big, 'wb').write(keep)
    json.dump({'unit': 'u9', 'frames': n, 'chunks': [{'id': 'c01', 'start': 1, 'end': 6}]}, open(D.table_path(root, 'u9'), 'w'))
    msg = raises(lambda: D.load_table(root, 'u9', n))
    ok('table not covering the unit refused on load', msg is not None and 'covered' in msg, msg)
    json.dump(dict(table, unit='u8'), open(D.table_path(root, 'u9'), 'w'))
    ok('table for another unit refused on load', raises(lambda: D.load_table(root, 'u9', n)) is not None)


class FakeData(NS):
    """bpy.data stand-in: libraries/images/fonts/volumes/cache_files/movieclips lists of NS datablocks."""
    def __init__(self, **kw):
        base = dict(libraries=[], images=[], fonts=[], volumes=[], cache_files=[], movieclips=[])
        base.update(kw); super().__init__(**base)


def bind(fo, c, blend, data=None):
    return D.bind_inputs(fo, 'u9', c['id'], blend, D.collect_inputs(data if data is not None else FakeData(), blend))


def _mk(tmp, name, n=12):
    root = os.path.join(tmp, name, 'draft'); os.makedirs(os.path.join(root, 'u9'))
    table = {'unit': 'u9', 'frames': n, 'chunks': [{'id': 'c01', 'start': 1, 'end': 6}, {'id': 'c02', 'start': 7, 'end': n}]}
    json.dump(table, open(D.table_path(root, 'u9'), 'w'))
    blend = os.path.join(tmp, name, 'a.blend'); open(blend, 'wb').write(b'BLEND-A')
    for c in table['chunks']:
        fo = D.chunk_folder(root, 'u9', c['id']); os.makedirs(fo); D.prep_chunk(fo, 'u9', c, blend); bind(fo, c, blend)
        for f in D.chunk_frames(c):
            open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, (200, 0, 0)))
    return root, table, blend


def test_provenance(tmp):
    """Enumeration: manifest fields (sha, start, end, percent) x states (equal, differ, missing, malformed)."""
    import assemble_draft as A
    root, table, blend = _mk(tmp, 'prov')
    c2 = table['chunks'][1]; fo = D.chunk_folder(root, 'u9', 'c02'); sha = D.sha256_file(blend)
    good = json.load(open(os.path.join(fo, D.MANIFEST)))
    states = {'differ': {'blend_sha256': 'f' * 64, 'start': 5, 'end': 10, 'percent': 100},
              'malformed': {'blend_sha256': 'XYZ', 'start': '7', 'end': 12.0, 'percent': True}}
    for field in ('blend_sha256', 'start', 'end', 'percent'):
        for state in ('equal', 'differ', 'missing', 'malformed'):
            m = dict(good)
            if state == 'differ':
                m[field] = states['differ'][field]
            elif state == 'missing':
                m.pop(field)
            elif state == 'malformed':
                m[field] = states['malformed'][field]
            json.dump(m, open(os.path.join(fo, D.MANIFEST), 'w'))
            p = D.manifest_problems(fo, 'u9', c2, sha)
            ok('manifest %s %s -> %s' % (field, state, 'trusted' if state == 'equal' else 'refused'),
               (p == []) == (state == 'equal'), p)
    json.dump(good, open(os.path.join(fo, D.MANIFEST), 'w'))
    for k, v in (('unit', 'u8'), ('chunk', 'c01')):
        m = dict(good, **{k: v}); json.dump(m, open(os.path.join(fo, D.MANIFEST), 'w'))
        ok('manifest %s differs -> refused' % k, D.manifest_problems(fo, 'u9', c2, sha) != [])
    open(os.path.join(fo, D.MANIFEST), 'w').write('{not json')
    ok('manifest unreadable -> refused', D.manifest_problems(fo, 'u9', c2, sha) != [])
    json.dump(dict(good, extra=1), open(os.path.join(fo, D.MANIFEST), 'w'))
    ok('manifest unknown key -> refused', D.manifest_problems(fo, 'u9', c2, sha) != [])
    json.dump(good, open(os.path.join(fo, D.MANIFEST), 'w'))
    # known-bad: stale same-size frames from an older blend -> the fix lands -> prep supersedes ALL frames
    open(blend, 'wb').write(b'BLEND-B (the fix)')
    r = D.prep_chunk(fo, 'u9', c2, blend); bind(fo, c2, blend)
    left = [x for x in os.listdir(fo) if x.startswith('f_')]
    sup = os.path.join(fo, '_superseded'); runs = os.listdir(sup) if os.path.isdir(sup) else []
    ok('stale same-size frames from an older blend all moved before re-draw', r['moved'] == [7, 9, 11] and left == [], (r, left))
    ok('superseded frames recoverable with old manifest + reason', len(runs) == 1 and
       sorted(os.listdir(os.path.join(sup, runs[0]))) == ['WHY.txt', 'f_0007.png', 'f_0009.png', 'f_0011.png', 'manifest.json'])
    ok('new manifest names the new blend', D.manifest_problems(fo, 'u9', c2, D.sha256_file(blend)) == [])
    # resume with the same blend keeps frames
    for f in D.chunk_frames(c2):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, (0, 200, 0)))
    ok('same blend + range: resume keeps every good frame', D.prep_chunk(fo, 'u9', c2, blend)['moved'] == [] and
       len([x for x in os.listdir(fo) if x.startswith('f_')]) == 3)
    # known-bad: chunk range changed since frames were drawn (table edit) -> all frames superseded, incl. out of range
    c2b = dict(c2, start=9)
    open(os.path.join(fo, D.PATTERN % 13), 'wb').write(png(DW, DH, (0, 0, 9)))
    r = D.prep_chunk(fo, 'u9', c2b, blend)
    ok('changed range supersedes all frames (in and out of the new range)',
       [x for x in os.listdir(fo) if x.startswith('f_')] == [] and r['moved'] == [9, 11], r)
    json.dump(good, open(os.path.join(fo, D.MANIFEST), 'w'))
    # known-bad: missing manifest -> frames are unknown provenance
    for f in D.chunk_frames(c2):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, (0, 200, 0)))
    os.unlink(os.path.join(fo, D.MANIFEST))
    ok('missing manifest: quarantine with no SHA supersedes every frame (probe H1 shape)',
       D.quarantine_chunk(fo, c2) == [7, 9, 11])
    # assembly refusals
    for f in D.chunk_frames(c2):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, (0, 200, 0)))
    wav = os.path.join(tmp, 'prov', 'u9.wav'); write_wav(wav, 12 / 30); out = os.path.join(tmp, 'prov', 'o.mp4')
    base = ['--root', root, '--unit', 'u9', '--frames', '12', '--wav', wav, '--out', out]
    msg = raises(lambda: A.main(['chunk', '--chunk', 'c02', '--blend', blend] + base))
    ok('assembly refuses a chunk with no manifest', msg is not None and 'manifest missing' in msg, msg)
    blend_a = os.path.join(tmp, 'prov', 'a-old.blend'); open(blend_a, 'wb').write(b'BLEND-A')
    D.prep_chunk(fo, 'u9', c2, blend); bind(fo, c2, blend)   # re-draw with blend B: prep, bind, then frames
    for f in D.chunk_frames(c2):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, (0, 0, 200)))
    msg = raises(lambda: A.main(['chunk', '--chunk', 'c02', '--blend', blend_a] + base))
    ok('assembly refuses a chunk whose manifest names another blend', msg is not None and 'blend_sha256' in msg, msg)
    msg = raises(lambda: A.main(['chunk', '--chunk', 'c02'] + base))
    ok('assembly refuses without --blend', msg is not None and '--blend' in msg, msg)
    # unit mixing blends: c01 drawn from A, c02 from B
    msg = raises(lambda: A.main(['unit', '--blend', blend] + base))
    ok('unit draft mixing chunk blends refused unless named', msg is not None and 'c01' in msg, msg)
    r = {}
    m = raises(lambda: r.update(A.main(['unit', '--blend', blend, '--chunk-blend', 'c01=' + blend_a] + base)))
    ok('unit draft with the differing chunk named passes and reports it', r.get('mixed_blends') == ['c01'], (m, r))
    for bad in ('c09=' + blend_a, 'c01', 'c01=' + blend_a + ',c01=' + blend_a):
        ok('bad --chunk-blend refused: %s' % bad.replace(tmp, ''),
           raises(lambda: A.main(['unit', '--blend', blend, '--chunk-blend', bad] + base)) is not None)


def test_audio(tmp):
    """Wav length cells (equal, +1 s, -1 s, x2, +1 sample) for chunk + unit, and joined length."""
    import assemble_draft as A
    root, table, blend = _mk(tmp, 'aud', n=60)
    d = os.path.join(tmp, 'aud')
    for name, secs in (('equal', 2.0), ('+1 s', 3.0), ('-1 s', 1.0), ('x2', 4.0), ('+1 sample', 2.0 + 1 / 48000)):
        wav = os.path.join(d, 'w.wav'); write_wav(wav, secs)
        for cmd in (['chunk', '--chunk', 'c02'], ['unit']):
            msg = raises(lambda: A.main(cmd + ['--root', root, '--unit', 'u9', '--frames', '60', '--wav', wav,
                                               '--blend', blend, '--out', os.path.join(d, 'o.mp4')]))
            ok('%s wav %s -> %s' % (cmd[0], name, 'accepted' if name == 'equal' else 'refused'),
               (msg is None) == (name == 'equal'), msg)
    ok('missing wav refused', D.audio_problems(os.path.join(d, 'nope.wav'), 60) != [])
    # joined audio must equal the joined length
    u1 = os.path.join(d, 'u1.mp4')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=s=1280x720:r=30:d=0.5',
                    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', *A.E.VIDEO, *A.E.AUDIO, u1], check=True)
    u9 = os.path.join(d, 'u9.mp4'); wav = os.path.join(d, 'w.wav'); write_wav(wav, 2.0)
    A.main(['unit', '--root', root, '--unit', 'u9', '--frames', '60', '--wav', wav, '--blend', blend, '--out', u9])
    for name, secs in (('equal', 75 / 30), ('x2', 150 / 30), ('-1 s', 45 / 30), ('+1 s', 105 / 30)):
        jw = os.path.join(d, 'j.wav'); write_wav(jw, secs)
        msg = raises(lambda: A.main(['joined', '--parts', u1, u9, '--audio', jw, '--out', os.path.join(d, 'j.mp4')]))
        ok('joined audio %s -> %s' % (name, 'accepted' if name == 'equal' else 'refused'),
           (msg is None) == (name == 'equal'), msg)
    # published-style AAC joined audio (mp4) within one codec frame
    ja = os.path.join(d, 'ja.mp4')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=s=640x360:r=30:d=2.5',
                    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '2.5', *A.E.VIDEO, *A.E.AUDIO, ja], check=True)
    p = D.audio_problems(ja, 75)
    ok('AAC joined audio of the joined length accepted (published film shape)', p == [], p)
    ok('AAC joined audio of another length refused', D.audio_problems(ja, 60) != [])


def test_resolution(tmp):
    """input_files/collect_inputs over a fake bpy.data: Blender '//' rules, packed/unused/builtin skipped,
    multi-file patterns and missing files refused by name."""
    d = os.path.join(tmp, 'res'); os.makedirs(os.path.join(d, 'shots')); os.makedirs(os.path.join(d, 'kit', 'assets'))
    os.makedirs(os.path.join(d, 'tex')); os.makedirs(os.path.join(d, 'kit', 'sets', 'tex'))
    os.makedirs(os.path.join(d, 'kit', 'kit', 'assets'))
    shot = os.path.join(d, 'shots', 'shot.blend'); open(shot, 'wb').write(b'SHOT')
    # DRAFT-PRESET-4: after load Blender stores EVERY relative library path relative to the MAIN blend
    # (readfile.cc fix_relpaths_library); owned data is relative to its owning library's file. The decoy
    # kit/kit/assets/grid.blend is where the old parent-relative rule would look: it must never be bound.
    files = {'kit/sets/workshop_set.blend': b'L1', 'kit/assets/grid.blend': b'L2', 'tex/wood.png': b'I1',
             'kit/sets/tex/sign.png': b'I2', 'kit/DMMono.ttf': b'F1', 'tex/clip.mp4': b'M1',
             'kit/assets/tex.png': b'I3', 'kit/kit/assets/grid.blend': b'STALE DECOY'}
    for k, v in files.items():
        open(os.path.join(d, k), 'wb').write(v)
    lib1 = NS(name='workshop_set.blend', filepath='//../kit/sets/workshop_set.blend', parent=None, packed_file=None)
    lib2 = NS(name='grid.blend', filepath='//../kit/assets/grid.blend', parent=lib1, packed_file=None)  # indirect
    data = FakeData(libraries=[lib1, lib2],
                    images=[NS(name='wood', filepath='//../tex/wood.png', source='FILE', users=2, library=None, packed_file=None),
                            NS(name='sign', filepath='//tex/sign.png', source='FILE', users=1, library=lib1, packed_file=None),
                            NS(name='gridtex', filepath='//tex.png', source='FILE', users=1, library=lib2, packed_file=None),
                            NS(name='packed', filepath='//gone.png', source='FILE', users=1, library=None, packed_file=object()),
                            NS(name='Render Result', filepath='', source='VIEWER', users=1, library=None, packed_file=None),
                            NS(name='gen', filepath='', source='GENERATED', users=1, library=None, packed_file=None),
                            NS(name='unused', filepath='//nope.png', source='FILE', users=0, library=None, packed_file=None)],
                    fonts=[NS(name='Bfont', filepath='<builtin>', users=1, library=None, packed_file=None),
                           NS(name='DMMono', filepath='//../DMMono.ttf', users=3, library=lib1, packed_file=None)],
                    movieclips=[NS(name='clip', filepath=os.path.join(d, 'tex', 'clip.mp4'), users=1, library=None, packed_file=None)])
    got = {(k, os.path.relpath(p, d)) for k, p, _ in D.input_files(data, shot)}
    want = {('library', 'kit/sets/workshop_set.blend'), ('library', 'kit/assets/grid.blend'), ('image', 'tex/wood.png'),
            ('image', 'kit/sets/tex/sign.png'), ('image', 'kit/assets/tex.png'), ('font', 'kit/DMMono.ttf'),
            ('movieclip', 'tex/clip.mp4')}
    ok('input set = direct + indirect libraries, local + linked images, linked font, clip (exact set)', got == want,
       sorted(got ^ want))
    ok('indirect library resolved against the MAIN blend (Blender fix_relpaths_library), never its parent',
       ('library', 'kit/assets/grid.blend') in got and ('library', 'kit/kit/assets/grid.blend') not in got)
    ok('linked image // resolved against its library file', ('image', 'kit/sets/tex/sign.png') in got)
    ok('image owned by an INDIRECT library resolved against that library\'s real file', ('image', 'kit/assets/tex.png') in got)
    ok('packed, VIEWER, GENERATED, unused (users 0) and <builtin> skipped',
       not any(x[1].endswith(('gone.png', 'nope.png')) for x in got) and len(got) == 7)
    ok('our path rule equals bpy.path.abspath on every datablock (fake bpy = Blender 4.3 path.py)',
       D.abspath_mismatches(data, shot, blender_abspath(shot)) == [], D.abspath_mismatches(data, shot, blender_abspath(shot)))
    inp = D.collect_inputs(data, shot)
    ok('collect_inputs: sorted unique abs paths, scripts included, shape valid', D.inputs_shape_problems(inp) == [] and
       [x['path'] for x in inp] == sorted({x['path'] for x in inp}) and
       {x['path'] for x in inp if x['kind'] == 'script'} == set(D.SCRIPT_INPUTS), inp)
    ok('every recorded sha256 is the file hash', all(x['sha256'] == D.sha256_file(x['path']) for x in inp))
    for src in ('SEQUENCE', 'TILED'):
        bad = FakeData(images=[NS(name='seq', filepath='//tex/wood.png', source=src, users=1, library=None, packed_file=None)])
        msg = raises(lambda: D.input_files(bad, shot))
        ok('image source %s (many files) refused by name' % src, msg is not None and "'seq'" in msg, msg)
    bad = FakeData(volumes=[NS(name='smoke', filepath='//x.vdb', is_sequence=True, users=1, library=None, packed_file=None)])
    ok('volume sequence refused', raises(lambda: D.input_files(bad, shot)) is not None)
    bad = FakeData(images=[NS(name='blank', filepath='', source='FILE', users=1, library=None, packed_file=None)])
    msg = raises(lambda: D.input_files(bad, shot))
    ok('used FILE image with no path refused by name', msg is not None and 'blank' in msg, msg)
    bad = FakeData(images=[NS(name='lost', filepath='//../tex/lost.png', source='FILE', users=1, library=None, packed_file=None)])
    msg = raises(lambda: D.collect_inputs(bad, shot))
    ok('used image file missing on disk refused by name + path (never a pink draft)', msg is not None and 'lost' in msg, msg)
    msg = raises(lambda: D.collect_inputs(FakeData(libraries=[NS(name='x', filepath='//nolib.blend', parent=None, packed_file=None)]), shot))
    ok('linked library missing on disk refused', msg is not None and 'nolib' in msg, msg)
    ok('packed library skipped (bytes inside the hashed shot blend)',
       D.input_files(FakeData(libraries=[NS(name='p', filepath='//nolib.blend', parent=None, packed_file=object())]), shot) == [])
    ok('absolute paths kept as given (normalised)',
       D.resolve_path(os.path.join(d, 'tex', '..', 'tex', 'wood.png'), None, shot) == os.path.join(d, 'tex', 'wood.png'))
    return d, shot, data


def blender_abspath(shot):
    """bpy.path.abspath exactly as Blender 4.3 ships it (4.3/scripts/modules/bpy/path.py, def abspath, str branch),
    with bpy.data.filepath = shot. Library.filepath values given to it are as Blender holds them AFTER load:
    relative ones are relative to the main blend (readfile.cc fix_relpaths_library)."""
    def abspath(path, *, start=None, library=None):
        if path.startswith('//'):
            if library:
                start = os.path.dirname(abspath(library.filepath))
            return os.path.join(os.path.dirname(shot) if start is None else start, path[2:])
        return path
    return abspath


def _old_resolve(path, owner_lib, blend_path):
    """DRAFT-PRESET-3 rule verbatim (KNOWN-BAD): a library path relative to its PARENT library."""
    if path.startswith('//'):
        base = blend_path if owner_lib is None else _old_resolve(owner_lib.filepath, getattr(owner_lib, 'parent', None),
                                                                 blend_path)
        path = os.path.join(os.path.dirname(base), path[2:])
    return os.path.normpath(os.path.abspath(path))


def old_input_files(data, blend_path):
    """DRAFT-PRESET-3 input_files path behaviour (KNOWN-BAD), refusals omitted."""
    out = [('library', _old_resolve(l.filepath, getattr(l, 'parent', None), blend_path), 'library')
           for l in data.libraries if not getattr(l, 'packed_file', None)]
    for kind, attr in (('image', 'images'), ('font', 'fonts'), ('volume', 'volumes'), ('cache', 'cache_files'),
                       ('movieclip', 'movieclips')):
        for idb in getattr(data, attr, []):
            out.append((kind, _old_resolve(idb.filepath, getattr(idb, 'library', None), blend_path), kind))
    return out


def test_path_enumeration(tmp):
    """DRAFT-PRESET-4 claim enumeration: link depth {direct, via 1 lib, via 2 libs} x path form {absolute,
    shot-relative, ../ climbing} x location {shot dir, sibling, kit} x owned kind {library itself, image, font,
    volume, cache, movieclip}. Each case: input_files resolves the real file, collect_inputs binds its SHA, a stale
    decoy at the old parent-relative location is never bound, and the path rule equals bpy.path.abspath."""
    kinds = ['library', 'image', 'font', 'volume', 'cache', 'movieclip']
    attr = {'image': 'images', 'font': 'fonts', 'volume': 'volumes', 'cache': 'cache_files', 'movieclip': 'movieclips'}
    n = fails = decoys = crosscheck_caught = crosscheck_needed = 0
    for depth in (0, 1, 2):
        for form in ('absolute', 'shot-relative', 'climbing'):
            for loc in ('shot dir', 'sibling', 'kit'):
                for kind in kinds:
                    n += 1
                    R_ = os.path.join(tmp, 'penum', '%d-%s-%s-%s' % (depth, form, loc.replace(' ', ''), kind))
                    shot = os.path.join(R_, 'proj', 'u3', 'shot.blend')
                    os.makedirs(os.path.dirname(shot)); open(shot, 'wb').write(b'SHOT')
                    # intermediate libraries in their own folders (deep, so parent-relative != main-relative)
                    chain, owner = [], None
                    for k in range(depth):
                        lp = os.path.join(R_, 'proj', 'libs%d' % k, 'a', 'b', 'L%d.blend' % k)
                        os.makedirs(os.path.dirname(lp)); open(lp, 'wb').write(b'LIB%d' % k)
                        owner = NS(name='L%d.blend' % k, filepath='//' + os.path.relpath(lp, os.path.dirname(shot)),
                                   parent=owner, packed_file=None)
                        chain.append(owner)
                    tdir = {'shot dir': os.path.dirname(shot), 'sibling': os.path.join(os.path.dirname(shot), 'assets'),
                            'kit': os.path.join(R_, 'proj', 'kit', 'assets')}[loc]
                    ext = {'library': '.blend', 'image': '.png', 'font': '.ttf', 'volume': '.vdb', 'cache': '.abc',
                           'movieclip': '.mp4'}[kind]
                    target = os.path.join(tdir, 'target' + ext)
                    os.makedirs(tdir, exist_ok=True); open(target, 'wb').write(('REAL %s' % kind).encode())
                    if kind == 'library':
                        base = os.path.dirname(shot)            # after load: relative to MAIN blend
                    else:
                        base = os.path.dirname(shot) if owner is None else \
                            os.path.dirname(os.path.normpath(os.path.join(os.path.dirname(shot), owner.filepath[2:])))
                    rel = os.path.relpath(target, base)
                    if form == 'absolute':
                        fp = target
                    elif form == 'shot-relative':
                        fp = '//' + rel
                    else:
                        fp = '//../' + os.path.basename(base) + '/' + rel
                    data = FakeData(libraries=list(chain))
                    if kind == 'library':
                        data.libraries.append(NS(name='target.blend', filepath=fp, parent=owner, packed_file=None))
                    else:
                        idb = NS(name='target', filepath=fp, users=1, library=owner, packed_file=None)
                        if kind == 'image':
                            idb.source = 'FILE'
                        if kind == 'volume':
                            idb.is_sequence = False
                        getattr(data, attr[kind]).append(idb)
                    # decoy where the parent-relative (DRAFT-PRESET-3) rule would look
                    wrong = None
                    if fp.startswith('//'):
                        wrong = _old_resolve(fp, owner, shot)
                        if wrong != os.path.normpath(target):
                            os.makedirs(os.path.dirname(wrong), exist_ok=True)
                            open(wrong, 'wb').write(b'STALE DECOY'); decoys += 1
                        else:
                            wrong = None
                    try:
                        got = [p for k, p, _ in D.input_files(data, shot) if k == kind]
                        ins = {x['path']: x['sha256'] for x in D.collect_inputs(data, shot) if x['kind'] == kind}
                        mism = D.abspath_mismatches(data, shot, blender_abspath(shot))
                        good = (os.path.normpath(target) in got and ins.get(os.path.normpath(target)) == D.sha256_file(target)
                                and (wrong is None or wrong not in ins) and mism == [])
                        detail = (got, list(ins), wrong, mism)
                    except SystemExit as e:
                        good, detail = False, 'refused: %s' % e
                    if wrong is not None:
                        # known-bad: the DRAFT-PRESET-3 input_files (parent-relative) must be caught by the fidelity
                        # check against Blender's abspath -- the check draft_preset.py runs before binding
                        crosscheck_needed += 1
                        real = D.input_files
                        D.input_files = old_input_files
                        try:
                            if D.abspath_mismatches(data, shot, blender_abspath(shot)):
                                crosscheck_caught += 1
                        finally:
                            D.input_files = real
                    if not good:
                        fails += 1
                        ok('path case depth %d / %s / %s / %s' % (depth, form, loc, kind), False, detail)
    ok('path enumeration: %d cases (3 depths x 3 forms x 3 locations x 6 kinds) all resolve like Blender' % n,
       n == 162 and fails == 0, fails)
    ok('path enumeration exercised %d stale decoys at the parent-relative location (none bound)' % decoys, decoys > 0)
    ok('fidelity check (draft_preset, vs bpy.path.abspath) catches the DRAFT-PRESET-3 rule wherever it differs (%d/%d)'
       % (crosscheck_caught, crosscheck_needed), crosscheck_needed > 0 and crosscheck_caught == crosscheck_needed)
    # reviewer probe REV-DRAFT-PRESET-3 H1/H1b/H2/H3 (live Unit 3 layout), run as the reviewer wrote it;
    # kept under draft/ (SYS-CI-FILM-INPUTS): a film-tier check never depends on ops/ scratch
    pr = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probe_rev_draft_preset3.py')
    if os.path.exists(pr):
        r = subprocess.run([sys.executable, pr], capture_output=True, text=True)
        for h in ('H1 ', 'H1b ', 'H2 ', 'H3 '):
            line = [x for x in r.stdout.splitlines() if x.split(' ', 1)[-1].startswith(h)]
            ok('reviewer probe %s passes' % h.strip(), bool(line) and line[0].startswith('PASS'), line or r.stderr[-300:])
    else:
        ok('reviewer probe REV-DRAFT-PRESET-3 present', False, pr)


def test_samples(tmp):
    """Hadi H149 (16:46): Cycles samples is a draft parameter. Enumeration samples {default, 1, changed after draw}
    plus bad values; preset_diff lets ONLY percent and samples differ (step is not a scene row)."""
    import assemble_draft as A
    top = render_preset.PRESET['samples']
    ok('default draft samples = 1 (benchmark), kit preset cap %d' % top, D._samples(None) == 1)
    for bad in (0, -1, top + 1, 64, True, 2.0, '1', None.__class__):
        ok('samples %r refused' % (bad,), raises_any(lambda: D._samples(bad)))
    sc = fake_scene(); render_preset.apply(sc); sc.render.resolution_percentage = 50
    rows3 = render_preset.check(sc)
    sc.cycles.samples = 1; rows1 = render_preset.check(sc)
    ok('preset_diff: samples-1 draft scene judged at samples 1 is clean', D.preset_diff(rows1, 50, 1) == [], D.preset_diff(rows1, 50, 1))
    ok('preset_diff: samples-3 scene judged at default samples 1 is named', any('samples' in b for b in D.preset_diff(rows3, 50)))
    ok('preset_diff: samples-1 scene judged at explicit samples 3 is named', any('samples' in b for b in D.preset_diff(rows1, 50, 3)))
    ok('explicit old setting 50/3 honoured by the judge', D.preset_diff(rows3, 50, 3) == [] and D.draft_size(50) == (640, 360))
    ok('preset_diff: bool/float samples row refused',
       D.preset_diff([r if r[0] != 'samples' else ('samples', True, 3.0) for r in rows3]) != [] and
       D.preset_diff([r if r[0] != 'samples' else ('samples', True, True) for r in rows1], 50, 1) != [])
    others = [r[0] for r in rows1 if r[0] not in ('samples', 'percent')]
    leak = [nm for nm in others if D.preset_diff([r if r[0] != nm else (nm, False, r[2]) for r in rows1], 50, 1) == []]
    ok('preset_diff: every other preset row still must equal the final look at samples 1 (%d rows)' % len(others),
       leak == [] and len(others) >= 8, leak)
    s1 = fake_scene(); DP.apply_draft(s1, 'u9', 'c01', root=tmp, samples=1)
    ok('apply_draft(samples=1) sets Cycles samples 1 and passes the draft judge', s1.cycles.samples == 1)
    ok('apply_draft(samples=0) refused', raises_any(lambda: DP.apply_draft(fake_scene(), 'u9', 'c01', root=tmp, samples=0)))
    root, table, blend = _mk(tmp, 'smp')
    c2 = table['chunks'][1]; fo = D.chunk_folder(root, 'u9', 'c02')
    m = json.load(open(os.path.join(fo, D.MANIFEST)))
    ok('manifest records percent 40 / samples 1 (default)', (m.get('percent'), m.get('samples')) == (40, 1), m)
    # draw at explicit samples 3 (the old default), percent still default
    D.prep_chunk(fo, 'u9', c2, blend, None, None, 3); D.bind_inputs(fo, 'u9', 'c02', blend, D.collect_inputs(FakeData(), blend), None, None, 3)
    for f in D.render_frames(c2):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, colour(f)))
    n1 = len(D.render_frames(c2))
    ok('samples 3: manifest trusted at samples 3', D.manifest_problems(fo, 'u9', c2, D.sha256_file(blend), None, None, 3) == [])
    ok('samples 3: same samples resumes every frame', D.prep_chunk(fo, 'u9', c2, blend, None, None, 3)['moved'] == [])
    mp = D.manifest_problems(fo, 'u9', c2, D.sha256_file(blend))
    ok('check at default samples refuses a samples-3 chunk by name', any('samples' in x for x in mp), mp)
    wav = os.path.join(tmp, 'smp', 'u9.wav'); write_wav(wav, 12 / 30)
    base = ['--root', root, '--unit', 'u9', '--frames', '12', '--wav', wav, '--blend', blend]
    msg = raises(lambda: A.main(['chunk', '--chunk', 'c02', '--out', os.path.join(tmp, 'smp', 'x.mp4')] + base))
    ok('assembly at default samples refuses the samples-3 chunk naming samples', msg is not None and 'samples' in msg and 'c02' in msg, msg)
    r = A.main(['chunk', '--chunk', 'c02', '--samples', '3', '--out', os.path.join(tmp, 'smp', 'ok.mp4')] + base)
    ok('assembly at explicit samples 3 accepts and reports samples', r.get('samples') == 3, r)
    msg = raises(lambda: D.bind_inputs(fo, 'u9', 'c02', blend, D.collect_inputs(FakeData(), blend), None, None, 2))
    ok('bind at another samples than prep refused', msg is not None and 'samples' in msg, msg)
    # changed after draw: samples 3 -> 2 supersedes every frame
    r = D.prep_chunk(fo, 'u9', c2, blend, None, None, 2)
    left = [x for x in os.listdir(fo) if x.startswith('f_')]
    ok('samples changed after draw: every frame superseded (%d)' % n1, len(r['moved']) == n1 and left == [], (r, left))
    sup = os.path.join(fo, '_superseded'); why = ''.join(open(os.path.join(sup, x, 'WHY.txt')).read() for x in os.listdir(sup))
    ok('WHY.txt names samples', 'samples' in why, why)
    # pre-DRAFT-PRESET-4 manifest (no samples key) = unknown provenance
    m = json.load(open(os.path.join(fo, D.MANIFEST))); m.pop('samples'); json.dump(m, open(os.path.join(fo, D.MANIFEST), 'w'))
    ok('manifest without samples (pre-DRAFT-PRESET-4) refused', D.manifest_problems(fo, 'u9', c2, D.sha256_file(blend), None, None, 2) != [])
    for bad in (True, 2.0, '2', None):
        m['samples'] = bad; json.dump(m, open(os.path.join(fo, D.MANIFEST), 'w'))
        ok('manifest samples %r malformed -> refused' % (bad,), D.manifest_problems(fo, 'u9', c2, D.sha256_file(blend), None, None, 2) != [])
    # an existing chunk drawn at the OLD default 50/3 re-draws under the new default, WHY naming both
    root2, table2, blend2 = _mk(tmp, 'old503')
    c2o = table2['chunks'][1]; foo = D.chunk_folder(root2, 'u9', 'c02')
    D.prep_chunk(foo, 'u9', c2o, blend2, 3, 50, 3)
    D.bind_inputs(foo, 'u9', 'c02', blend2, D.collect_inputs(FakeData(), blend2), 3, 50, 3)
    for f in D.render_frames(c2o, 3):
        open(os.path.join(foo, D.PATTERN % f), 'wb').write(png(640, 360, colour(f)))
    ok('old 50/3 chunk trusted at explicit 50/3', D.manifest_problems(foo, 'u9', c2o, D.sha256_file(blend2), 3, 50, 3) == [])
    r = D.prep_chunk(foo, 'u9', c2o, blend2)   # no args: new default 40/1/3
    sup = os.path.join(foo, '_superseded'); why = ''.join(open(os.path.join(sup, x, 'WHY.txt')).read() for x in os.listdir(sup))
    m = json.load(open(os.path.join(foo, D.MANIFEST)))
    ok('old 50/3 manifest re-drawn under default 40/1, WHY names percent and samples',
       sorted(r['moved']) == D.render_frames(c2o, 3) and 'percent' in why and 'samples' in why
       and (m['step'], m['percent'], m['samples']) == (3, 40, 1), (r, why, m))


def test_input_binding(tmp):
    """Enumeration from the inputs Blender reports at render (bpy.data.libraries/images/fonts + the -P scripts):
    kind {shot, library, indirect library, image, font, render_preset, draft_preset, draft_core} x
    state {equal, changed, missing, added, removed} -> resume or supersede (prep and/or bind, as render_chunk.sh
    runs them), check and assembly refuse naming the input; plus manifest {with, without, malformed inputs}."""
    import assemble_draft as A
    real_scripts = D.SCRIPT_INPUTS
    try:
        _input_binding(tmp, A)
    finally:
        D.SCRIPT_INPUTS = real_scripts


def _input_binding(tmp, A):
    kinds = ['shot', 'library', 'indirect library', 'image', 'font', 'render_preset', 'draft_preset', 'draft_core']
    states = ['equal', 'changed', 'missing', 'added', 'removed']
    na = {'shot': {'added', 'removed'}, 'render_preset': {'added', 'removed'}, 'draft_preset': {'added', 'removed'},
          'draft_core': {'added', 'removed'}}   # one shot / fixed script list: add/remove has no meaning
    for kind in kinds:
        for state in states:
            if state in na.get(kind, ()):
                continue
            d = os.path.join(tmp, 'bind', kind.replace(' ', '_'), state); os.makedirs(os.path.join(d, 'scripts'))
            sc = []
            for nm in ('render_preset.py', 'draft_preset.py', 'draft_core.py'):
                q = os.path.join(d, 'scripts', nm); open(q, 'w').write('# ' + nm); sc.append(q)
            D.SCRIPT_INPUTS = tuple(sc)
            fp = {}
            for nm, b in (('shot.blend', b'S'), ('lib.blend', b'L'), ('sub.blend', b'U'), ('img.png', b'I'),
                          ('font.ttf', b'F'), ('lib2.blend', b'L2'), ('img2.png', b'I2'), ('font2.ttf', b'F2'),
                          ('sub2.blend', b'U2')):
                fp[nm] = os.path.join(d, nm); open(fp[nm], 'wb').write(b)
            shot = fp['shot.blend']

            def mkdata(extra=None, drop=None):
                lib = NS(name='lib', filepath='//lib.blend', parent=None, packed_file=None)
                libs = [lib, NS(name='sub', filepath='//sub.blend', parent=lib, packed_file=None)]
                imgs = [NS(name='img', filepath='//img.png', source='FILE', users=1, library=None, packed_file=None)]
                fonts = [NS(name='font', filepath='//font.ttf', users=1, library=lib, packed_file=None)]
                if extra == 'library':
                    libs.append(NS(name='lib2', filepath='//lib2.blend', parent=None, packed_file=None))
                if extra == 'indirect library':
                    libs.append(NS(name='sub2', filepath='//sub2.blend', parent=lib, packed_file=None))
                if extra == 'image':
                    imgs.append(NS(name='img2', filepath='//img2.png', source='FILE', users=1, library=None, packed_file=None))
                if extra == 'font':
                    fonts.append(NS(name='font2', filepath='//font2.ttf', users=1, library=None, packed_file=None))
                if drop == 'library':
                    libs = libs[1:]; libs[0].parent = None; fonts = []
                if drop == 'indirect library':
                    libs = libs[:1]
                if drop == 'image':
                    imgs = []
                if drop == 'font':
                    fonts = []
                return FakeData(libraries=libs, images=imgs, fonts=fonts)

            c = {'id': 'c01', 'start': 1, 'end': 6}
            fo = os.path.join(d, 'draft', 'u9', 'c01'); os.makedirs(fo)
            D.prep_chunk(fo, 'u9', c, shot); bind(fo, c, shot, mkdata())
            for f in D.chunk_frames(c):
                open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, (200, 0, 0)))
            target = {'shot': 'shot.blend', 'library': 'lib.blend', 'indirect library': 'sub.blend', 'image': 'img.png',
                      'font': 'font.ttf'}.get(kind)
            path = fp[target] if target else sc[['render_preset', 'draft_preset', 'draft_core'].index(kind)]
            extra = drop = None
            if state == 'changed':
                open(path, 'ab').write(b' the fix')
            elif state == 'missing':
                os.unlink(path)
            elif state == 'added':
                extra = kind
            elif state == 'removed':
                drop = kind
            tag = 'input %s %s' % (kind, state)
            # check (render_chunk.sh check / assembly) on the frames as they stand, BEFORE any re-draw
            if not (kind == 'shot' and state == 'missing'):
                mp = D.manifest_problems(fo, 'u9', c, D.sha256_file(shot))
                if state in ('equal', 'added', 'removed'):
                    # add/remove are seen by Blender (bind); outside Blender every recorded file still matches
                    ok('%s: check outside Blender trusts recorded files' % tag, mp == [] or kind == 'shot', mp)
                else:
                    ok('%s: check refuses naming the input' % tag,
                       mp != [] and any(os.path.basename(path) in x for x in mp) if kind != 'shot' else mp != [], mp)
            # re-draw: prep (outside Blender), then bind (inside Blender) as render_chunk.sh runs them
            if kind == 'shot' and state == 'missing':
                ok('%s: prep refuses (no blend to hash)' % tag, raises_any(lambda: D.prep_chunk(fo, 'u9', c, shot)))
                continue
            r = D.prep_chunk(fo, 'u9', c, shot)
            try:
                b = bind(fo, c, shot, mkdata(extra, drop))
                refused = None
            except SystemExit as e:
                b, refused = {'superseded': []}, str(e)
            left = sorted(x for x in os.listdir(fo) if x.startswith('f_'))
            superseded = bool(r['moved']) or bool(b['superseded'])
            if state == 'equal':
                ok('%s: resume keeps every frame' % tag, not superseded and len(left) == 3 and refused is None, (r, b, refused))
            elif state == 'missing':
                ok('%s: frames superseded and render refused naming the file' % tag,
                   superseded and left == [] and refused is not None and os.path.basename(path) in refused, (r, b, refused))
            else:
                ok('%s: every frame superseded before the re-draw' % tag, superseded and left == [] and refused is None,
                   (r, b, refused, left))
                if state == 'changed' and kind != 'shot':
                    sup = os.path.join(fo, '_superseded'); why = ''
                    for run in os.listdir(sup):
                        why += open(os.path.join(sup, run, 'WHY.txt')).read()
                    ok('%s: WHY.txt names the changed input' % tag, os.path.basename(path) in why, why)
                if state != 'missing':
                    ok('%s: after bind the manifest trusts the new inputs' % tag,
                       D.manifest_problems(fo, 'u9', c, D.sha256_file(shot)) == [])

    # manifest {with, without, malformed inputs}
    d = os.path.join(tmp, 'bind', 'manifest'); os.makedirs(d)
    D.SCRIPT_INPUTS = tuple(os.path.join(d, n) for n in ('render_preset.py', 'draft_preset.py', 'draft_core.py'))
    for q in D.SCRIPT_INPUTS:
        open(q, 'w').write('#')
    shot = os.path.join(d, 'shot.blend'); open(shot, 'wb').write(b'S')
    c = {'id': 'c01', 'start': 1, 'end': 6}; fo = os.path.join(d, 'u9', 'c01'); os.makedirs(fo)
    D.prep_chunk(fo, 'u9', c, shot)
    ok('prep alone leaves inputs pending (None)', json.load(open(os.path.join(fo, D.MANIFEST)))['inputs'] is None)
    for f in D.chunk_frames(c):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, (1, 2, 3)))
    mp = D.manifest_problems(fo, 'u9', c, D.sha256_file(shot))
    ok('manifest without input set (pending / pre-DRAFT-PRESET-3) is never trusted', any('input set missing' in x for x in mp), mp)
    ok('prep on a pending manifest supersedes every frame', D.prep_chunk(fo, 'u9', c, shot)['moved'] == [1, 3, 5])
    for f in D.chunk_frames(c):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, (1, 2, 3)))
    b = bind(fo, c, shot)
    ok('bind with frames present on a pending manifest supersedes them (unknown provenance)', len(b['superseded']) == 3, b)
    good = json.load(open(os.path.join(fo, D.MANIFEST)))
    m0 = good['inputs'][0]
    legacy = {k: v for k, v in good.items() if k != 'inputs'}
    malformed = {'not a list': 'x', 'entry not object': [1], 'unknown key': [dict(m0, extra=1)] + good['inputs'][1:],
                 'missing key': [{k: v for k, v in m0.items() if k != 'sha256'}] + good['inputs'][1:],
                 'bad kind': [dict(m0, kind='texture')] + good['inputs'][1:],
                 'relative path': [dict(m0, path='rel/x.py')] + good['inputs'][1:],
                 'bad sha': [dict(m0, sha256='XYZ')] + good['inputs'][1:],
                 'duplicate path': good['inputs'] + [good['inputs'][-1]],
                 'unsorted': list(reversed(good['inputs'])),
                 'scripts dropped': [], 'script kind relabelled': [dict(x, kind='library') for x in good['inputs']]}
    for name, val in [('legacy manifest (no inputs key)', None)] + list(malformed.items()):
        m = legacy if val is None else dict(good, inputs=val)
        json.dump(m, open(os.path.join(fo, D.MANIFEST), 'w'))
        ok('manifest inputs %s -> refused' % name, D.manifest_problems(fo, 'u9', c, D.sha256_file(shot)) != [])
    json.dump(good, open(os.path.join(fo, D.MANIFEST), 'w'))
    ok('manifest with a valid input set trusted', D.manifest_problems(fo, 'u9', c, D.sha256_file(shot)) == [])
    # bind refuses when prep did not run or the blend changed after prep
    os.unlink(os.path.join(fo, D.MANIFEST))
    ok('bind without a prep manifest refused', raises_any(lambda: bind(fo, c, shot)))
    D.prep_chunk(fo, 'u9', c, shot); open(shot, 'ab').write(b'edited after prep')
    ok('bind refuses a blend edited after prep', raises_any(lambda: bind(fo, c, shot)))


def raises_any(fn):
    try:
        fn()
    except (SystemExit, RuntimeError, ValueError, OSError):
        return True
    return False


def test_assembly_names_input(tmp):
    """Assembly refuses a chunk whose library changed since its frames were drawn, naming the library."""
    import assemble_draft as A
    root, table, blend = _mk(tmp, 'asm')
    lib = os.path.join(tmp, 'asm', 'set.blend'); open(lib, 'wb').write(b'SET-v1')
    data = FakeData(libraries=[NS(name='set', filepath='//set.blend', parent=None, packed_file=None)])
    c2 = table['chunks'][1]; fo = D.chunk_folder(root, 'u9', 'c02')
    D.prep_chunk(fo, 'u9', c2, blend); bind(fo, c2, blend, data)
    for f in D.chunk_frames(c2):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, (5, 5, 5)))
    wav = os.path.join(tmp, 'asm', 'u9.wav'); write_wav(wav, 12 / 30)
    base = ['--root', root, '--unit', 'u9', '--frames', '12', '--wav', wav, '--blend', blend]
    r = A.main(['chunk', '--chunk', 'c02', '--out', os.path.join(tmp, 'asm', 'ok.mp4')] + base)
    ok('chunk bound to its library assembles', r['frames'] == 6)
    open(lib, 'wb').write(b'SET-v2 sign fix')
    msg = raises(lambda: A.main(['chunk', '--chunk', 'c02', '--out', os.path.join(tmp, 'asm', 'x.mp4')] + base))
    ok('assembly refuses the chunk naming the changed library', msg is not None and 'set.blend' in msg and 'c02' in msg, msg)
    msg = raises(lambda: A.main(['unit', '--out', os.path.join(tmp, 'asm', 'u.mp4')] + base))
    ok('unit assembly refuses naming the chunk and library', msg is not None and 'set.blend' in msg and 'c02' in msg, msg)


def test_manifest_catalogue(tmp):
    root, table, blend = _mk(tmp, 'cat')
    c2 = table['chunks'][1]; fo = D.chunk_folder(root, 'u9', 'c02'); sha = D.sha256_file(blend)
    good = json.load(open(os.path.join(fo, D.MANIFEST)))
    mp = os.path.join(fo, D.MANIFEST)

    def passes(m):
        json.dump(m, open(mp, 'w')); return D.manifest_problems(fo, 'u9', c2, sha) == []
    b = good['blend']
    allow = {('missing_vs_empty', "blend set ''"): BLEND_DOC,
             ('proof_not_content_bound', 'blend data mutated, proof untouched'): BLEND_DOC}
    for v in ('FOO', b.upper(), ' %s ' % b, b + '+x'):
        allow[('enum_and_spelling', 'blend string -> %r' % v)] = BLEND_DOC
    try:
        KB.assert_all_fail(passes, good, allow_surviving=allow, allow_not_applicable=MAN_NA)
        ok('known-bad catalogue: every manifest mutant refused (named allows only)', True)
    except Exception as e:
        ok('known-bad catalogue: every manifest mutant refused (named allows only)', False, str(e)[:1500])
    json.dump(good, open(mp, 'w'))


BLEND_DOC = 'manifest blend path is documentation of where the frames came from; identity is blend_sha256 (a moved/renamed blend with the same bytes draws the same frames); consumer: draft_core.py:465-474 manifest_problems compares blend_sha256 and never reads blend'
# not applicable (malformed_mixed_entries now APPLIES: the inputs list; its mutants are killed): the manifest is
# otherwise flat scalars plus one list of {kind,path,sha256} records (no duplicates, sides, timestamps, matrices,
# containers or extents), and evidence is the frames themselves, judged by frame_problems
MAN_NA = ['declared_evidence_skipped', 'duplicate_keep_last', 'one_side_only', 'identity_swap_count_preserving',
          'timestamp_value', 'matrix_improper', 'wrong_container', 'extent_vs_origin']


def _sim_blender(args):
    """Frames a Blender CLI run renders for draft_core.blender_frame_args: -f N renders N; -s S -e E -j J -a renders
    S, S+J, ... <= E (Blender frame Step)."""
    out, i, s, e, j = [], 0, None, None, 1
    while i < len(args):
        a = args[i]
        if a == '-f':
            out.append(int(args[i + 1])); i += 2
        elif a in ('-s', '-e', '-j'):
            v = int(args[i + 1]); i += 2
            s, e, j = (v, e, j) if a == '-s' else (s, v, j) if a == '-e' else (s, e, v)
        elif a == '-a':
            out += list(range(s, e + 1, j)); i += 1
        else:
            raise ValueError(a)
    return out


def test_steps(tmp):
    """H147: step 2/3/5 on a GLOBAL grid, off-grid chunk start renders its first frame, each frame held to the next
    rendered frame; step/percent recorded in the manifest, a change supersedes all frames."""
    import assemble_draft as A
    ok('default grid frames 1,4,7,10 for 1..12 (step 3)', D.render_frames({'start': 1, 'end': 12}) == [1, 4, 7, 10])
    for st in (2, 3, 5):
        for c in ({'id': 'c01', 'start': 1, 'end': 12}, {'id': 'c02', 'start': 8, 'end': 20}, {'id': 'c03', 'start': 21, 'end': 21},
                  {'id': 'c04', 'start': 22, 'end': 23}):
            rf = D.render_frames(c, st); hf = D.held_frames(c, st)
            grid = [f for f in range(c['start'], c['end'] + 1) if (f - 1) % st == 0]
            ok('step %d %d-%d: rendered = global grid + off-grid first frame' % (st, c['start'], c['end']),
               rf == sorted(set(grid) | {c['start']}), rf)
            ok('step %d %d-%d: Blender args render exactly those frames' % (st, c['start'], c['end']),
               _sim_blender(D.blender_frame_args(c, st)) == rf, D.blender_frame_args(c, st))
            ok('step %d %d-%d: every output frame holds the nearest earlier rendered frame, at most step times' %
               (st, c['start'], c['end']),
               len(hf) == c['end'] - c['start'] + 1 and all(h <= t and h in rf and t - h < st and
                                                           not any(h < r <= t for r in rf)
                                                           for t, h in zip(range(c['start'], c['end'] + 1), hf)), hf)
    # grid is global: two tilings of the same unit render the same grid frames (reusable later as final frames)
    a = set(D.render_frames({'start': 1, 'end': 30}, 3))
    b = set(D.render_frames({'start': 1, 'end': 14}, 3)) | set(D.render_frames({'start': 15, 'end': 30}, 3))
    ok('global grid: a chunk boundary adds only its own first frame, never shifts the grid', a <= b and b - a == {15}, (a, b))
    # end to end at step 3 with an off-grid chunk start (c02 starts at 8)
    root = os.path.join(tmp, 'steps', 'draft'); n = 20; os.makedirs(os.path.join(root, 'u9'))
    table = {'unit': 'u9', 'frames': n, 'chunks': [{'id': 'c01', 'start': 1, 'end': 7}, {'id': 'c02', 'start': 8, 'end': 20}]}
    json.dump(table, open(D.table_path(root, 'u9'), 'w'))
    blend = os.path.join(tmp, 'steps', 'u9.blend'); open(blend, 'wb').write(b'B')
    for c in table['chunks']:
        fo = D.chunk_folder(root, 'u9', c['id']); os.makedirs(fo); D.prep_chunk(fo, 'u9', c, blend); bind(fo, c, blend)
        for f in D.render_frames(c):
            open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, colour(f)))
    _m = json.load(open(os.path.join(fo, D.MANIFEST)))
    ok('manifest records step 3, percent 40, samples 1 (defaults)', (_m['step'], _m['percent'], _m['samples']) == (3, 40, 1), _m)
    wav = os.path.join(tmp, 'steps', 'u9.wav'); write_wav(wav, n / 30)
    out = os.path.join(tmp, 'steps', 'u9.mp4')
    r = A.main(['unit', '--root', root, '--unit', 'u9', '--frames', str(n), '--wav', wav, '--blend', blend, '--out', out])
    cols = frame_colours(out)
    want = D.held_frames(table['chunks'][0]) + D.held_frames(table['chunks'][1])
    near = lambda x, y: max(abs(p - q) for p, q in zip(x, y)) <= 6
    ok('step-3 unit draft: 20 frames, each the held grid frame (off-grid chunk start 8 shown at 8, 9)',
       r['frames'] == 20 and r['step'] == 3 and len(cols) == 20 and all(near(cols[i], colour(want[i])) for i in range(20)),
       (want, r.get('frames')))
    rc = A.main(['chunk', '--root', root, '--unit', 'u9', '--chunk', 'c02', '--frames', str(n), '--wav', wav, '--blend', blend,
                 '--out', os.path.join(tmp, 'steps', 'c02.mp4')])
    ok('step-3 chunk draft starting off-grid: 13 frames, audio = its window', rc['frames'] == 13 and
       abs(rc['audio_s'] - 13 / 30) <= 0.04, rc)
    # assembling with another step/percent than the frames were drawn with is refused by name
    msg = raises(lambda: A.main(['unit', '--root', root, '--unit', 'u9', '--frames', str(n), '--wav', wav, '--blend', blend,
                                 '--step', '2', '--out', out]))
    ok('assembly at step 2 of step-3 frames refused naming step', msg is not None and 'step' in msg, msg)
    msg = raises(lambda: A.main(['unit', '--root', root, '--unit', 'u9', '--frames', str(n), '--wav', wav, '--blend', blend,
                                 '--percent', '25', '--out', out]))
    ok('assembly at percent 25 of percent-40 frames refused naming percent', msg is not None and 'percent' in msg, msg)
    # manifest step change / percent change -> every frame superseded
    c2 = table['chunks'][1]; fo = D.chunk_folder(root, 'u9', 'c02')
    for st, pc, what in ((5, None, 'step 3 -> 5'), (None, 25, 'percent 40 -> 25')):
        D.prep_chunk(fo, 'u9', c2, blend); bind(fo, c2, blend)
        for f in D.render_frames(c2):
            if not os.path.exists(os.path.join(fo, D.PATTERN % f)):
                open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(DW, DH, colour(f)))
        r = D.prep_chunk(fo, 'u9', c2, blend, st, pc)
        left = [x for x in os.listdir(fo) if x.startswith('f_')]
        ok('manifest %s: every frame superseded, new manifest pending' % what, left == [] and r['moved'] != [] and
           json.load(open(os.path.join(fo, D.MANIFEST)))['inputs'] is None, (r, left))
        D.bind_inputs(fo, 'u9', 'c02', blend, D.collect_inputs(FakeData(), blend), st, pc)
        m = json.load(open(os.path.join(fo, D.MANIFEST)))
        ok('manifest %s recorded' % what, (m['step'], m['percent']) == (st or 3, pc or 40), m)
        ok('bind refuses a step/percent other than prep recorded (%s)' % what,
           raises_any(lambda: D.bind_inputs(fo, 'u9', 'c02', blend, D.collect_inputs(FakeData(), blend), 2, 50)))
    good = json.load(open(os.path.join(fo, D.MANIFEST)))
    for bad in (0, 11, True, 3.0, '3', None):
        json.dump(dict(good, step=bad), open(os.path.join(fo, D.MANIFEST), 'w'))
        ok('manifest step %r malformed -> refused' % (bad,), D.manifest_problems(fo, 'u9', c2, D.sha256_file(blend), 3, 25) != [])
    json.dump({k: v for k, v in good.items() if k != 'step'}, open(os.path.join(fo, D.MANIFEST), 'w'))
    ok('manifest without step (pre-H147) -> refused', D.manifest_problems(fo, 'u9', c2, D.sha256_file(blend), 3, 25) != [])
    # percent-25 frames: wrong-size (percent-50) frame refused by number
    json.dump(good, open(os.path.join(fo, D.MANIFEST), 'w'))
    for f in D.render_frames(c2, 3):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(png(320, 180, colour(f)))
    open(os.path.join(fo, D.PATTERN % 10), 'wb').write(png(640, 360, colour(10)))
    ok('percent-25 chunk: a 640x360 frame named', list(D.frame_problems(fo, c2, 3, 25)) == [10], D.frame_problems(fo, c2, 3, 25))


def test_py311():
    py = os.path.expanduser('~/workspace/tools/blender-4.3.2/4.3/python/bin/python3.11')
    if not os.path.exists(py):
        ok('Blender python3.11 present', False, py); return
    for f in ('draft_core.py', 'draft_preset.py', 'assemble_draft.py', 'film_gate.py', 'chunk_stills.py'):
        r = subprocess.run([py, '-c', 'import ast,sys; ast.parse(open(sys.argv[1]).read())', os.path.join(HERE, f)],
                           capture_output=True, text=True)
        ok('parses under Blender Python 3.11: ' + f, r.returncode == 0, r.stderr[-300:])
    r = subprocess.run(['bash', '-n', os.path.join(HERE, 'render_chunk.sh')], capture_output=True, text=True)
    ok('render_chunk.sh syntax', r.returncode == 0, r.stderr)
    src = open(os.path.join(HERE, 'render_chunk.sh')).read()
    ok('render_chunk takes the Blender slot lock and refuses when busy', 'blender.lock' in src and 'flock -n 9' in src)
    ok('render_chunk renders exactly draft_core blender-args (grid + off-grid start), step/percent passed through',
       'blender-args' in src and '$FARGS' in src and '--step "$STEP" --percent "$PCT" --samples "$SMP"' in src)
    ok('render_chunk exits on a refused preset (--python-exit-code)', '--python-exit-code' in src)
    ok('render_chunk calls film_gate draft (information only since KIT-BUILD-NO-CI-GATE) after the slot lock, before prep and Blender',
       -1 not in [src.find(x) for x in ('flock -n 9', 'python3 "$P/draft/film_gate.py" draft', 'draft_core.py prep', '$B -b')]
       and src.find('flock -n 9') < src.find('python3 "$P/draft/film_gate.py" draft') < src.find('draft_core.py prep') < src.find('$B -b'))
    ok('render_chunk prep and check bind frames to BLEND, step, percent and samples',
       src.count('--blend "$BLEND"') == 1 and src.count('--step "$STEP" --percent "$PCT" --samples "$SMP" --blend "$BLEND"') == 1
       and 'draft_core.py prep "$UNIT" "$CHUNK" --frames "$N"' in src)
    ok('render_chunk records draft-frames with NO command: film_gate builds the check from the manifest (KIT-BUILD-NO-CI-GATE-3)',
       src.rstrip().splitlines()[-1] == 'python3 draft/film_gate.py record "$UNIT" "$CHUNK" draft-frames'
       and 'draft_core.py check' not in src, src.rstrip().splitlines()[-1])
    ok('render_chunk default step/percent come from draft_core (no second copy)', 'D.DEFAULT_STEP' in src and
       "D.DRAFT_OVERRIDES['percent']" in src and 'D._samples(None)' in src)
    import re as _re
    defcmd = _re.search(r'DEF=(\$\(.*?\)) \|\| exit 2', src).group(1)
    r = subprocess.run(['bash', '-c', 'P=%s; echo %s' % (D.PROJECT, defcmd)], capture_output=True, text=True)
    ok('render_chunk default line yields exactly "3 40 1" (step/percent/samples)',
       r.stdout.strip() == '3 40 1', (r.stdout, r.stderr))
    pre = open(os.path.join(HERE, 'draft_preset.py')).read()
    ok('draft_preset sets cycles samples from the draft parameter and judges it', 'scene.cycles.samples = D._samples(samples)' in pre
       and 'D.preset_diff(render_preset.check(scene), percent, samples)' in pre)
    ok('draft_preset refuses when our path rule differs from bpy.path.abspath', 'D.abspath_mismatches(bpy.data, blend, bpy.path.abspath)' in pre)
    ok('kit/ untouched by draft code (no writes into kit)', 'open(' not in open(os.path.join(HERE, 'draft_preset.py')).read())


# ---------------- film gate. SYS-DRAFT-FILM-GATE (18:32 Dec 25) asked CI before Blender; KIT-BUILD-NO-CI-GATE (Hadi's
# yes 21:19 Dec 25, "Blender never waits on code tests") moved the one refusal to delivery. The fake ci.py modes below
# now prove that NO code-test state (failing, crashing, missing) stops a draft.
FAKE_CI = {
    'film_fail': "print('CI REPORT (does not block): 1 report-tier check(s) not PASS: roles-fix - file a job')\n"
                 "print('CI GATE REFUSED: film check not PASS: arrow-logic FAIL')\nraise SystemExit(1)\n",
    'report_fail_only': "print('CI REPORT (does not block): 3 report-tier check(s) not PASS: redo-chain, roles-fix, "
                        "staging-imports - file a job')\nprint('CI GATE OK: film checks PASS, fresh')\nraise SystemExit(0)\n",
    'ok': "print('CI GATE OK: film checks PASS, fresh')\n",
    'crash': "import nonexistent_module_xyz\n",
    'exit0_no_verdict': "print('hello')\n",
    'exit0_refused_line': "print('CI GATE REFUSED: film code changed')\n",
    'exit2': "raise SystemExit(2)\n",
    'signal': "import os, signal\nos.kill(os.getpid(), signal.SIGKILL)\n",
    'missing': None,
}


def _gate_tree(tmp, mode, real_core=False):
    """tmp/ws/projects/sz (copies of film_gate.py + render_chunk.sh, a fake or absent kit/ci.py) and
    tmp/ws/tools/blender-4.3.2/blender (fake: records its argv, never renders). Live ci.py is never touched."""
    ws = tempfile.mkdtemp(prefix='gate-%s%s-' % (mode, '-core' if real_core else ''), dir=tmp)   # fresh per case
    proj = os.path.join(ws, 'projects', 'sz')
    for d in ('draft', 'render-slot', 'kitci'):
        os.makedirs(os.path.join(proj, d), exist_ok=True)
    os.makedirs(os.path.join(ws, 'tools', 'blender-4.3.2'), exist_ok=True)
    for f in ('film_gate.py', 'render_chunk.sh'):
        shutil.copy(os.path.join(HERE, f), os.path.join(proj, 'draft', f))
    marker = os.path.join(ws, 'blender-ran')
    bl = os.path.join(ws, 'tools', 'blender-4.3.2', 'blender')
    open(bl, 'w').write('#!/bin/bash\necho "$@" > %s\nexit 0\n' % marker); os.chmod(bl, 0o755)
    if real_core:   # the real draft_core + CHUNKS.json, real kit and preview modules read-only through links
        shutil.copy(os.path.join(HERE, 'draft_core.py'), os.path.join(proj, 'draft', 'draft_core.py'))
        shutil.copy(os.path.join(HERE, 'CHUNKS.json'), os.path.join(proj, 'draft', 'CHUNKS.json'))
        # draft/u2/chunks.json does not exist in the live tree (Unit 2 drafts were never drawn through
        # render_chunk); derive it in the temp tree from CHUNKS.json's Unit 2 boundaries, schema validate_chunks
        u2 = [x for x in json.load(open(os.path.join(HERE, 'CHUNKS.json')))['units'] if x['unit'] == 2][0]
        os.makedirs(os.path.join(proj, 'draft', 'u2'))
        json.dump({'unit': 'u2', 'frames': u2['frames'], 'chunks': [
            {'id': 'c%02d' % (i + 1), 'start': c['frame_start'], 'end': c['frame_end']} for i, c in enumerate(u2['chunks'])]},
            open(os.path.join(proj, 'draft', 'u2', 'chunks.json'), 'w'))
        real = D.PROJECT
        os.makedirs(os.path.join(proj, 'unit2-build'), exist_ok=True)
        os.symlink(os.path.join(real, 'unit2-build', 'preview'), os.path.join(proj, 'unit2-build', 'preview'))
        kit = os.path.join(proj, 'kit'); os.makedirs(kit)
        for f in os.listdir(os.path.join(real, 'kit')):
            if f.endswith('.py') and f != 'ci.py':
                os.symlink(os.path.join(real, 'kit', f), os.path.join(kit, f))
    else:
        open(os.path.join(proj, 'draft', 'draft_core.py'), 'w').write(
            "import sys\nDEFAULT_STEP = 3\nDRAFT_OVERRIDES = {'percent': 40}\n"
            "def _samples(x):\n    return 1\n"
            "if __name__ == '__main__':\n"
            "    import os, json\n"
            "    open(__file__ + '.calls', 'a').write(' '.join(sys.argv[1:]) + '\\n')\n"
            "    print('-s 1 -e 4 -j 3 -a') if sys.argv[1] == 'blender-args' else None\n"
            "    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ''\n"
            "    if sys.argv[1] == 'prep':\n"
            "        os.makedirs(d, exist_ok=True); bl = os.path.abspath(sys.argv[sys.argv.index('--blend') + 1])\n"
            "        json.dump({'unit': sys.argv[2], 'chunk': sys.argv[3], 'start': 1, 'end': 12, 'percent': 40, 'step': 3,\n"
            "                   'samples': 1, 'blend': bl, 'blend_sha256': 'a' * 64, 'inputs': None}, open(os.path.join(d, 'manifest.json'), 'w'))\n"
            "        json.dump({'unit': sys.argv[2], 'frames': 12, 'chunks': [{'id': sys.argv[3], 'start': 1, 'end': 12}]},\n"
            "                  open(os.path.join(os.path.dirname(d), 'chunks.json'), 'w'))\n"
            "    if sys.argv[1] == 'check' and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'CHECK-FAILS')):\n"
            "        sys.exit(1)\n")
        os.makedirs(os.path.join(proj, 'kit'), exist_ok=True)
    if FAKE_CI.get(mode) is not None:
        open(os.path.join(proj, 'kit', 'ci.py'), 'w').write(FAKE_CI[mode])
    blend = os.path.join(proj, 'x.blend'); open(blend, 'wb').write(b'BLENDER-v403 fake')
    return proj, marker, blend


# Stub tools for the record/deliver tree (KIT-BUILD-NO-CI-GATE-3: required checks are BUILT by film_gate):
# draft_core.py exits with the rc in draft/RC-<unit>-<chunk> (default 0) and logs its argv;
# unit9-build/compare_gen_probe.py writes its --out proof (verdict from unit9-build/RC-<chunk>, default PASS) and exits
# 0/3; if unit9-build/TOUCH-DUMP exists it rewrites the GEN dump mid-run (a dump changing during the compare).
STUB_CORE = ('import sys, os\nh = os.path.dirname(os.path.abspath(__file__))\n'
             'open(os.path.join(h, "core-argv.log"), "a").write(" ".join(sys.argv[1:]) + "\\n")\n'
             'p = os.path.join(h, "RC-%s-%s" % (sys.argv[2], sys.argv[3]))\n'
             'sys.exit(int(open(p).read()) if os.path.exists(p) else 0)\n')
# KIT-BUILD-NO-CI-GATE-4: the stub compare is traced, so its test controls arrive in env U9_CTL (packed by _gate from
# the unit9-build control files), never as file reads; it reads its declarations unit9-build/spec/intended.json (a
# pinned input; land != 737 -> FAIL, the R2b shape) and the GEN/reference dumps; EXTRA names a file it also opens
# (unpinned-read known-bad), SPAWN starts a process, HARD-EXIT leaves via os._exit, NFAILS overrides n_fails.
STUB_COMPARE = ('import sys, os, json\nh = os.path.dirname(os.path.abspath(__file__))\na = sys.argv\n'
                'C = json.loads(os.environ.get("U9_CTL", "{}"))\n'
                'out = a[a.index("--out") + 1]; chunk = os.path.basename(os.path.dirname(out))\n'
                'rc = int(C.get("RC-" + chunk, 0))\n'
                'dd = a[1]; open(os.path.join(dd, "gen.mw.f32"), "rb").read(); open(os.path.join(dd, "ref.mw.f32"), "rb").read()\n'
                'decl = json.load(open(os.path.join(h, "spec", "intended.json")))\n'
                'rc = rc or (0 if decl.get("land") == 737 else 3)\n'
                'if "EXTRA" in C: open(C["EXTRA"], "rb").read()\n'
                'if "VANISH" in C:\n'
                '    v = os.path.join(h, "spec", "scratch.json"); open(v, "w").write("{}"); open(v).read(); os.remove(v)\n'
                'if "SPAWN" in C:\n'
                '    import subprocess; subprocess.run(["true"])\n'
                'if "EDIT-INPUT" in C:\n'
                '    json.dump({"land": 760}, open(os.path.join(h, "spec", "intended.json"), "w"))\n'
                'if "TOUCH-DUMP" in C:\n'
                '    open(os.path.join(h, "dump", "gen.mw.f32"), "ab").write(b"x")\n'
                'if "NO-PROOF" not in C:\n'
                '    v = C.get("PROOF-VERDICT", "PASS" if rc == 0 else "FAIL"); fr = json.loads(C.get("PROOF-FRAMES", "[1, 100]"))\n'
                '    pr = {"job": "U9-COMPARE", "verdict": v, "frames": fr, "n_fails": 0 if rc == 0 else 1}\n'
                '    if "NFAILS" in C: pr["n_fails"] = json.loads(C["NFAILS"])\n'
                '    if pr.get("n_fails") == "DROP": pr.pop("n_fails")\n'
                '    json.dump(pr, open(out, "w"))\n'
                'if "HARD-EXIT" in C:\n'
                '    sys.stdout.flush(); os._exit(rc)\n'
                'sys.exit(rc)\n')
CTL_FILES = ('EDIT-INPUT', 'VANISH', 'PROOF-VERDICT', 'PROOF-FRAMES', 'NO-PROOF', 'TOUCH-DUMP', 'EXTRA', 'SPAWN', 'HARD-EXIT', 'NFAILS')
GEN_SHA, REF_SHA = 'b' * 64, 'c' * 64
CHUNK_RANGE = {'c01': (1, 50), 'c02': (51, 100)}


# stub GEN data files (bytes, shape): sizes match the shapes as gen_proof_dump writes them
STUB_DATA = {'mw.f32': (b'gen' * 8, [2, 3]), 'col.f32': (b'col-data', [1, 2]), 'pres.u8': (b'pres', [4]), 'ch.f32': (b'ch-d', [1, 1])}


def _dump_head(lab, sha, seal=True):
    """A stub dump header as gen_proof_dump writes it since KIT-BUILD-NO-CI-GATE-4: shapes of its four data files,
    files_sha256 of each and head_sha256 over the header's own content (same canonical JSON as film_gate.head_digest)."""
    import hashlib
    h = {'sha256_before': sha, 'sha256_after': sha, 'frames': [1, 100], 'keys': ['a', 'b'],
         'shapes': {x: sh for x, (_, sh) in STUB_DATA.items()}}
    if seal:
        h['files_sha256'] = {'%s.%s' % (lab, x): hashlib.sha256(b if x != 'mw.f32' else lab.encode() * 8).hexdigest()
                             for x, (b, _) in STUB_DATA.items()}
        body = {k: v for k, v in h.items() if k not in ('files_sha256', 'head_sha256')}
        h['head_sha256'] = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return h


def _write_pin(proj, **change):
    import hashlib
    h = lambda p: hashlib.sha256(open(os.path.join(proj, p), 'rb').read()).hexdigest()
    pin = {'unit': 'u9', 'script': 'unit9-build/compare_gen_probe.py', 'script_sha256': h('unit9-build/compare_gen_probe.py'),
           'dump_dir': 'unit9-build/dump', 'gen_label': 'gen', 'ref_label': 'ref', 'ref_source_sha256': REF_SHA,
           'ref_files_sha256': {f: h('unit9-build/dump/' + f) for f in ('ref.json', 'ref.mw.f32')},
           'inputs_sha256': {'unit9-build/spec/intended.json': h('unit9-build/spec/intended.json')},
           'args': ['{dump_dir}', '--gen', '{gen}', '--ref', '{ref}', '--out', '{out}'], 'proof_job': 'U9-COMPARE'}
    pin.update(change)
    json.dump(pin, open(os.path.join(proj, 'draft', 'u9', 'compare.json'), 'w'))
    return pin


def _record_tree(tmp):
    """tmp/ws/projects/sz with a copy of film_gate.py, a stub draft_core.py, the u9 chunk table, a pinned stub GEN
    compare with stub GEN/reference dumps, and an empty locked-parts list; returns (proj, gate path)."""
    ws = tempfile.mkdtemp(prefix='deliver-', dir=tmp)
    proj = os.path.join(ws, 'projects', 'sz')
    for d in ('draft/u9', 'kit', 'unit9-build/dump', 'unit9-build/spec'):
        os.makedirs(os.path.join(proj, d))
    shutil.copy(os.path.join(HERE, 'film_gate.py'), os.path.join(proj, 'draft', 'film_gate.py'))
    shutil.copy(os.path.join(HERE, 'trace_open.py'), os.path.join(proj, 'draft', 'trace_open.py'))
    json.dump({'land': 737}, open(os.path.join(proj, 'unit9-build', 'spec', 'intended.json'), 'w'))
    open(os.path.join(proj, 'draft', 'draft_core.py'), 'w').write(STUB_CORE)
    open(os.path.join(proj, 'unit9-build', 'compare_gen_probe.py'), 'w').write(STUB_COMPARE)
    for lab, sha in (('gen', GEN_SHA), ('ref', REF_SHA)):
        open(os.path.join(proj, 'unit9-build', 'dump', lab + '.mw.f32'), 'wb').write(lab.encode() * 8)
        json.dump(_dump_head(lab, sha), open(os.path.join(proj, 'unit9-build', 'dump', lab + '.json'), 'w'))
    for x, (b, _) in STUB_DATA.items():
        if x != 'mw.f32':
            open(os.path.join(proj, 'unit9-build', 'dump', 'gen.' + x), 'wb').write(b)
    json.dump({'unit': 'u9', 'frames': 100, 'chunks': [{'id': c, 'start': s_, 'end': e_} for c, (s_, e_) in sorted(CHUNK_RANGE.items())]},
              open(os.path.join(proj, 'draft', 'u9', 'chunks.json'), 'w'))
    _write_pin(proj)
    json.dump({'parts': []}, open(os.path.join(proj, 'draft', 'locked-parts.json'), 'w'))
    return proj, os.path.join(proj, 'draft', 'film_gate.py')


def _chunk(proj, unit, cid, sha=GEN_SHA, **change):
    """The full draft_core manifest render_chunk.sh writes for this chunk (blend SHA defaults to the stub GEN dump's)."""
    d = os.path.join(proj, 'draft', unit, cid)
    os.makedirs(d, exist_ok=True)
    s_, e_ = CHUNK_RANGE.get(cid, (1, 50))
    m = {'unit': unit, 'chunk': cid, 'start': s_, 'end': e_, 'percent': 40, 'step': 3, 'samples': 1,
         'blend': os.path.join(proj, 'x.blend'), 'blend_sha256': sha, 'inputs': None}
    m.update(change)
    json.dump(m, open(os.path.join(d, 'manifest.json'), 'w'))
    return d


def _gate(g, *args, cwd=None):
    """Run film_gate; the stub compare's controls (unit9-build/RC-*, PROOF-*, ...) travel in env U9_CTL."""
    ub = os.path.join(os.path.dirname(os.path.dirname(g)), 'unit9-build')
    ctl = {}
    if os.path.isdir(ub):
        for f in os.listdir(ub):
            if f.startswith('RC-') or f in CTL_FILES:
                ctl[f] = open(os.path.join(ub, f)).read().strip()
    env = dict(os.environ, U9_CTL=json.dumps(ctl))
    return subprocess.run([sys.executable, g] + list(args), capture_output=True, text=True, timeout=120, cwd=cwd, env=env)


def _rec(g, unit, cid, name, passes):
    """Required checks: set the stub tool's rc, then `record UNIT CHUNK NAME` (no command). Extra: `-- python -c`."""
    proj = os.path.dirname(os.path.dirname(g))
    rc = 0 if passes else 3
    if name == 'draft-frames':
        open(os.path.join(proj, 'draft', 'RC-%s-%s' % (unit, cid)), 'w').write(str(rc))
        return _gate(g, 'record', unit, cid, name)
    if name == 'every-frame-compare':
        open(os.path.join(proj, 'unit%s-build' % unit[1:], 'RC-' + cid), 'w').write(str(rc))
        return _gate(g, 'record', unit, cid, name)
    return _gate(g, 'record', unit, cid, name, '--', sys.executable, '-c', 'raise SystemExit(%d)' % rc)


def _sha(path):
    import hashlib
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def _report(proj, name, rep):
    """A fake assembled MP4 + its report, bound by out_sha256 (joined: part_sha256 of each existing part)."""
    out = os.path.join(proj, 'out', name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(b'fake mp4 ' + name.encode())
    rep = dict(rep, out=out, out_sha256=_sha(out))
    if rep.get('kind') == 'joined' and 'part_sha256' not in rep:
        rep['part_sha256'] = [_sha(p) if os.path.isfile(str(p)) else '0' * 64 for p in rep.get('parts', [])]
    json.dump(rep, open(out + '.report.json', 'w'))
    return out


STUB_GATE = ('import sys, os, json\nh = os.path.dirname(os.path.abspath(__file__))\n'
             'ctl = json.load(open(os.path.join(h, "GATE-CTL.json")))\n'
             'a = sys.argv; jp = a[a.index("--json") + 1]\n'
             'json.dump(ctl["json"], open(jp, "w"))\n'
             'print("G11 FAIL stub"); sys.exit(ctl.get("rc", 1))\n')


def test_classified_gate(tmp):
    """U3-GATE-CLASSB-DELIVERY: a unit-gate G11-only FAIL delivers for Hadi's judgment only with a
    reviewed classification covering exactly the pairs a fresh gate run reports, all class B/C."""
    proj, g = _record_tree(tmp)
    _chunk(proj, 'u9', 'c01')
    open(os.path.join(proj, 'unit9-build', 'gate_u9_gen.py'), 'w').write(STUB_GATE)
    ctl = {'rc': 1, 'json': {'job': 'U9-GATE', 'verdict': 'FAIL',
                             'rows': [{'code': 'G9', 'ok': True, 'msg': 'hub ok'},
                                      {'code': 'G11', 'ok': False, 'msg': 'card clearance FAIL'}],
                             'flags': ['G11 Rim | a vs Map pin | c 2.0 px'],
                             'g11': {'failing': [{'card': 'Rim | a', 'point': 'Head | b', 'settled': None,
                                                  'moving': {'gap_px': -3.0, 'frame': 20}}],
                                     'flagged': [{'card': 'Rim | a', 'point': 'Map pin | c',
                                                  'gap_px': 2.0, 'frame': 21}]}}}
    ctlp = os.path.join(proj, 'unit9-build', 'GATE-CTL.json')
    json.dump(ctl, open(ctlp, 'w'))
    _rec(g, 'u9', 'c01', 'draft-frames', True); _rec(g, 'u9', 'c01', 'every-frame-compare', True)
    r = _gate(g, 'record', 'u9', 'c01', 'unit-gate', '--', 'python3', 'unit9-build/gate_u9_gen.py',
              '--dump-dir', 'unit9-build/dump', '--range', '1-50', '--blend', 'x.blend',
              '--json', 'unit9-build/gate.json')
    ok('classified gate: unit-gate FAIL recorded rc 1', r.returncode == 1, (r.returncode, r.stderr))
    out = _report(proj, 'u9-c01-classb.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01',
                                              'blend_sha256': GEN_SHA})
    dest = os.path.join(proj, 'delivered', 'u9-c01-classb.mp4')
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver unit-gate FAIL, no classification record: refused naming it, nothing copied',
       r.returncode == 4 and 'no classification record' in r.stderr and not os.path.exists(dest), r.stderr)
    pairs = [{'card': 'Rim | a', 'point': 'Head | b', 'class': 'B', 'reason': 'transient fly-over'},
             {'card': 'Rim | a', 'point': 'Map pin | c', 'class': 'C', 'reason': 'clearance only'}]
    pp = os.path.join(proj, 'pairs.json')
    def classify(pl):
        json.dump({'pairs': pl}, open(pp, 'w'))
        return _gate(g, 'classify', 'u9', 'c01', '--by', 'U9-CLEARANCE', '--review', 'REV-U9-CLEARANCE',
                     '--pairs', pp)
    r = classify(pairs[:1])
    ok('classify, a failing/flagged pair missing: refused naming the unclassified pair',
       r.returncode == 4 and 'unclassified pair Rim | a vs Map pin | c' in r.stderr, r.stderr)
    r = classify([dict(pairs[0], **{'class': 'A'}), pairs[1]])
    ok('classify, class A present: refused naming it',
       r.returncode == 4 and 'is class A' in r.stderr, r.stderr)
    r = classify([pairs[0], dict(pairs[1], **{'class': 'B'})])
    ok('classify, clearance-only pair labelled B: refused',
       r.returncode == 4 and 'clearance-only' in r.stderr, r.stderr)
    r = classify(pairs + [{'card': 'Rim | z', 'point': 'Head | b', 'class': 'B', 'reason': 'invented'}])
    ok('classify, pair the gate does not report: refused naming it',
       r.returncode == 4 and 'not a pair the gate reports' in r.stderr, r.stderr)
    r = classify(pairs)
    ok('classify, exact B/C coverage: recorded, note carries FAIL + pending judgment',
       r.returncode == 0 and 'unit-gate FAIL (G11) delivered for Hadi judgment: 1 class B + 1 class C' in r.stdout
       and 'pending-hadi' in r.stdout, (r.returncode, r.stdout, r.stderr))
    r = _gate(g, 'deliver', out + '.report.json', dest)
    last = json.loads(open(os.path.join(proj, 'draft', 'film-gate-log.jsonl')).read().splitlines()[-1])
    ok('deliver classified unit-gate FAIL: admitted, report + log carry FAIL/classification/pending',
       r.returncode == 0 and os.path.exists(dest) and 'FILM GATE CLASSIFIED FAIL' in r.stdout
       and 'pending-hadi' in r.stdout and last.get('classified_fails'), (r.returncode, r.stdout, r.stderr, last))
    os.remove(dest)
    recp = os.path.join(proj, 'draft', 'u9', 'c01', 'gate-classification.json')
    rec = json.load(open(recp)); rec['chunk'] = 'c02'; json.dump(rec, open(recp, 'w'))
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, classification record for the wrong chunk: refused naming it',
       r.returncode == 4 and 'record for another chunk' in r.stderr and not os.path.exists(dest), r.stderr)
    rec['chunk'] = 'c01'; json.dump(rec, open(recp, 'w'))
    ctl['json']['rows'][0]['ok'] = False; json.dump(ctl, open(ctlp, 'w'))
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, another gate row also FAILs on re-judgement: refused naming it',
       r.returncode == 4 and 'row G9 also FAILs' in r.stderr and not os.path.exists(dest), r.stderr)
    ctl['json']['rows'][0]['ok'] = True; json.dump(ctl, open(ctlp, 'w'))
    with open(os.path.join(proj, 'unit9-build', 'gate_u9_gen.py'), 'a') as f:
        f.write('# edited after classification\n')
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, gate script edited after classification: refused, reclassify',
       r.returncode == 4 and 'edited after classification' in r.stderr and not os.path.exists(dest), r.stderr)


def test_film_gate(tmp):
    import importlib.util
    spec = importlib.util.spec_from_file_location('film_gate_t', os.path.join(HERE, 'film_gate.py'))
    G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
    src = open(os.path.join(HERE, 'film_gate.py')).read()
    ok('gate: no bypass flag or environment override', 'os.environ' not in src and 'getenv' not in src and '--force' not in src
       and '--skip' not in src and '--bypass' not in src)
    ok('gate: draft/still never run kit/ci.py (Blender never waits on code tests)', "'--require'" not in src and 'subprocess.run([sys.executable, CI' not in src)
    ok('gate: required film checks are draft-frames + every-frame-compare', G.REQUIRED == ('draft-frames', 'every-frame-compare'), G.REQUIRED)
    ok('gate: ci_info on a missing ci-last.json is information, never a verdict',
       'information only' in G.ci_info(os.path.join(tmp, 'nope.json')))
    # every code-test state (film FAIL, crash, missing, signal...) -> render_chunk proceeds: Blender + prep + frame check
    for mode in ('film_fail', 'report_fail_only', 'ok', 'crash', 'exit0_no_verdict', 'exit0_refused_line', 'exit2',
                 'signal', 'missing'):
        proj, marker, blend = _gate_tree(tmp, mode)
        r = subprocess.run(['bash', os.path.join(proj, 'draft', 'render_chunk.sh'), 'u9', 'c01', blend, '12'],
                           capture_output=True, text=True, timeout=120)
        calls = open(os.path.join(proj, 'draft', 'draft_core.py.calls')).read() if os.path.exists(
            os.path.join(proj, 'draft', 'draft_core.py.calls')) else ''
        logp = os.path.join(proj, 'draft', 'film-gate-log.jsonl')
        recs = [json.loads(l) for l in open(logp).read().splitlines()] if os.path.exists(logp) else []
        fc = os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json')
        chk = json.load(open(fc))['checks'] if os.path.exists(fc) else {}
        ok('render_chunk, code tests %s: Blender ran, prep + frame check ran, exit 0' % mode,
           os.path.exists(marker) and 'prep u9 c01' in calls and 'check u9 c01' in calls and r.returncode == 0,
           (r.returncode, calls, r.stdout[-300:], r.stderr[-300:]))
        ok('render_chunk, code tests %s: gate logged ADMIT (information only), draft-frames PASS recorded beside the draft' % mode,
           any(x.get('entry') == 'draft' and x.get('verdict') == 'ADMIT' and 'information only' in x.get('reason', '') for x in recs)
           and chk.get('draft-frames', {}).get('verdict') == 'PASS' and chk['draft-frames'].get('blend_sha256') == 'a' * 64,
           (recs, chk))
    # the frame check failing is recorded FAIL and render_chunk exits non-zero
    proj, marker, blend = _gate_tree(tmp, 'ok'); open(os.path.join(proj, 'draft', 'CHECK-FAILS'), 'w').close()
    r = subprocess.run(['bash', os.path.join(proj, 'draft', 'render_chunk.sh'), 'u9', 'c01', blend, '12'],
                       capture_output=True, text=True, timeout=120)
    chk = json.load(open(os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json')))['checks']
    ok('render_chunk, frame check fails: recorded FAIL beside the draft, exit non-zero',
       r.returncode != 0 and chk['draft-frames']['verdict'] == 'FAIL', (r.returncode, chk))
    # film_gate.py itself missing -> render_chunk refuses (python3 exit 2 -> 4), no Blender
    proj, marker, blend = _gate_tree(tmp, 'ok'); os.remove(os.path.join(proj, 'draft', 'film_gate.py'))
    r = subprocess.run(['bash', os.path.join(proj, 'draft', 'render_chunk.sh'), 'u9', 'c01', blend, '12'],
                       capture_output=True, text=True, timeout=120)
    ok('render_chunk with film_gate.py deleted: exit 4, no Blender', r.returncode == 4 and not os.path.exists(marker), (r.returncode, r.stderr[-200:]))
    # busy slot still answers SLOT BUSY (3) before the gate
    proj, marker, blend = _gate_tree(tmp, 'film_fail')
    lk = os.path.join(proj, 'render-slot', 'blender.lock')
    r = subprocess.run(['flock', lk, 'bash', os.path.join(proj, 'draft', 'render_chunk.sh'), 'u9', 'c01', blend, '12'],
                       capture_output=True, text=True, timeout=120)
    ok('render_chunk with slot held: SLOT BUSY exit 3 before the gate', r.returncode == 3 and 'SLOT BUSY' in r.stdout
       and not os.path.exists(os.path.join(proj, 'draft', 'film-gate-log.jsonl')), (r.returncode, r.stdout[-200:]))
    # Unit 2 draft path dry run with REAL draft_core + CHUNKS.json, fake Blender: whatever the code tests say,
    # Blender gets exactly the real u2 c01 frame args.
    for mode in ('ok', 'film_fail'):
        proj, marker, blend = _gate_tree(tmp, mode, real_core=True)
        real_args = subprocess.run([sys.executable, os.path.join(proj, 'draft', 'draft_core.py'), 'blender-args', 'u2',
                                    'c01', '--frames', '2748', '--step', '3'], cwd=proj, capture_output=True, text=True).stdout.strip()
        r = subprocess.run(['bash', os.path.join(proj, 'draft', 'render_chunk.sh'), 'u2', 'c01', blend, '2748'],
                           capture_output=True, text=True, timeout=300)
        got = open(marker).read() if os.path.exists(marker) else ''
        ok('Unit 2 dry run (real draft_core, u2 c01), code tests %s: Blender called with the real frame args + draft params' % mode,
           real_args != '' and real_args in got and '--step 3 --percent 40 --samples 1' in got and '-P draft/draft_preset.py' in got,
           (real_args[:80], got[:300], r.stdout[-300:], r.stderr[-300:]))
    # chunk stills: the printed command still starts with film_gate still, which now admits whatever CI says
    import chunk_stills as CS
    still, cmd = CS.render_command(9, 'U9-C1', 7, 'x.blend')
    ok('chunk_stills command starts with film_gate still u9 U9-C1 && before mkdir/flock/Blender',
       cmd.startswith('python3 %s still u9 U9-C1 && mkdir -p ' % os.path.join(CS.PROJECT, 'draft', 'film_gate.py'))
       and cmd.index('film_gate.py') < cmd.index('flock -n') < cmd.index(CS.BLENDER + ' -b'), cmd[:200])
    proj, marker, blend = _gate_tree(tmp, 'film_fail')
    gcmd = cmd.split(' && ')[0].replace(os.path.join(CS.PROJECT, 'draft', 'film_gate.py'), os.path.join(proj, 'draft', 'film_gate.py'))
    r = subprocess.run(['bash', '-c', gcmd + ' && touch ' + marker], capture_output=True, text=True, timeout=120)
    ok('chunk_stills gate part, code tests failing: chain continues (exit 0), next step runs',
       r.returncode == 0 and os.path.exists(marker), (r.returncode, r.stderr[-200:]))

    # ---- record + deliver: the one refusal, at delivery
    proj, g = _record_tree(tmp)
    r = _rec(g, 'u9', 'c01', 'draft-frames', True)
    ok('record with no manifest (chunk never drawn): refused 4 by name', r.returncode == 4 and 'never drawn' in r.stderr, (r.returncode, r.stderr))
    _chunk(proj, 'u9', 'c01')
    r = _gate(g, 'record', 'u9', 'c01', 'Bad Name', '--', 'true')
    ok('record with a malformed check name: refused 4', r.returncode == 4, r.stderr)
    r = _gate(g, 'record', 'u9', 'c01', 'unit-gate', '--')
    ok('record of an extra check with no command: refused 4', r.returncode == 4, r.stderr)
    r = _rec(g, 'u9', 'c01', 'every-frame-compare', False)
    ok('record of a failing check: exit = check rc (3), verdict FAIL written', r.returncode == 3 and
       json.load(open(os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json')))['checks']['every-frame-compare']['verdict'] == 'FAIL', r)
    _rec(g, 'u9', 'c01', 'draft-frames', True)
    out = _report(proj, 'u9-c01.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01', 'blend_sha256': 'b' * 64})
    dest = os.path.join(proj, 'delivered', 'u9-c01.mp4')
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, every-frame-compare FAIL: refused 4 naming the check, nothing copied',
       r.returncode == 4 and 'film check every-frame-compare FAIL' in r.stderr and not os.path.exists(dest), (r.returncode, r.stderr))
    os.remove(os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json'))
    _rec(g, 'u9', 'c01', 'draft-frames', True)
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, every-frame-compare never recorded: refused naming the missing required check',
       r.returncode == 4 and 'required film check every-frame-compare not recorded' in r.stderr and not os.path.exists(dest), r.stderr)
    _rec(g, 'u9', 'c01', 'every-frame-compare', True)
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, both required PASS on the current manifest: admitted, file copied byte-identical',
       r.returncode == 0 and os.path.exists(dest) and open(dest, 'rb').read() == open(out, 'rb').read(), (r.returncode, r.stderr))
    last = json.loads(open(os.path.join(proj, 'draft', 'film-gate-log.jsonl')).read().splitlines()[-1])
    ok('deliver admission logged with the delivered SHA-256', last.get('entry') == 'deliver' and last.get('verdict') == 'ADMIT'
       and len(last.get('sha256', '')) == 64, last)
    os.remove(dest)
    _rec(g, 'u9', 'c01', 'unit-gate', False)
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, an extra recorded film check FAILED (required ones PASS): refused naming it',
       r.returncode == 4 and 'film check unit-gate FAIL' in r.stderr and not os.path.exists(dest), r.stderr)
    _rec(g, 'u9', 'c01', 'unit-gate', True)
    _chunk(proj, 'u9', 'c01', sha='b' * 64)   # re-written manifest (new draft) with same blend: content identical
    _chunk(proj, 'u9', 'c01', step=2)   # re-drawn at another step: manifest file and the built draft-frames argv change
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, chunk re-drawn after its checks passed (manifest changed): refused, PASS belongs to an older draft',
       r.returncode == 4 and 'older draft' in r.stderr and not os.path.exists(dest), r.stderr)
    for n in ('draft-frames', 'every-frame-compare', 'unit-gate'):
        _rec(g, 'u9', 'c01', n, True)
    out2 = _report(proj, 'u9-c01-otherblend.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01', 'blend_sha256': 'c' * 64})
    r = _gate(g, 'deliver', out2 + '.report.json', dest)
    ok('deliver, report assembled from a different blend than the frames: refused', r.returncode == 4 and 'assembled from blend' in r.stderr, r.stderr)
    open(os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json'), 'w').write('{not json')
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, corrupt film-checks.json: refused', r.returncode == 4 and 'unreadable' in r.stderr, r.stderr)
    for n in ('draft-frames', 'every-frame-compare'):
        _rec(g, 'u9', 'c01', n, True)
    # unit report: c01 passes, c02 drawn but compare failed
    _chunk(proj, 'u9', 'c02')
    _rec(g, 'u9', 'c02', 'draft-frames', True); _rec(g, 'u9', 'c02', 'every-frame-compare', False)
    uout = _report(proj, 'u9-unit.mp4', {'kind': 'unit', 'unit': 'u9', 'chunks': ['c01', 'c02'], 'blend_sha256': 'b' * 64,
                                         'chunk_blend_sha256': {'c01': 'b' * 64, 'c02': 'b' * 64}})
    r = _gate(g, 'deliver', uout + '.report.json', dest)
    ok('deliver unit, one chunk (c02) failed its compare: refused naming u9 c02 only',
       r.returncode == 4 and 'u9 c02: film check every-frame-compare FAIL' in r.stderr and 'u9 c01:' not in r.stderr, r.stderr)
    # joined: earlier locked part (no draft report) + this unit's draft
    locked = os.path.join(proj, 'locked', 'Units-01-02.mp4'); os.makedirs(os.path.dirname(locked)); open(locked, 'wb').write(b'locked')
    json.dump({'parts': [{'name': 'Units 1-2 locked', 'sha256': _sha(locked)}]},
              open(os.path.join(proj, 'draft', 'locked-parts.json'), 'w'))
    jout = _report(proj, 'joined.mp4', {'kind': 'joined', 'parts': [locked, uout], 'audio': 'a.wav'})
    r = _gate(g, 'deliver', jout + '.report.json', dest)
    ok('deliver joined, its draft part has a failed chunk: refused', r.returncode == 4 and 'u9 c02' in r.stderr, r.stderr)
    _rec(g, 'u9', 'c02', 'every-frame-compare', True)
    r = _gate(g, 'deliver', jout + '.report.json', dest)
    ok('deliver joined, all draft chunks PASS: admitted; the locked part matched by SHA-256 and named',
       r.returncode == 0 and os.path.exists(dest) and 'locked: Units 1-2 locked' in r.stdout and 'Units-01-02.mp4' in r.stdout, (r.returncode, r.stdout, r.stderr))
    os.remove(dest)
    j2 = _report(proj, 'joined-locked-only.mp4', {'kind': 'joined', 'parts': [locked], 'audio': 'a.wav'})
    r = _gate(g, 'deliver', j2 + '.report.json', dest)
    ok('deliver joined with no draft part at all: refused (nothing to judge)', r.returncode == 4 and 'nothing to judge' in r.stderr, r.stderr)
    r = _gate(g, 'deliver', uout, dest)
    ok('deliver given the mp4 instead of its .report.json: refused 4', r.returncode == 4, r.stderr)
    r = _gate(g, 'bogus', 'x')
    ok('unknown entry: usage, exit 4', r.returncode == 4 and 'usage' in r.stderr, r.stderr)
    test_classified_gate(tmp)
    test_delivery_binding(tmp)
    test_required_built(tmp)
    test_split_ref_compare(tmp)
    test_chunk_pin(tmp)
    test_assemble_binding(tmp)
    test_retime_record(tmp)


def test_delivery_binding(tmp):
    """KIT-BUILD-NO-CI-GATE-2: deliver judges the exact bytes it copies and every part in them (reviewer probes
    T6-T10 of work/rev-no-ci-gate/bypass_probes.sh, plus the forms around them)."""
    proj, g = _record_tree(tmp)
    _chunk(proj, 'u9', 'c01')
    fc = os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json')
    # required checks only count when run by their real tool
    # required checks take NO caller command (round 3): any command for them is refused before it runs
    for name, cmd in (('every-frame-compare', ['true']), ('every-frame-compare', [sys.executable, '-c', 'pass']),
                      ('draft-frames', [sys.executable, 'draft/draft_core.py', 'check', 'u9', 'c01', '--help']),
                      ('draft-frames', [sys.executable, 'draft/draft_core.py', 'check', 'u9', 'c01', '--root', '/tmp']),
                      ('every-frame-compare', [sys.executable, 'unit9-build/compare_gen_probe.py', '--selftest'])):
        r = _gate(g, 'record', 'u9', 'c01', name, '--', *cmd)
        ok('record %s with a caller command %r: refused 4 (takes no command), nothing written' % (name, ' '.join(cmd[-3:])),
           r.returncode == 4 and 'takes no command' in r.stderr and not os.path.exists(fc), (r.returncode, r.stderr))
    os.symlink(os.path.join(proj, 'unit9-build', 'compare_gen_probe.py'), os.path.join(proj, 'unit9-build', 'compare_gen_link.py'))
    _write_pin(proj, script='unit9-build/compare_gen_link.py')
    r = _gate(g, 'record', 'u9', 'c01', 'every-frame-compare')
    ok('record every-frame-compare with a pin naming a symlinked compare script: refused 4', r.returncode == 4
       and 'not a regular' in r.stderr and not os.path.exists(fc), r.stderr)
    _write_pin(proj)
    for n in ('draft-frames', 'every-frame-compare'):
        r = _rec(g, 'u9', 'c01', n, True)
        ok('record %s built by film_gate: PASS (rc 0)' % n, r.returncode == 0, (r.returncode, r.stderr))
    out = _report(proj, 'c01.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01', 'blend_sha256': 'b' * 64})
    dest = os.path.join(proj, 'delivered', 'a.mp4')
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('T4 deliver chunk, both required PASS by real tools: admitted byte-identical',
       r.returncode == 0 and open(dest, 'rb').read() == open(out, 'rb').read(), (r.returncode, r.stderr)); os.remove(dest)
    # hand-written record that claims PASS for a required check run by `true`
    d = json.load(open(fc)); d['checks']['every-frame-compare']['cmd'] = ['true']; json.dump(d, open(fc, 'w'))
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, film-checks.json says every-frame-compare PASS via `true`: refused, not film_gate own run',
       r.returncode == 4 and 'not film_gate own run' in r.stderr and not os.path.exists(dest), r.stderr)
    _rec(g, 'u9', 'c01', 'every-frame-compare', True)
    # T6: the MP4 beside a passing report is not the picture that report judged
    open(out, 'wb').write(b'FAILINGPICTURE')
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('T6 deliver, MP4 replaced under a passing report: refused (SHA-256 differs), nothing copied',
       r.returncode == 4 and 'not the picture its report judged' in r.stderr and not os.path.exists(dest), r.stderr)
    out = _report(proj, 'c01.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01', 'blend_sha256': 'b' * 64})
    rp = json.load(open(out + '.report.json')); del rp['out_sha256']; json.dump(rp, open(out + '.report.json', 'w'))
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, report with no out_sha256 (old assembler): refused, re-assemble', r.returncode == 4 and 'out_sha256' in r.stderr, r.stderr)
    out = _report(proj, 'c01.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01', 'blend_sha256': 'b' * 64})
    # T9: no blend binding; unit report with no per-chunk binding
    n = _report(proj, 'n.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01'})
    r = _gate(g, 'deliver', n + '.report.json', dest)
    ok('T9 deliver, chunk report without blend_sha256: refused naming blend binding', r.returncode == 4 and 'blend binding' in r.stderr, r.stderr)
    un = _report(proj, 'un.mp4', {'kind': 'unit', 'unit': 'u9', 'chunks': ['c01'], 'blend_sha256': 'b' * 64})
    r = _gate(g, 'deliver', un + '.report.json', dest)
    ok('deliver, unit report without chunk_blend_sha256: refused', r.returncode == 4 and 'chunk_blend_sha256' in r.stderr, r.stderr)
    # T10: names that are paths
    xdir = os.path.join(proj, 'x', 'c01'); os.makedirs(xdir)
    shutil.copy(os.path.join(proj, 'draft', 'u9', 'c01', 'manifest.json'), xdir); shutil.copy(fc, xdir)
    for u, c in (('../x', 'c01'), ('u9', '../c01'), ('U9', 'c01'), ('', 'c01'), ('-u9', 'c01')):
        p_ = _report(proj, 'p.mp4', {'kind': 'chunk', 'unit': u, 'chunk': c, 'blend_sha256': 'b' * 64})
        r = _gate(g, 'deliver', p_ + '.report.json', dest)
        ok('T10 deliver, unit/chunk %r/%r: refused by name rule' % (u, c), r.returncode == 4 and 'names must be' in r.stderr, r.stderr)
    r = _gate(g, 'record', '../x', 'c01', 'unit-gate', '--', sys.executable, '-c', 'pass')
    ok('record with unit ../x: refused 4', r.returncode == 4, r.stderr)
    # joined films: T7 / T8 and the forms around them
    _chunk(proj, 'u9', 'c02'); _rec(g, 'u9', 'c02', 'draft-frames', True); _rec(g, 'u9', 'c02', 'every-frame-compare', False)
    c02 = _report(proj, 'c02.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c02', 'blend_sha256': 'b' * 64})
    os.remove(c02 + '.report.json')
    j = _report(proj, 'j.mp4', {'kind': 'joined', 'parts': [out, c02]})
    r = _gate(g, 'deliver', j + '.report.json', dest)
    ok('T7 deliver joined, failing chunk with its report deleted: refused, not a recorded locked deliverable',
       r.returncode == 4 and 'not a recorded locked deliverable' in r.stderr and not os.path.exists(dest), r.stderr)
    rel = _report(proj, 'rel.mp4', {'kind': 'joined', 'parts': ['out/c01.mp4'], 'part_sha256': [_sha(out)]})
    r = _gate(g, 'deliver', rel + '.report.json', dest)
    ok('deliver joined with a relative part path: refused naming it', r.returncode == 4 and 'not an absolute path' in r.stderr, r.stderr)
    ab = _report(proj, 'ab.mp4', {'kind': 'joined', 'parts': [out]})
    r = _gate(g, 'deliver', ab + '.report.json', dest, cwd='/')
    ok('T8 deliver joined (absolute parts) from another cwd: admitted', r.returncode == 0 and os.path.exists(dest), (r.returncode, r.stderr))
    os.remove(dest)
    locked = os.path.join(proj, 'locked.mp4'); open(locked, 'wb').write(b'locked unit')
    lj = _report(proj, 'lj.mp4', {'kind': 'joined', 'parts': [locked, out]})
    r = _gate(g, 'deliver', lj + '.report.json', dest)
    ok('deliver joined, a no-report part absent from locked-parts.json: refused', r.returncode == 4 and 'not a recorded locked deliverable' in r.stderr, r.stderr)
    json.dump({'parts': [{'name': 'Unit 1 GEN', 'sha256': _sha(locked)}]}, open(os.path.join(proj, 'draft', 'locked-parts.json'), 'w'))
    r = _gate(g, 'deliver', lj + '.report.json', dest)
    ok('deliver joined, the no-report part matches a locked deliverable by SHA-256: admitted, named as locked',
       r.returncode == 0 and 'locked: Unit 1 GEN' in r.stdout, (r.returncode, r.stdout, r.stderr)); os.remove(dest)
    open(locked, 'wb').write(b'locked unit, edited')
    r = _gate(g, 'deliver', lj + '.report.json', dest)
    ok('deliver joined, a part changed after the joined film was assembled: refused', r.returncode == 4 and 'changed after' in r.stderr, r.stderr)
    lj2 = _report(proj, 'lj2.mp4', {'kind': 'joined', 'parts': [locked, out]})
    r = _gate(g, 'deliver', lj2 + '.report.json', dest)
    ok('deliver joined, same path but new bytes not in locked-parts.json: refused (locked is by SHA-256, never by path)',
       r.returncode == 4 and 'not a recorded locked deliverable' in r.stderr, r.stderr)
    open(os.path.join(proj, 'draft', 'locked-parts.json'), 'w').write('{bad')
    r = _gate(g, 'deliver', lj2 + '.report.json', dest)
    ok('deliver joined with locked-parts.json corrupt: refused naming it', r.returncode == 4 and 'locked-parts.json unreadable' in r.stderr, r.stderr)
    nps = _report(proj, 'nps.mp4', {'kind': 'joined', 'parts': [out], 'part_sha256': None})
    r = _gate(g, 'deliver', nps + '.report.json', dest)
    ok('deliver joined with no part_sha256: refused', r.returncode == 4 and 'part_sha256' in r.stderr, r.stderr)
    # the real locked list matches the real locked files
    real = json.load(open(os.path.join(HERE, 'locked-parts.json')))['parts']
    ok('real locked-parts.json: Unit 1 GEN + Unit 2 draft preview, each SHA-256 matches its file',
       len(real) == 2 and all(os.path.isfile(p['path']) and _sha(p['path']) == p['sha256'] for p in real),
       [(p['name'], p['path']) for p in real])


def test_required_built(tmp):
    """KIT-BUILD-NO-CI-GATE-3 (REV-KIT-BUILD-NO-CI-GATE-2 known-bads): required checks are built by film_gate, never
    taken from the caller; every-frame-compare runs the per-unit pin and counts only its own proof for THIS chunk."""
    proj, g = _record_tree(tmp)
    folder = _chunk(proj, 'u9', 'c01')
    fc = os.path.join(folder, 'film-checks.json')
    pin_p = os.path.join(proj, 'draft', 'u9', 'compare.json')
    def compare(label, *frag, change=None, manifest=None, setup=None, teardown=None):
        if change is not None:
            _write_pin(proj, **change)
        if manifest is not None:
            _chunk(proj, 'u9', 'c01', **manifest)
        if setup:
            setup()
        if os.path.exists(fc):
            os.remove(fc)
        r = _gate(g, 'record', 'u9', 'c01', 'every-frame-compare')
        written = json.load(open(fc))['checks'].get('every-frame-compare', {}).get('verdict') if os.path.exists(fc) else None
        ok('compare known-bad %s: refused/failed by name, no PASS written' % label,
           r.returncode != 0 and written != 'PASS' and all(f in r.stderr + r.stdout for f in frag), (r.returncode, written, r.stderr[-300:], r.stdout[-300:]))
        if teardown:
            teardown()
        _write_pin(proj); _chunk(proj, 'u9', 'c01')
    # draft-frames: built argv = manifest + table, default root (no --root), this chunk's blend
    r = _gate(g, 'record', 'u9', 'c01', 'draft-frames')
    argv = open(os.path.join(proj, 'draft', 'core-argv.log')).read().split()
    ok('draft-frames built by film_gate: check u9 c01 --frames 100 --step 3 --percent 40 --samples 1 --blend <manifest blend>, no --root/--help',
       r.returncode == 0 and argv == ['check', 'u9', 'c01', '--frames', '100', '--step', '3', '--percent', '40', '--samples', '1',
                                      '--blend', os.path.join(proj, 'x.blend')], (r.returncode, argv, r.stderr))
    json.dump({'unit': 'u9', 'chunk': 'c01'}, open(os.path.join(folder, 'manifest.json'), 'w'))
    r = _gate(g, 'record', 'u9', 'c01', 'draft-frames')
    ok('draft-frames with a manifest that is not draft_core\'s full shape: refused 4', r.returncode == 4 and 'manifest' in r.stderr, r.stderr)
    _chunk(proj, 'u9', 'c01', chunk='c02')
    r = _gate(g, 'record', 'u9', 'c01', 'draft-frames')
    ok('draft-frames with a manifest naming another chunk: refused 4', r.returncode == 4 and "not u9 c01" in r.stderr, r.stderr)
    _chunk(proj, 'u9', 'c01')
    # every-frame-compare known-bads
    compare('pin args --selftest', "'--selftest' not allowed", change={'args': ['--selftest', '--out', '{out}']})
    compare('pin args --help', "'--help' not allowed", change={'args': ['{dump_dir}', '--help', '--out', '{out}']})
    compare('pin args unknown placeholder', 'placeholder', change={'args': ['{root}', '--out', '{out}']})
    compare('pin args without --out {out}', '--out {out}', change={'args': ['{dump_dir}']})
    compare('reference against itself (gen label = ref label)', 'gen_label == ref_label', change={'gen_label': 'ref'})
    compare('chunk drawn from the reference blend', 'against itself', manifest={'blend_sha256': REF_SHA})
    import hashlib
    shutil.copy(os.path.join(proj, 'unit9-build', 'compare_gen_probe.py'), os.path.join(proj, 'unit9-build', 'compare_extras2.py'))
    compare('compare_extras2.py pinned', 'not a regular unit9-build/compare_gen_', change={'script': 'unit9-build/compare_extras2.py',
            'script_sha256': hashlib.sha256(open(os.path.join(proj, 'unit9-build', 'compare_extras2.py'), 'rb').read()).hexdigest()})
    os.makedirs(os.path.join(proj, 'unit8-build'))
    shutil.copy(os.path.join(proj, 'unit9-build', 'compare_gen_probe.py'), os.path.join(proj, 'unit8-build', 'compare_gen_probe.py'))
    compare('another unit\'s compare script', 'not a regular unit9-build', change={'script': 'unit8-build/compare_gen_probe.py'})
    compare('proof from another blend (GEN dump of another blend)', 'proof from another blend', manifest={'blend_sha256': 'e' * 64})
    compare('chunk frames not covered by the dumps', 'dump frames [1, 100] do not cover chunk frames 90-120', manifest={'start': 90, 'end': 120})
    pv = os.path.join(proj, 'unit9-build', 'PROOF-VERDICT'); pf = os.path.join(proj, 'unit9-build', 'PROOF-FRAMES')
    compare('compare exits 0 but its own proof says FAIL', "proof verdict 'FAIL'", setup=lambda: open(pv, 'w').write('FAIL'),
            teardown=lambda: os.remove(pv))
    compare('proof frame range does not cover the chunk (dumps do)', 'proof frames [60, 100] do not cover', setup=lambda: open(pf, 'w').write('[60, 100]'),
            teardown=lambda: os.remove(pf))
    compare('reference not the pinned one', 'not the pinned reference', change={'ref_source_sha256': 'f' * 64})
    sp = os.path.join(proj, 'unit9-build', 'compare_gen_probe.py')
    compare('script edited after pinning', 'edited after it was pinned', setup=lambda: open(sp, 'a').write('# edit\n'),
            teardown=lambda: open(sp, 'w').write(STUB_COMPARE))
    rp = os.path.join(proj, 'unit9-build', 'dump', 'ref.mw.f32')
    compare('reference dump bytes differ from the pin', 'reference dump files differ', setup=lambda: open(rp, 'ab').write(b'z'),
            teardown=lambda: open(rp, 'wb').write(b'ref' * 8))
    tp = os.path.join(proj, 'unit9-build', 'TOUCH-DUMP'); gp = os.path.join(proj, 'unit9-build', 'dump', 'gen.mw.f32')
    compare('GEN dump changed during the compare run', 'changed during', setup=lambda: open(tp, 'w').close(),
            teardown=lambda: (os.remove(tp), open(gp, 'wb').write(b'gen' * 8)))
    np_ = os.path.join(proj, 'unit9-build', 'NO-PROOF')
    compare('compare exits 0 but writes no proof', 'no readable proof', setup=lambda: open(np_, 'w').close(), teardown=lambda: os.remove(np_))
    # KIT-BUILD-NO-CI-GATE-4 known-bads (REV-KIT-BUILD-NO-CI-GATE-3 R1/R2a/R2b + the class around them)
    ip = os.path.join(proj, 'unit9-build', 'spec', 'intended.json')
    def ctl(name, value=''):
        return lambda: open(os.path.join(proj, 'unit9-build', name), 'w').write(value)
    def unctl(name):
        return lambda: os.remove(os.path.join(proj, 'unit9-build', name))
    compare('R2b declarations edited after pinning (land 737->760)', 'compare input unit9-build/spec/intended.json edited after',
            setup=lambda: json.dump({'land': 760}, open(ip, 'w')), teardown=lambda: json.dump({'land': 737}, open(ip, 'w')))
    json.dump({'land': 760}, open(ip, 'w')); os.path.exists(fc) and os.remove(fc)
    r = _gate(g, 'record', 'u9', 'c01', 'every-frame-compare')
    ok('R2b input edited before the run: refused 4 BEFORE the compare runs (no record written)',
       r.returncode == 4 and 'RECORD REFUSED' in r.stderr and 'edited after' in r.stderr and not os.path.exists(fc), (r.returncode, r.stderr[-300:]))
    json.dump({'land': 737}, open(ip, 'w'))
    compare('pinned input deleted', 'compare input unit9-build/spec/intended.json missing', setup=lambda: os.rename(ip, ip + '.x'),
            teardown=lambda: os.rename(ip + '.x', ip))
    compare('pinned input edited during the compare run', 'edited during the run, after',
            setup=ctl('EDIT-INPUT'), teardown=lambda: (unctl('EDIT-INPUT')(), json.dump({'land': 737}, open(ip, 'w'))))
    extra = os.path.join(proj, 'unit9-build', 'spec', 'notes.json'); open(extra, 'w').write('{}')
    compare('compare reads a project file not in the pin', 'compare read unit9-build/spec/notes.json, which is not in the pin',
            setup=ctl('EXTRA', extra), teardown=unctl('EXTRA'))
    outside = os.path.join(tmp, 'outside-%d.json' % os.getpid()); open(outside, 'w').write('{}')
    compare('compare reads a file outside the project', 'outside the project', setup=ctl('EXTRA', outside), teardown=unctl('EXTRA'))
    if os.path.isdir('/dev/shm'):
        shm = '/dev/shm/fg-selftest-%d' % os.getpid(); open(shm, 'w').write('{}')
        compare('compare reads /dev/shm (writable, never system)', 'outside the project', setup=ctl('EXTRA', shm),
                teardown=lambda: (unctl('EXTRA')(), os.remove(shm)))
    gx = os.path.join(proj, 'unit9-build', 'dump', 'gen.extra'); open(gx, 'w').write('x')
    compare('compare reads an unsealed gen.* file in the dump folder', 'compare read unit9-build/dump/gen.extra, which is not in the pin',
            setup=ctl('EXTRA', gx), teardown=lambda: (unctl('EXTRA')(), os.remove(gx)))
    compare('compare starts a process', 'started a process', setup=ctl('SPAWN'), teardown=unctl('SPAWN'))
    compare('compare leaves by os._exit (no trace)', 'no readable open-trace', setup=ctl('HARD-EXIT'), teardown=unctl('HARD-EXIT'))
    for v in ('"DROP"', 'null', 'true', 'false', '0.0', '"0"', '-1'):
        compare('proof n_fails %s with verdict PASS' % v, 'is not the integer 0', setup=ctl('NFAILS', v), teardown=unctl('NFAILS'))
    gh = os.path.join(proj, 'unit9-build', 'dump', 'gen.json')
    compare('GEN header without files_sha256 (old dumper)', 're-dump', setup=lambda: json.dump(_dump_head('gen', GEN_SHA, seal=False), open(gh, 'w')),
            teardown=lambda: json.dump(_dump_head('gen', GEN_SHA), open(gh, 'w')))
    compare('R2a GEN data file rewritten in place, header unchanged', 'does not match its header seal',
            setup=lambda: open(gp, 'wb').write(b'GEN' * 8), teardown=lambda: open(gp, 'wb').write(b'gen' * 8))
    def head_edit(fn):
        def m():
            h = _dump_head('gen', GEN_SHA); fn(h); json.dump(h, open(gh, 'w'))
        return m
    restore_head = lambda: json.dump(_dump_head('gen', GEN_SHA), open(gh, 'w'))
    compare('GEN header content edited after sealing (keys reordered)', 'content edited after the dumper sealed it',
            setup=head_edit(lambda h: h.__setitem__('keys', ['b', 'a'])), teardown=restore_head)
    compare('GEN header without head_sha256', 're-dump', setup=head_edit(lambda h: h.pop('head_sha256')), teardown=restore_head)
    cp_ = os.path.join(proj, 'unit9-build', 'dump', 'gen.col.f32')
    compare('GEN data file truncated (size != shape), seal recomputed', 'needs',
            setup=lambda: (open(cp_, 'wb').write(b'col-'), head_edit(lambda h: h['files_sha256'].__setitem__('gen.col.f32', _sha(cp_)))()),
            teardown=lambda: (open(cp_, 'wb').write(b'col-data'), restore_head()))
    compare('GEN data file deleted', 'gen.mw.f32 missing', setup=lambda: os.rename(gp, gp + '.x'), teardown=lambda: os.rename(gp + '.x', gp))
    def seal_names(names):
        h = _dump_head('gen', GEN_SHA); h['files_sha256'] = {n: 'a' * 64 for n in names}; json.dump(h, open(gh, 'w'))
    compare('GEN seal naming other files than its shapes', 'files_sha256 names', setup=lambda: seal_names(['gen.other']),
            teardown=lambda: json.dump(_dump_head('gen', GEN_SHA), open(gh, 'w')))
    import hashlib as _hl
    hsha = lambda p: _hl.sha256(open(os.path.join(proj, p), 'rb').read()).hexdigest()
    pin_no_inputs = {k: v for k, v in _write_pin(proj).items() if k != 'inputs_sha256'}
    compare('pin without inputs_sha256 (round-3 format)', 'has no inputs_sha256',
            setup=lambda: json.dump(pin_no_inputs, open(pin_p, 'w')))
    compare('pin input entry is the compare script', 'is the compare script itself',
            change={'inputs_sha256': {'unit9-build/compare_gen_probe.py': hsha('unit9-build/compare_gen_probe.py')}})
    compare('pin input entry is a dump file', 'is a dump file',
            change={'inputs_sha256': {'unit9-build/spec/intended.json': hsha('unit9-build/spec/intended.json'),
                                      'unit9-build/dump/gen.mw.f32': hsha('unit9-build/dump/gen.mw.f32')}})
    compare('pin input entry outside the project', 'not a project-relative path', change={'inputs_sha256': {'../x.json': 'a' * 64}})
    compare('pin input with a non-hex hash', 'not a project-relative path', change={'inputs_sha256': {'unit9-build/spec/intended.json': 'zz'}})
    compare('pin missing a file the compare reads (empty inputs)', 'compare read unit9-build/spec/intended.json, which is not in the pin',
            change={'inputs_sha256': {}})
    tr = os.path.join(proj, 'draft', 'trace_open.py'); good_tracer = open(tr).read()
    compare('compare reads a project file it then deletes', 'no longer exists', setup=ctl('VANISH'), teardown=unctl('VANISH'))
    blind = good_tracer.replace("'reads': keep(_state['reads'])", "'reads': []")
    compare('a tracer that records no reads (hook not watching)', 'never saw the compare script',
            setup=lambda: open(tr, 'w').write(blind), teardown=lambda: open(tr, 'w').write(good_tracer))
    misshapen = good_tracer.replace("'listings': sorted(set(_state['listings'])),", '')
    compare('a tracer writing a misshapen trace (no listings key)', 'is not draft/trace_open.py output',
            setup=lambda: open(tr, 'w').write(misshapen), teardown=lambda: open(tr, 'w').write(good_tracer))
    compare('open-tracer deleted', 'open-tracer', setup=lambda: os.rename(tr, tr + '.x'), teardown=lambda: os.rename(tr + '.x', tr))
    os.remove(pin_p)
    r = _gate(g, 'record', 'u9', 'c01', 'every-frame-compare')
    ok('every-frame-compare with no pin: refused 4 naming the pin', r.returncode == 4 and 'no compare pin' in r.stderr, r.stderr)
    _write_pin(proj)
    # honest: both PASS, then delivery re-verifies; edits after recording refuse delivery
    for n in ('draft-frames', 'every-frame-compare'):
        r = _gate(g, 'record', 'u9', 'c01', n)
        ok('honest record %s: PASS' % n, r.returncode == 0, (r.returncode, r.stderr))
    pr = json.load(open(os.path.join(folder, 'compare-proof.json')))
    ok('compare proof written by the pinned compare at film_gate\'s own path, PASS', pr.get('verdict') == 'PASS' and pr.get('job') == 'U9-COMPARE', pr)
    out = _report(proj, 'r3.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01', 'blend_sha256': GEN_SHA})
    dest = os.path.join(proj, 'delivered', 'r3.mp4')
    r = _gate(g, 'deliver', out + '.report.json', dest, cwd='/')
    ok('honest deliver (from cwd /): admitted byte-identical', r.returncode == 0 and open(dest, 'rb').read() == open(out, 'rb').read(),
       (r.returncode, r.stderr)); os.remove(dest)
    good = open(fc).read()
    pp = os.path.join(folder, 'compare-proof.json'); good_proof = open(pp).read()
    def deliver_refuses(label, frag, mutate, undo=None):
        mutate()
        r = _gate(g, 'deliver', out + '.report.json', dest)
        ok('deliver known-bad %s: refused 4 by name, nothing copied' % label,
           r.returncode == 4 and frag in r.stderr and not os.path.exists(dest), (r.returncode, r.stderr[-400:]))
        open(fc, 'w').write(good); open(pp, 'w').write(good_proof)
        if undo:
            undo()
    def edit(name, fn):
        def m():
            d = json.load(open(fc)); fn(d['checks'][name]); json.dump(d, open(fc, 'w'))
        return m
    deliver_refuses('draft-frames record says --help', 'not the one film_gate builds', edit('draft-frames', lambda c: c['cmd'].append('--help')))
    deliver_refuses('draft-frames record with --root elsewhere', 'not the one film_gate builds',
                    edit('draft-frames', lambda c: c['cmd'].extend(['--root', '/tmp'])))
    deliver_refuses('draft-frames record of another blend', 'not the one film_gate builds',
                    edit('draft-frames', lambda c: c['cmd'].__setitem__(-1, '/tmp/other.blend')))
    deliver_refuses('compare record with --selftest command', 'not the pinned compare', edit('every-frame-compare', lambda c: c.__setitem__('cmd', [sys.executable, sp, '--selftest'])))
    deliver_refuses('compare record of another blend', 'compare judged blend', edit('every-frame-compare', lambda c: c.__setitem__('gen_source_sha256', 'e' * 64)))
    deliver_refuses('compare proof replaced by a FAIL', 'missing or changed', lambda: open(pp, 'w').write(good_proof.replace('PASS', 'FAIL')))
    deliver_refuses('script edited after recording', 'edited after it was pinned', lambda: open(sp, 'a').write('# edit\n'),
                    undo=lambda: open(sp, 'w').write(STUB_COMPARE))
    deliver_refuses('pin changed after recording', 'another compare pin', lambda: _write_pin(proj, proof_job='U9-COMPARE', note='re-pinned'),
                    undo=lambda: _write_pin(proj))
    ipd = os.path.join(proj, 'unit9-build', 'spec', 'intended.json')
    deliver_refuses('R1 declarations edited after a PASS record', 'compare input unit9-build/spec/intended.json edited after',
                    lambda: json.dump({'land': 760}, open(ipd, 'w')), undo=lambda: json.dump({'land': 737}, open(ipd, 'w')))
    gpd = os.path.join(proj, 'unit9-build', 'dump', 'gen.mw.f32')
    deliver_refuses('R2a GEN data rewritten in place after a PASS record', 'does not match its header seal',
                    lambda: open(gpd, 'wb').write(b'GEN' * 8), undo=lambda: open(gpd, 'wb').write(b'gen' * 8))
    tpd = os.path.join(folder, 'compare-trace.json'); good_trace = open(tpd).read()
    deliver_refuses('open-trace edited after recording', 'open-trace', lambda: open(tpd, 'w').write(good_trace.replace('"processes": []', '"processes": [] ')),
                    undo=lambda: open(tpd, 'w').write(good_trace))
    deliver_refuses('open-trace deleted after recording', 'open-trace', lambda: os.remove(tpd), undo=lambda: open(tpd, 'w').write(good_trace))
    trd = os.path.join(proj, 'draft', 'trace_open.py'); good_tr = open(trd).read()
    deliver_refuses('open-tracer edited after recording', 'open-tracer', lambda: open(trd, 'a').write('# edit\n'),
                    undo=lambda: open(trd, 'w').write(good_tr))
    deliver_refuses('record lists other input hashes than the pin', 'other input files',
                    edit('every-frame-compare', lambda c: c.__setitem__('inputs_sha256', {})))
    deliver_refuses('record command without the tracer', 'not the pinned compare',
                    edit('every-frame-compare', lambda c: c.__setitem__('cmd', [c['cmd'][0]] + c['cmd'][3:])))
    deliver_refuses('old-format record (round-2 caller command)', 'not film_gate own run',
                    edit('every-frame-compare', lambda c: [c.pop(k) for k in ('pin_sha256', 'script_sha256', 'gen_source_sha256', 'proof_sha256')]
                         and None or c.__setitem__('pin_sha256', None)))
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('honest deliver still admitted after every known-bad was undone', r.returncode == 0, (r.returncode, r.stderr)); os.remove(dest)
    # the live Unit 2 pin is well formed and names the real GEN compare + FIX1 reference
    import importlib.util
    spec = importlib.util.spec_from_file_location('film_gate_live', os.path.join(HERE, 'film_gate.py'))
    G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
    pin, psha, why = G.read_pin('u2')
    ok('live draft/u2/compare.json: valid pin for unit2-build/compare_gen_fix1.py, reference FIX1 c4b010e9..',
       pin is not None and pin['script'] == 'unit2-build/compare_gen_fix1.py' and pin['ref_source_sha256'].startswith('c4b010e9')
       and G.sha256(os.path.join(G.PROJECT, pin['script'])) == pin['script_sha256'], why)
    want_inputs = {'unit2-build/spec/' + f for f in ('intended-differences.json', 'layout.json', 'fades.json', 'look.json', 'render.json')}
    ok('live Unit 2 pin lists the compare data files it reads (traced): intended-differences, layout, fades, look, render',
       pin is not None and want_inputs <= set(pin['inputs_sha256']) and G.inputs_problem(pin, 'after') is None,
       sorted(pin['inputs_sha256']) if pin else why)


# Stub split-reference compare (U6-FILMGATE-COMPARE-INTERFACE): unit9-build/compare_u9.py reads the GEN dump
# from argv[1] and the reference from the --ref PREFIX (its own folder), like unit6-build/compare_u6.py.
STUB_SPLIT_COMPARE = (
    'import sys, os, json\nh = os.path.dirname(os.path.abspath(__file__))\na = sys.argv\n'
    'C = json.loads(os.environ.get("U9_CTL", "{}"))\n'
    'out = a[a.index("--out") + 1]; chunk = os.path.basename(os.path.dirname(out))\n'
    'rc = int(C.get("RC-" + chunk, 0)) or (3 if os.environ.get("U9_FAIL") else 0)\n'
    'open(os.path.join(a[1], "gen.mw.f32"), "rb").read()\n'
    'open(a[a.index("--ref") + 1] + ".mw.f32", "rb").read()\n'
    'decl = json.load(open(os.path.join(h, "spec", "intended.json")))\n'
    'rc = rc or (0 if decl.get("land") == 737 else 3)\n'
    'if "EXTRA" in C: open(C["EXTRA"], "rb").read()\n'
    'pr = {"job": "U9-COMPARE", "verdict": "PASS" if rc == 0 else "FAIL", "frames": [1, 100],\n'
    '      "n_fails": 0 if rc == 0 else 1,\n'
    '      "failures": [{"kind": "plant"}] if (rc or os.environ.get("U9_FAILURES")) else []}\n'
    'json.dump(pr, open(out, "w"))\n'
    'sys.exit(rc)\n')


def test_split_ref_compare(tmp):
    """U6-FILMGATE-COMPARE-INTERFACE: a pin may declare compare_u<N>.py (SHA-pinned, never renamed) and a
    split ref_dump_dir passed as --ref {ref_prefix}; absent ref_dump_dir = the old one-folder pin, unchanged.
    Malformed/stale split pins refuse by name; a non-PASS compare records FAIL, never PASS."""
    proj, g = _record_tree(tmp)
    folder = _chunk(proj, 'u9', 'c01')
    fc = os.path.join(folder, 'film-checks.json')
    # split the reference dump into its own folder, as Unit 6 has it
    rdir = os.path.join(proj, 'unit9-build', 'dump-ref')
    os.makedirs(rdir)
    for f in ('ref.json', 'ref.mw.f32'):
        os.rename(os.path.join(proj, 'unit9-build', 'dump', f), os.path.join(rdir, f))
    open(os.path.join(proj, 'unit9-build', 'compare_u9.py'), 'w').write(STUB_SPLIT_COMPARE)
    split = {'script': 'unit9-build/compare_u9.py',
             'script_sha256': _sha(os.path.join(proj, 'unit9-build', 'compare_u9.py')),
             'ref_dump_dir': 'unit9-build/dump-ref',
             'ref_files_sha256': {f: _sha(os.path.join(rdir, f)) for f in ('ref.json', 'ref.mw.f32')},
             'args': ['{dump_dir}', '--gen', '{gen}', '--ref', '{ref_prefix}', '--out', '{out}']}
    def write_split(**change):
        pin = {'unit': 'u9', 'dump_dir': 'unit9-build/dump', 'gen_label': 'gen', 'ref_label': 'ref',
               'ref_source_sha256': REF_SHA,
               'inputs_sha256': {'unit9-build/spec/intended.json':
                                 _sha(os.path.join(proj, 'unit9-build', 'spec', 'intended.json'))},
               'proof_job': 'U9-COMPARE'}
        pin.update(split); pin.update(change)
        for k in [k for k, v in change.items() if v is None]:   # None deletes a key (one-folder plant)
            pin.pop(k, None)
        json.dump(pin, open(os.path.join(proj, 'draft', 'u9', 'compare.json'), 'w'))
        return pin
    def compare_bad(label, frag, change=None, setup=None, teardown=None):
        write_split(**(change or {}))
        if setup:
            setup()
        if os.path.exists(fc):
            os.remove(fc)
        r = _gate(g, 'record', 'u9', 'c01', 'every-frame-compare')
        written = json.load(open(fc))['checks'].get('every-frame-compare', {}).get('verdict') \
            if os.path.exists(fc) else None
        ok('split-ref known-bad %s: refused/failed by name, no PASS written' % label,
           r.returncode != 0 and written != 'PASS' and frag in r.stderr + r.stdout,
           (r.returncode, written, r.stderr[-300:], r.stdout[-300:]))
        if teardown:
            teardown()
        write_split()
    write_split()
    # honest FAIL first: the compare runs through the split interface and records FAIL, never PASS
    open(os.path.join(proj, 'unit9-build', 'RC-c01'), 'w').write('3')
    r = _gate(g, 'record', 'u9', 'c01', 'every-frame-compare')
    rec = json.load(open(fc))['checks']['every-frame-compare']
    pr = json.load(open(os.path.join(folder, 'compare-proof.json')))
    ok('split-ref compare FAIL: recorded FAIL rc 3 with proof n_fails 1 frames [1, 100], no PASS',
       r.returncode == 3 and rec['verdict'] == 'FAIL' and pr['verdict'] == 'FAIL'
       and pr['n_fails'] == 1 and pr['frames'] == [1, 100], (r.returncode, rec.get('verdict'), pr))
    os.remove(os.path.join(proj, 'unit9-build', 'RC-c01'))
    for n in ('draft-frames', 'every-frame-compare'):
        r = _gate(g, 'record', 'u9', 'c01', n)
        ok('split-ref honest record %s: PASS' % n, r.returncode == 0, (r.returncode, r.stderr))
    out = _report(proj, 'split.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01', 'blend_sha256': GEN_SHA})
    dest = os.path.join(proj, 'delivered', 'split.mp4')
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('split-ref honest deliver: admitted (required_problem re-judges the split reference)',
       r.returncode == 0 and os.path.exists(dest), (r.returncode, r.stderr))
    os.remove(dest)
    # malformed / stale split pins refuse by name
    for v in (9, True, [], '', '/tmp', '../outside', 'unit9-build/nope'):
        compare_bad('ref_dump_dir %r' % (v,), 'ref_dump_dir', change={'ref_dump_dir': v})
    compare_bad('split args bare {ref} label', '{ref_prefix}',
                change={'args': ['{dump_dir}', '--gen', '{gen}', '--ref', '{ref}', '--out', '{out}']})
    compare_bad('split args without --ref', '{ref_prefix}',
                change={'args': ['{dump_dir}', '--gen', '{gen}', '--out', '{out}']})
    # Duplicate-literal flags (REV-U6-FILMGATE-COMPARE-INTERFACE must-fix): the right placeholder
    # is present, but a second literal flag wins in the compare's argparse, so GEN judges GEN and
    # recorded PASS. The args template is exact per kind; every duplicate refuses by name.
    compare_bad('split args duplicate --ref literal GEN prefix', 'exact split template',
                change={'args': ['{dump_dir}', '--gen', '{gen}', '--ref', '{ref_prefix}',
                                 '--ref', 'unit9-build/dump/gen', '--out', '{out}']})
    compare_bad('split args duplicate --gen literal ref label', 'exact split template',
                change={'args': ['{dump_dir}', '--gen', '{gen}', '--gen', 'ref',
                                 '--ref', '{ref_prefix}', '--out', '{out}']})
    compare_bad('split args duplicate --out literal', 'exact split template',
                change={'args': ['{dump_dir}', '--gen', '{gen}', '--ref', '{ref_prefix}',
                                 '--out', '{out}', '--out', 'unit9-build/proof.json']})
    compare_bad('one-folder args duplicate --ref literal gen label', 'exact one-folder template',
                change={'ref_dump_dir': None,
                        'args': ['{dump_dir}', '--gen', '{gen}', '--ref', '{ref}',
                                 '--ref', 'gen', '--out', '{out}']})
    shutil.copy(os.path.join(proj, 'unit9-build', 'compare_u9.py'),
                os.path.join(proj, 'unit9-build', 'compare_u8.py'))
    compare_bad('another unit\'s compare_u8.py pinned for u9', 'compare_u9.py',
                change={'script': 'unit9-build/compare_u8.py',
                        'script_sha256': _sha(os.path.join(proj, 'unit9-build', 'compare_u8.py'))})
    compare_bad('compare_u9.py SHA mismatch (stale pin)', 'edited after it was pinned',
                change={'script_sha256': '0' * 64})
    rp = os.path.join(rdir, 'ref.mw.f32')
    compare_bad('split reference bytes differ from the pin', 'reference dump files differ',
                setup=lambda: open(rp, 'ab').write(b'z'),
                teardown=lambda: open(rp, 'wb').write(b'ref' * 8))
    compare_bad('pin input entry is a split reference dump file', 'is a dump file',
                change={'inputs_sha256': {
                    'unit9-build/spec/intended.json': _sha(os.path.join(proj, 'unit9-build', 'spec', 'intended.json')),
                    'unit9-build/dump-ref/ref.mw.f32': _sha(rp)}})
    gx = os.path.join(rdir, 'ref.extra'); open(gx, 'w').write('x')
    compare_bad('unpinned ref.* file appears in the split folder', 'reference dump files differ',
                teardown=lambda: os.remove(gx))
    nx = os.path.join(rdir, 'notes.json'); open(nx, 'w').write('{}')
    compare_bad('compare reads an unpinned file in the split folder', 'not in the pin',
                setup=lambda: open(os.path.join(proj, 'unit9-build', 'EXTRA'), 'w').write(nx),
                teardown=lambda: (os.remove(os.path.join(proj, 'unit9-build', 'EXTRA')), os.remove(nx)))
    compare_bad('unknown pin key', 'keys', change={'ref_dir': 'unit9-build/dump-ref'})
    # pin_compare: split form pins from an honest PASS; the one-folder form refuses on the missing
    # reference header; a non-PASS honest run writes no pin; a wrong script name refuses by name
    shutil.copy(os.path.join(HERE, 'pin_compare.py'), os.path.join(proj, 'draft', 'pin_compare.py'))
    pc = [sys.executable, os.path.join(proj, 'draft', 'pin_compare.py'), 'u9', 'unit9-build/compare_u9.py',
          'unit9-build/dump', 'gen', 'ref', 'U9-COMPARE', '--by', 'SELFTEST']
    r = subprocess.run(pc + ['--ref-dump-dir', 'unit9-build/dump-ref'], capture_output=True, text=True, timeout=120)
    pin = json.loads(r.stdout) if r.returncode == 0 else {}
    ok('pin_compare --ref-dump-dir: honest PASS pin declares ref_dump_dir + --ref {ref_prefix}',
       r.returncode == 0 and pin.get('ref_dump_dir') == 'unit9-build/dump-ref'
       and pin.get('args') == split['args'] and pin.get('script') == 'unit9-build/compare_u9.py',
       (r.returncode, r.stderr[-300:]))
    r = subprocess.run(pc, capture_output=True, text=True, timeout=120)
    ok('pin_compare without --ref-dump-dir on a split dump: refused 4 naming the reference header',
       r.returncode == 4 and 'ref.json' in r.stderr, (r.returncode, r.stderr[-300:]))
    pin_p = os.path.join(proj, 'draft', 'u9', 'compare.json')
    before = _sha(pin_p)
    r = subprocess.run(pc + ['--ref-dump-dir', 'unit9-build/dump-ref', '--write'], capture_output=True,
                       text=True, timeout=120, env=dict(os.environ, U9_FAIL='1'))
    ok('pin_compare non-PASS honest run: refused 4, pin file unchanged',
       r.returncode == 4 and 'PASS' in r.stderr and _sha(pin_p) == before, (r.returncode, r.stderr[-300:]))
    r = subprocess.run(pc + ['--ref-dump-dir', 'unit9-build/dump-ref', '--write'], capture_output=True,
                       text=True, timeout=120, env=dict(os.environ, U9_FAILURES='1'))
    ok('pin_compare PASS proof carrying failures: refused 4 by name, pin file unchanged',
       r.returncode == 4 and 'failures' in r.stderr and _sha(pin_p) == before,
       (r.returncode, r.stderr[-300:]))
    shutil.copy(os.path.join(proj, 'unit9-build', 'compare_u9.py'),
                os.path.join(proj, 'unit9-build', 'compare_extras2.py'))
    r = subprocess.run([sys.executable, os.path.join(proj, 'draft', 'pin_compare.py'), 'u9',
                        'unit9-build/compare_extras2.py', 'unit9-build/dump', 'gen', 'ref', 'U9-COMPARE',
                        '--by', 'SELFTEST', '--ref-dump-dir', 'unit9-build/dump-ref'],
                       capture_output=True, text=True, timeout=120)
    ok('pin_compare compare_extras2.py: refused 4 by name before running it',
       r.returncode == 4 and 'not the u9 GEN compare' in r.stderr, (r.returncode, r.stderr[-300:]))
    r = subprocess.run(pc + ['--ref-dump-dir', 'unit9-build/dump-ref', '--write'],
                       capture_output=True, text=True, timeout=120)
    ok('pin_compare --ref-dump-dir --write: pin written and validates',
       r.returncode == 0 and 'pinned u9' in r.stdout, (r.returncode, r.stdout, r.stderr[-300:]))
    # live pins: Unit 3 (one-folder, unchanged shape) and Unit 6 (split) both validate, scripts SHA-true
    import importlib.util
    spec = importlib.util.spec_from_file_location('film_gate_live_split', os.path.join(HERE, 'film_gate.py'))
    G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
    for unit, chunk in [('u3', None)] + [('u3', 'c%02d' % i) for i in range(1, 7)] + [('u6', 'c01')]:
        pin, psha, why = G.read_pin(unit, chunk)
        ok('live %s %s compare pin validates, script SHA matches the pin' % (unit, chunk or 'unit'),
           pin is not None and G.sha256(os.path.join(G.PROJECT, pin['script'])) == pin['script_sha256'], why)
    pin, psha, why = G.read_pin('u6', 'c01')
    ok('live Unit 6 pin: compare_u6.py + split ref_dump_dir unit6-build/dump + --ref {ref_prefix}',
       pin is not None and pin['script'] == 'unit6-build/compare_u6.py'
       and pin.get('ref_dump_dir') == 'unit6-build/dump' and '{ref_prefix}' in pin['args'], why)
    pin, psha, why = G.read_pin('u3', 'c01')
    ok('live Unit 3 pin unchanged: no ref_dump_dir, bare {ref} label args',
       pin is not None and 'ref_dump_dir' not in pin and '{ref}' in pin['args'], why)


def test_chunk_pin(tmp):
    """Per-chunk compare pin (DAILY-U3-C2 read_pin(unit, chunk); REV-KIT-FILMGATE-CHUNK-PIN plants 33/33,
    KIT-SELFTEST-CHUNK-PIN): a chunk drawn from its own GEN blend carries draft/<unit>/<chunk>/compare.json,
    which wins over the unit pin for that chunk only; a chunk pin that exists but is invalid refuses by name
    and never falls back silently to the unit pin (the known-bad: c02 judged by c01's pin, or admitted on
    the unit pin after its own pin broke). Live shape: draft/u3/compare.json + draft/u3/c02/compare.json."""
    proj, g = _record_tree(tmp)
    _chunk(proj, 'u9', 'c01'); _chunk(proj, 'u9', 'c02')
    unit_pin_p = os.path.join(proj, 'draft', 'u9', 'compare.json')
    chunk_pin_p = os.path.join(proj, 'draft', 'u9', 'c02', 'compare.json')
    unit_pin = json.load(open(unit_pin_p))
    chunk_pin = dict(unit_pin, note='c02 drawn from its own GEN blend (chunk pin)')
    def write_chunk_pin(value):
        if os.path.lexists(chunk_pin_p):
            os.remove(chunk_pin_p) if not os.path.isdir(chunk_pin_p) else os.rmdir(chunk_pin_p)
        if value == 'symlink':
            os.symlink(unit_pin_p, chunk_pin_p)
        elif value == 'broken':
            os.symlink(os.path.join(proj, 'draft', 'u9', 'nope.json'), chunk_pin_p)
        elif value == 'dir':
            os.makedirs(chunk_pin_p)
        elif value == 'fifo':
            os.mkfifo(chunk_pin_p)
        elif isinstance(value, str):
            open(chunk_pin_p, 'w').write(value)
        elif value is not None:
            json.dump(value, open(chunk_pin_p, 'w'))
    def recorded_pin_sha(cid):
        fc = os.path.join(proj, 'draft', 'u9', cid, 'film-checks.json')
        return json.load(open(fc))['checks']['every-frame-compare'].get('pin_sha256') if os.path.exists(fc) else None
    # unit-pin-only chunks unchanged: no chunk pin anywhere, both chunks record on the unit pin
    for cid in ('c01', 'c02'):
        r = _gate(g, 'record', 'u9', cid, 'every-frame-compare')
        ok('chunk pin: %s with no chunk pin records on the unit pin' % cid,
           r.returncode == 0 and recorded_pin_sha(cid) == _sha(unit_pin_p), (r.returncode, r.stderr[-300:]))
    # valid chunk pin wins for its chunk; the sibling chunk stays on the unit pin
    write_chunk_pin(chunk_pin)
    r = _gate(g, 'record', 'u9', 'c02', 'every-frame-compare')
    ok('chunk pin: valid chunk pin wins over the unit pin (record bound to the chunk pin bytes)',
       r.returncode == 0 and recorded_pin_sha('c02') == _sha(chunk_pin_p) and _sha(chunk_pin_p) != _sha(unit_pin_p),
       (r.returncode, r.stderr[-300:]))
    r = _gate(g, 'record', 'u9', 'c01', 'every-frame-compare')
    ok('chunk pin: sibling chunk without a chunk pin still records on the unit pin',
       r.returncode == 0 and recorded_pin_sha('c01') == _sha(unit_pin_p), (r.returncode, r.stderr[-300:]))
    # chunk pin alone (no unit pin) admits its chunk; the sibling refuses by name
    os.remove(unit_pin_p)
    r = _gate(g, 'record', 'u9', 'c02', 'every-frame-compare')
    ok('chunk pin: chunk pin alone (no unit pin) admits its chunk',
       r.returncode == 0 and recorded_pin_sha('c02') == _sha(chunk_pin_p), (r.returncode, r.stderr[-300:]))
    r = _gate(g, 'record', 'u9', 'c01', 'every-frame-compare')
    ok('chunk pin: sibling with no pin anywhere refuses by name',
       r.returncode == 4 and 'no compare pin' in r.stderr, (r.returncode, r.stderr[-300:]))
    _write_pin(proj)
    # invalid chunk pin beside a valid unit pin: refused by name, NO fallback, no PASS written
    bad = dict(chunk_pin); del bad['inputs_sha256']
    for label, value, frag in (('no inputs_sha256', bad, 'inputs_sha256'),
                               ('symlink to the unit pin', 'symlink', 'no compare pin'),
                               ('broken symlink', 'broken', 'no compare pin'),
                               ('directory', 'dir', 'no compare pin'),
                               ('fifo', 'fifo', 'no compare pin')):
        write_chunk_pin(value)
        fc = os.path.join(proj, 'draft', 'u9', 'c02', 'film-checks.json')
        if os.path.exists(fc):
            os.remove(fc)
        r = _gate(g, 'record', 'u9', 'c02', 'every-frame-compare')
        ok('chunk pin known-bad %s: refused by name, no fallback to the unit pin, no PASS written' % label,
           r.returncode == 4 and 'c02' in r.stderr and frag in r.stderr and not os.path.exists(fc),
           (r.returncode, r.stderr[-300:]))
    # malformed chunk-pin shapes refuse by name through read_pin itself (copied gate, DRAFT at the stub tree):
    # never a crash, never read as "no chunk pin" (which would fall back to the valid unit pin beside it)
    import importlib.util
    spec = importlib.util.spec_from_file_location('film_gate_chunk_pin', g)
    G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
    shapes = {'list pin': [1, 2], 'string pin': 'x', 'number pin': 7, 'null pin': 'null', 'bool pin': True,
              'empty dict': {}, 'garbage json': '{not json', 'empty file': '',
              'unhashable-ish values': dict(chunk_pin, args=[['--gen']], inputs_sha256=[['a']],
                                            ref_files_sha256=[['gen.json']], gen_label=['gen']),
              'inputs list': dict(chunk_pin, inputs_sha256=['unit9-build/spec/intended.json']),
              'wrong unit': dict(chunk_pin, unit='u8'),
              'gen==ref': dict(chunk_pin, ref_label=chunk_pin['gen_label'])}
    for label, value in shapes.items():
        write_chunk_pin(value)
        try:
            pin, psha, why = G.read_pin('u9', 'c02')
            # pin None beside a valid unit pin is the no-fallback proof; some refusals name the field
            # (gen_label) rather than the chunk path, both are refusals by name
            refused = pin is None and psha is None and bool(why)
        except Exception as e:   # a crash is a failed refusal, reported as this case, never swallowed
            refused, why = False, 'CRASH %r' % (e,)
        ok('chunk pin malformed %s: refused by name, no crash, no fallback' % label, refused, why)
    write_chunk_pin(chunk_pin)
    pin, psha, why = G.read_pin('u9', 'c02')
    ok('chunk pin: read_pin returns the chunk pin and its byte SHA',
       pin == chunk_pin and psha == _sha(chunk_pin_p) and why is None, why)
    pin, psha, why = G.read_pin('u9')
    ok('chunk pin: no-chunk read_pin call unchanged (unit pin)',
       pin == unit_pin and psha == _sha(unit_pin_p) and why is None, why)
    write_chunk_pin(None)


def test_assemble_binding(tmp):
    """assemble_draft main(): stale report cleared first, MP4 written under a temp name and renamed only after the
    assembly (and its _verify) passed, report written atomically with out_sha256."""
    import assemble_draft as A
    d = tempfile.mkdtemp(prefix='asm-', dir=tmp)
    out = os.path.join(d, 'c01.mp4')
    open(out, 'wb').write(b'old good picture'); json.dump({'out_sha256': 'f' * 64}, open(out + '.report.json', 'w'))
    real = A._assemble
    def boom(a, o, w):
        open(o, 'wb').write(b'half-written new picture'); raise RuntimeError('verify failed')
    A._assemble = boom
    try:
        try:
            A.main(['chunk', '--unit', 'u9', '--chunk', 'c01', '--out', out]); raised = False
        except RuntimeError:
            raised = True
        left = [x for x in os.listdir(d) if 'assembling' in x]
        ok('assemble fails after writing: old report removed, temp MP4 removed, old MP4 untouched',
           raised and not os.path.exists(out + '.report.json') and not left and open(out, 'rb').read() == b'old good picture',
           (raised, os.listdir(d)))
        seen = {}
        def good(a, o, w):
            seen['tmp'] = o; open(o, 'wb').write(b'new verified picture'); return {'kind': 'chunk'}
        A._assemble = good
        rep = A.main(['chunk', '--unit', 'u9', '--chunk', 'c01', '--out', out])
        disk = json.load(open(out + '.report.json'))
        ok('assemble passes: written under a temp name, renamed, report carries out_sha256 of the final MP4',
           seen['tmp'] != out and 'assembling' in seen['tmp'] and not os.path.exists(seen['tmp'])
           and disk['out_sha256'] == _sha(out) == rep['out_sha256'] and disk['out'] == out, (seen, disk))
        for bad in ('../x', 'U3', '-u'):
            try:
                A.main(['chunk', '--unit=' + bad, '--chunk', 'c01', '--out', out]); r_ = False
            except SystemExit as e:
                r_ = 'REFUSED' in str(e)
            ok('assemble --unit %r: refused by name rule' % bad, r_)
    finally:
        A._assemble = real


def test_retime_record(tmp):
    """U4-FILMGATE-RETIME: a chunk drawn from a RETIMED copy of the GEN blend passes every-frame-compare only through
    draft/<unit>/<chunk>/retime.json: GEN dump SHA == record source, manifest blend == record output AND re-hashes
    to it, chunk frames mapped back through the edit list (kit/retime_scene.py order_from_pauses) before coverage.
    Known-bads: wrong source SHA, output SHA mismatch, output edited (record and delivery), proof covering only the
    draft-basis frames, no record = the old refusal; a chunk without a record is unchanged."""
    import importlib.util
    proj, g = _record_tree(tmp)
    shutil.copy(os.path.join(os.path.dirname(HERE), 'kit', 'retime_scene.py'), os.path.join(proj, 'kit', 'retime_scene.py'))
    shutil.copy(os.path.join(HERE, 'retime_record.py'), os.path.join(proj, 'draft', 'retime_record.py'))
    blend = os.path.join(proj, 'x.blend'); open(blend, 'wb').write(b'retimed blend v1')
    out_sha = _sha(blend)
    d = _chunk(proj, 'u9', 'c01', sha=out_sha)            # draft frames 1-50 on the retimed basis
    rp = os.path.join(d, 'retime.json')
    base = {'unit': 'u9', 'chunk': 'c01', 'source_blend': os.path.join(proj, 'gen.blend'), 'source_sha256': GEN_SHA,
            'output_blend': blend, 'output_sha256': out_sha, 'pauses': [[10, -5]], 'orig_frames': 100,
            'new_frames': 95, 'retime_report': os.path.join(proj, 'x.retime.json'), 'retime_report_sha256': 'e' * 64,
            'produced_by': 'draft/retime_record.py', 'time': 'now'}
    def rec(**ch):
        json.dump(dict(base, **ch), open(rp, 'w'))
    def run():
        return _rec(g, 'u9', 'c01', 'every-frame-compare', True)
    # no record + manifest blend != GEN dump: the old refusal, word for word
    r = run()
    ok('retime: no record, manifest blend != GEN dump -> old "proof from another blend" refusal',
       r.returncode != 0 and 'proof from another blend' in (r.stdout + r.stderr), (r.stdout + r.stderr)[-300:])
    # valid record: PASS, retime_sha256 recorded, delivery re-check clean
    rec(); r = run()
    fc = json.load(open(os.path.join(d, 'film-checks.json')))['checks']['every-frame-compare']
    ok('retime: valid record -> every-frame-compare PASS with retime_sha256 bound',
       r.returncode == 0 and fc['verdict'] == 'PASS' and fc.get('retime_sha256') == _sha(rp), (r.stdout + r.stderr)[-300:])
    spec = importlib.util.spec_from_file_location('film_gate_rt', g); fgm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fgm)
    ok('retime: delivery re-check of the valid record is clean', fgm.required_problem('every-frame-compare', fc, 'u9', 'c01') is None,
       fgm.required_problem('every-frame-compare', fc, 'u9', 'c01'))
    ok('retime: span maps draft 1-50 through [[10,-5]] to source 1-55',
       fgm.source_span(fgm.chunk_manifest('u9', 'c01')[0]) == ((1, 55), None))
    # record replaced after the PASS -> delivery refuses
    rec(time='later')
    ok('retime: record changed after the compare -> delivery refuses',
       'retime record changed' in str(fgm.required_problem('every-frame-compare', fc, 'u9', 'c01')))
    # output edited after a PASS -> delivery refuses
    rec(); r = run(); fc = json.load(open(os.path.join(d, 'film-checks.json')))['checks']['every-frame-compare']
    open(blend, 'ab').write(b'x')
    ok('retime: output edited after PASS -> delivery refuses by re-hash',
       r.returncode == 0 and 'edited since the retime record' in str(fgm.required_problem('every-frame-compare', fc, 'u9', 'c01')))
    r = run()
    ok('retime: output edited -> record refuses', r.returncode != 0 and 'edited since the retime record' in (r.stdout + r.stderr),
       (r.stdout + r.stderr)[-300:])
    open(blend, 'wb').write(b'retimed blend v1')
    # wrong source SHA
    rec(source_sha256='d' * 64); r = run()
    ok('retime: record source SHA != GEN dump -> refuses (proof from another blend)',
       r.returncode != 0 and 'retimed from' in (r.stdout + r.stderr), (r.stdout + r.stderr)[-300:])
    # output SHA mismatch (manifest blend != record output)
    rec(output_sha256='f' * 64); r = run()
    ok('retime: record output SHA != manifest blend -> refuses', r.returncode != 0 and 'retime record output is' in (r.stdout + r.stderr),
       (r.stdout + r.stderr)[-300:])
    # malformed records refuse by name, never fall back to the old rule
    for name, ch in (('missing key', None), ('pauses empty', {'pauses': []}), ('new_frames wrong', {'new_frames': 96}),
                     ('bool frames', {'orig_frames': True}), ('other chunk', {'chunk': 'c02'})):
        if ch is None:
            json.dump({k: v for k, v in base.items() if k != 'time'}, open(rp, 'w'))
        else:
            rec(**ch)
        r = run()
        ok('retime: malformed record (%s) refuses' % name, r.returncode != 0 and 'retime record' in (r.stdout + r.stderr),
           (r.stdout + r.stderr)[-300:])
    # coverage judged on the SOURCE span: a proof covering only draft-basis frames 1-50 refuses (55 > 50)
    rec(); open(os.path.join(proj, 'unit9-build', 'PROOF-FRAMES'), 'w').write('[1, 50]'); r = run()
    ok('retime: proof covering draft frames 1-50 but not source 1-55 refuses',
       r.returncode != 0 and 'do not cover chunk frames 1-55' in (r.stdout + r.stderr), (r.stdout + r.stderr)[-300:])
    os.remove(os.path.join(proj, 'unit9-build', 'PROOF-FRAMES'))
    # a chunk with no record still judged by the old rule (unretimed chunk passes on GEN SHA)
    _chunk(proj, 'u9', 'c02'); r = _rec(g, 'u9', 'c02', 'every-frame-compare', True)
    fc2 = json.load(open(os.path.join(proj, 'draft', 'u9', 'c02', 'film-checks.json')))['checks']['every-frame-compare']
    ok('retime: chunk without record passes the old way, no retime_sha256 key', r.returncode == 0 and 'retime_sha256' not in fc2,
       (r.stdout + r.stderr)[-300:])
    # the helper: writes a record the gate accepts; refuses a report naming another source
    os.remove(rp)
    src = os.path.join(proj, 'gen.blend'); open(src, 'wb').write(b'gen blend')
    rpt = os.path.join(proj, 'x.retime.json')
    good = {'src': src, 'dst': blend, 'pauses': [[10, -5]], 'old_frames': 100, 'new_frames': 95, 'curve_mismatches': 0,
            'src_sha256': _sha(src), 'dst_sha256': _sha(blend),
            'retime_property': {'orig_frames': 100, 'pauses': [[10, -5]]}}
    json.dump(good, open(rpt, 'w')); os.utime(src, (1, 1)); os.utime(blend, None)
    os.utime(rpt, (os.path.getmtime(blend) - 1,) * 2)
    h = lambda *a: subprocess.run([sys.executable, os.path.join(proj, 'draft', 'retime_record.py'), 'u9', 'c01', '--src', src,
                                   '--out', blend] + list(a), capture_output=True, text=True, timeout=60)
    r = h('--expect', '95', '--pauses', '[[10,-5]]'); w = json.load(open(rp)) if os.path.isfile(rp) else {}
    ok('retime_record.py: writes a record with source/output SHA of the files', r.returncode == 0 and w.get('source_sha256') == _sha(src)
       and w.get('output_sha256') == _sha(blend) and fgm.retime_record('u9', 'c01')[3] is None, r.stderr[-300:])
    for name, ch, args in (('report names another src', {'src': '/elsewhere.blend'}, []),
                           ('curve mismatches', {'curve_mismatches': 1}, []), ('expect differs', {}, ['--expect', '96']),
                           ('orig-from-plan property', {'retime_property': {'orig_frames': 99, 'pauses': [[10, -5]]}}, [])):
        os.path.exists(rp) and os.remove(rp); json.dump(dict(good, **ch), open(rpt, 'w')); os.utime(rpt, (os.path.getmtime(blend) - 1,) * 2)
        r = h(*args)
        ok('retime_record.py refuses: %s (nothing written)' % name, r.returncode == 2 and not os.path.exists(rp), r.stderr[-300:])
    # REV-U4-FILMGATE-RETIME plants: provenance hash-bound at production time, intended pauses pinned.
    # The report is (re)written after the save, so it is newer than the output; the dst hash, not mtime, judges.
    def plant(name, needle, args=('--expect', '95', '--pauses', '[[10,-5]]'), report=None):
        os.path.exists(rp) and os.remove(rp)
        json.dump(good if report is None else report, open(rpt, 'w'))
        os.utime(rpt, (os.path.getmtime(blend) - 1,) * 2)
        r = h(*args)
        ok('retime_record.py refuses: %s (nothing written)' % name,
           r.returncode == 2 and needle in r.stderr and not os.path.exists(rp), r.stderr[-300:])
    open(blend, 'wb').write(b'unretimed bytes replacing the copy'); os.utime(blend, None)
    plant('output replaced by unretimed bytes after the report', 'dst_sha256')
    open(blend, 'wb').write(b'retimed blend v1'); open(blend, 'ab').write(b'x'); os.utime(blend, None)
    plant('output edited after the report', 'dst_sha256')
    open(blend, 'wb').write(b'retimed blend v1'); os.utime(blend, None)
    open(src, 'wb').write(b'a different gen blend'); os.utime(src, (1, 1))   # restored old mtime
    plant('source replaced with restored old mtime', 'src_sha256')
    open(src, 'wb').write(b'gen blend'); os.utime(src, (1, 1))
    plant('report without dst_sha256 (predates hash binding)', 'dst_sha256',
          report={k: v for k, v in good.items() if k != 'dst_sha256'})
    plant('malformed --pauses', '--pauses', args=('--expect', '95', '--pauses', '[[10.0,-5]]'))
    for wrong in ([[119, -12]], [[500, -9], [1290, -3]]):   # same total 1950, wrong point(s): u4 pin
        plant('same-total wrong pauses %r at --expect 1950' % (wrong,), '--pauses',
              args=('--expect', '1950', '--pauses', '[[119,-9],[1290,-3]]'),
              report=dict(good, pauses=wrong, old_frames=1962, new_frames=1950,
                          retime_property={'orig_frames': 1962, 'pauses': wrong}))
    os.path.exists(rp) and os.remove(rp)
    json.dump(good, open(rpt, 'w'))          # report newer than the output (written after save): hash still binds
    r = h('--expect', '95', '--pauses', '[[10,-5]]')
    ok('retime_record.py: report newer than output records when dst_sha256 matches',
       r.returncode == 0 and os.path.exists(rp), r.stderr[-300:])


if __name__ == '__main__':
    tmp = tempfile.mkdtemp(prefix='draft-selftest-')
    try:
        ok('real default draft step is 3 (10 fps, Hadi H147 16:31)', D.DEFAULT_STEP == 3)
        D.DEFAULT_STEP = 2   # the DRAFT-PRESET/-2 tests below were written for step 2 (odd frames); kept as step-2 cases
        test_preset(tmp); test_chunks(); test_frames_and_assembly(tmp); test_provenance(tmp); test_audio(tmp)
        test_resolution(tmp); test_path_enumeration(tmp); test_input_binding(tmp); test_assembly_names_input(tmp)
        test_manifest_catalogue(tmp)
        D.DEFAULT_STEP = 3
        test_steps(tmp); test_samples(tmp); test_py311(); test_film_gate(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    bad = [r for r in RES if not r[1]]
    print('%s: %d/%d' % ('ALL PASS' if not bad else 'FAIL', len(RES) - len(bad), len(RES)))
    sys.exit(1 if bad else 0)
