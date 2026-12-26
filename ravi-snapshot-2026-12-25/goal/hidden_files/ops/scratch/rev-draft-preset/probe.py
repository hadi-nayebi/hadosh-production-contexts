"""REV-DRAFT-PRESET probe: (1) stale valid frames from a pre-fix blend survive a chunk re-draw;
(2) a wrong unit wav (e.g. joined Units 1-2 audio, or another unit's mix) passes unit assembly."""
import os, sys, json, tempfile
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/draft'))
import draft_core as D, assemble_draft as A, selftest_draft as T
tmp = tempfile.mkdtemp(prefix='revdraft-'); root = os.path.join(tmp, 'draft'); n = 12
os.makedirs(os.path.join(root, 'u9'))
table = {'unit': 'u9', 'frames': n, 'chunks': [{'id': 'c01', 'start': 1, 'end': 6}, {'id': 'c02', 'start': 7, 'end': 12}]}
json.dump(table, open(D.table_path(root, 'u9'), 'w'))
for c in table['chunks']:
    fo = D.chunk_folder(root, 'u9', c['id']); os.makedirs(fo)
    for f in D.chunk_frames(c):   # frames drawn from the PRE-FIX blend
        open(os.path.join(fo, D.PATTERN % f), 'wb').write(T.png(640, 360, (200, 0, 0)))
c2 = table['chunks'][1]; fo2 = D.chunk_folder(root, 'u9', 'c02')
# the fix lands; render_chunk.sh runs prep then a use_overwrite=False render (draft_preset.py)
moved = D.quarantine_chunk(fo2, c2)
print('H1 stale frames quarantined before re-draw:', moved, '-> Blender with use_overwrite=False skips all',
      len(D.chunk_frames(c2)), 'existing frames; check problems =', D.frame_problems(fo2, c2))
print('H1', 'HOLE: re-draw after a fix keeps every pre-fix frame and passes check' if not moved and not D.frame_problems(fo2, c2) else 'closed')
# (2) wrong wav: 2x longer than the unit (e.g. a joined film's audio) passes unit assembly
wav = os.path.join(tmp, 'wrong.wav'); T.write_wav(wav, 2 * n / 30)
try:
    r = A.main(['unit', '--root', root, '--unit', 'u9', '--frames', str(n), '--wav', wav, '--out', os.path.join(tmp, 'u9.mp4')])
    print('H2 HOLE: unit draft accepted a wav twice the unit length (audio not bound to the unit mix):', r['audio_s'], r['video_s'])
except BaseException as e:
    print('H2 closed:', e)
