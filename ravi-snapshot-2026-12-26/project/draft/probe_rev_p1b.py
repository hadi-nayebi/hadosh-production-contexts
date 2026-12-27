"""REV-DRAFT-PRESET-2 P1 with the Blender stage simulated (prep -> bind -> draw), plus a preset-script edit.
Plain Python, temp dirs, no Blender. Each case must supersede every frame before the re-draw."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draft_core as D, selftest_draft as T
NS, FD = T.NS, T.FakeData
for case in ('library edit, shot unchanged', 'kit render_preset.py edit', 'draft_preset.py edit', 'draft_core.py edit'):
    tmp = tempfile.mkdtemp()
    sc = [os.path.join(tmp, n) for n in ('render_preset.py', 'draft_preset.py', 'draft_core.py')]
    for q in sc:
        open(q, 'w').write('# v1')
    D.SCRIPT_INPUTS = tuple(sc)
    shot = os.path.join(tmp, 'shot.blend'); open(shot, 'wb').write(b'SHOT-v1')
    lib = os.path.join(tmp, 'lib.blend'); open(lib, 'wb').write(b'LIB-v1 sign colour A')
    data = FD(libraries=[NS(name='lib', filepath='//lib.blend', parent=None, packed_file=None)])
    c = {'id': 'c01', 'start': 1, 'end': 12}; fo = os.path.join(tmp, 'u9', 'c01'); os.makedirs(fo)
    D.prep_chunk(fo, 'u9', c, shot); D.bind_inputs(fo, 'u9', 'c01', shot, D.collect_inputs(data, shot))
    for f in D.render_frames(c):
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(T.png(*D.draft_size(), (200, 0, 0)))
    target = {'library edit, shot unchanged': lib, 'kit render_preset.py edit': sc[0], 'draft_preset.py edit': sc[1],
              'draft_core.py edit': sc[2]}[case]
    open(target, 'ab').write(b' the fix')
    chk = D.manifest_problems(fo, 'u9', c, D.sha256_file(shot))
    r = D.prep_chunk(fo, 'u9', c, shot)
    D.bind_inputs(fo, 'u9', 'c01', shot, D.collect_inputs(data, shot))
    left = [x for x in os.listdir(fo) if x.startswith('f_')]
    print('%-32s check before redraw: %s | prep moved %s | left %s | %s' % (
        case, 'refused naming ' + os.path.basename(target) if any(os.path.basename(target) in x for x in chk) else chk,
        r['moved'], left, 'closed' if r['moved'] == D.render_frames(c) and not left else 'HOLE'))
