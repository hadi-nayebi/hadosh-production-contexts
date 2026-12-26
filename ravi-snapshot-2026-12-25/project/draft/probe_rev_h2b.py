"""Variant of REV-DRAFT-PRESET probe H2 with --blend supplied, so the refusal must come from the audio binding."""
import os, sys, json, tempfile
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/draft'))
import draft_core as D, assemble_draft as A, selftest_draft as T
tmp = tempfile.mkdtemp(); root, table, blend = T._mk(tmp, 'p')
for secs, name in ((2 * 12 / 30, 'x2 (joined-film audio)'), (12 / 30 + 1, '+1 s'), (12 / 30 - 0.1, 'short')):
    wav = os.path.join(tmp, 'w.wav'); T.write_wav(wav, secs)
    try:
        A.main(['unit', '--root', root, '--unit', 'u9', '--frames', '12', '--wav', wav, '--blend', blend, '--out', os.path.join(tmp, 'o.mp4')])
        print('H2b HOLE', name)
    except SystemExit as e:
        print('H2b closed', name, ':', e)
