"""REV-DRAFT-PRESET-3 probes. Blender semantics (readfile.cc fix_relpaths_library): after load, EVERY
Library.filepath (direct and indirect) that is relative is re-made relative to the MAIN blend file.

Moved under draft/ by SYS-CI-FILM-INPUTS (REV-SYS-GATE-FILM-ONLY-2 flag 3): draft-selftest is a
film-tier CI check and must not depend on reviewer scratch in ops/. draft_core is resolved from
this file's own directory, so a CI snapshot runs the snapshot's draft_core, never the live tree."""
import os, sys, tempfile, types, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draft_core as D
NS = types.SimpleNamespace
res = []
def rec(name, ok, detail): res.append((name, ok, detail)); print(('PASS' if ok else 'HOLE'), name, '-', detail)
class FD:
    def __init__(s, **k):
        for a in ('libraries','images','fonts','volumes','cache_files','movieclips'): setattr(s, a, k.get(a, []))
t = tempfile.mkdtemp()
P = os.path.join(t, 'proj'); os.makedirs(P + '/unit3-build/assets'); os.makedirs(P + '/kit/assets')
shot = P + '/unit3-build/Picture-03-GEN.blend'; open(shot, 'wb').write(b'shot')
props = P + '/unit3-build/assets/u3_props.blend'; open(props, 'wb').write(b'props')
grid = P + '/kit/assets/grid.blend'; open(grid, 'wb').write(b'grid v1')
tex = P + '/kit/assets/tex.png'; open(tex, 'wb').write(b'png')
# Blender after load: direct u3_props '//assets/u3_props.blend'; indirect grid (linked by u3_props) re-made
# relative to MAIN: '//../kit/assets/grid.blend'
l1 = NS(name='u3_props.blend', filepath='//assets/u3_props.blend', parent=None, packed_file=None)
l2 = NS(name='grid.blend', filepath='//../kit/assets/grid.blend', parent=l1, packed_file=None)
# H1: valid draft blocked
try:
    got = D.input_files(FD(libraries=[l1, l2]), shot); paths = [p for _, p, _ in got]
    rec('H1 indirect lib resolved like Blender', grid in paths, 'resolved %s' % paths)
except SystemExit as e:
    rec('H1 indirect lib resolved like Blender', False, str(e))
try:
    D.collect_inputs(FD(libraries=[l1, l2]), shot); rec('H1b collect_inputs accepts valid scene', True, 'ok')
except SystemExit as e:
    rec('H1b collect_inputs accepts valid scene', False, 'REFUSED valid scene: ' + str(e)[:160])
# H2: wrong file hashed when a stale copy sits at the parent-relative location
wrong = os.path.normpath(os.path.join(os.path.dirname(props), '../kit/assets/grid.blend'))
os.makedirs(os.path.dirname(wrong), exist_ok=True); open(wrong, 'wb').write(b'stale copy')
try:
    ins = D.collect_inputs(FD(libraries=[l1, l2]), shot)
    bound = [x['path'] for x in ins if x['kind'] == 'library']
    rec('H2 real grid.blend bound (edit would supersede)', grid in bound, 'bound %s' % bound)
except SystemExit as e:
    rec('H2 real grid.blend bound', False, str(e))
# H3: image owned by indirect library: Blender resolves '//tex.png' against grid.blend's real dir
img = NS(name='tex', filepath='//tex.png', library=l2, users=1, packed_file=None, source='FILE')
os.remove(wrong)
try:
    got = D.input_files(FD(libraries=[l1, l2], images=[img]), shot)
    ip = [p for k, p, _ in got if k == 'image']
    rec('H3 image in indirect lib resolved like Blender', ip == [tex], 'resolved %s' % ip)
except SystemExit as e:
    rec('H3 image in indirect lib', False, str(e)[:160])
# Hold/grid probes on live Unit 3 chunk starts (CHUNKS.json round 2)
starts = [1, 843, 1301, 2189, 2949, 3471]; ends = [s - 1 for s in starts[1:]] + [4084]
ch = [{'id': 'c%02d' % (i + 1), 'start': s, 'end': e} for i, (s, e) in enumerate(zip(starts, ends))]
ok, det = True, []
for c in ch:
    rf = D.render_frames(c, 3); hf = D.held_frames(c, 3)
    if rf[0] != c['start'] or len(hf) != c['end'] - c['start'] + 1 or any(not (c['start'] <= h <= c['end']) for h in hf):
        ok = False; det.append(c['id'])
    if max(b - a for a, b in zip(rf, rf[1:]) or [0]) > 3 or any(t - h >= 3 for t, h in zip(range(c['start'], c['end'] + 1), hf)):
        ok = False; det.append(c['id'] + ' hold>3')
    args = D.blender_frame_args(c, 3)
    exp = ([] if D.on_grid(c['start'], 3) else ['-f', str(c['start'])])
    if args[:len(exp)] != exp: ok = False; det.append(c['id'] + ' args')
rec('G1 U3 chunks step3: start rendered, holds<=3, in-chunk only, total frames', ok and sum(len(D.held_frames(c, 3)) for c in ch) == 4084, det or 'ok')
w = [D.chunk_audio_window(c) for c in ch]
rec('G2 audio windows tile unit exactly at step 3', all(abs(a[1] - b[0]) < 1e-12 for a, b in zip(w, w[1:])) and w[0][0] == 0 and abs(w[-1][1] - 4084 / 30) < 1e-9, 'ok')
# G3 single-frame chunk and chunk ending right after off-grid start
c = {'id': 'c01', 'start': 5, 'end': 5}
rec('G3 one-frame off-grid chunk', D.render_frames(c, 3) == [5] and D.blender_frame_args(c, 3) == ['-f', '5'], str(D.blender_frame_args(c, 3)))
# SYS-CI-FILM-INPUTS: results go to a temp dir, never beside the probe (a film check must not
# write into the live draft/ tree); selftest_draft.py judges the PASS/HOLE lines on stdout.
json.dump([{'probe': n, 'pass': o, 'detail': str(d)} for n, o, d in res],
          open(os.path.join(tempfile.mkdtemp(), 'probe.json'), 'w'), indent=1)
print('holes', sum(1 for r in res if not r[1]), 'of', len(res))
