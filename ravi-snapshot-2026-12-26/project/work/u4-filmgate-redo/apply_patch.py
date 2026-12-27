#!/usr/bin/env python3
"""Apply REV-U4-FILMGATE-RETIME must-fixes atomically (temp+rename per file)."""
import os, sys
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def patch(rel, pairs):
    p = os.path.join(PROJ, rel)
    s = open(p).read()
    for old, new in pairs:
        assert s.count(old) == 1, (rel, s.count(old), old[:80])
        s = s.replace(old, new)
    tmp = p + '.tmp-u4-filmgate-redo'
    with open(tmp, 'w') as f:
        f.write(s); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, p)
    print('patched', rel)

patch('kit/retime_scene.py', [
    ("import bpy, sys, json, argparse, bisect, os, time",
     "import bpy, sys, json, argparse, bisect, os, time, hashlib\n\n"
     "def sha256_file(path):\n"
     "    h = hashlib.sha256()\n"
     "    with open(path, 'rb') as f:\n"
     "        for chunk in iter(lambda: f.read(1 << 20), b''):\n"
     "            h.update(chunk)\n"
     "    return h.hexdigest()"),
    ("    rep = dict(src=src, dst=dst, scene=sc.name, pauses=pauses, old_frames=n0, new_frames=N)",
     "    rep = dict(src=src, dst=dst, scene=sc.name, pauses=pauses, old_frames=n0, new_frames=N,\n"
     "               src_sha256=sha256_file(src))   # provenance bound at production time (REV-U4-FILMGATE-RETIME)"),
    ("""    rep['seconds'] = round(time.time() - t0, 1)
    json.dump(rep, open(os.path.splitext(dst)[0] + '.retime.json', 'w'), indent=1, default=str)
    print('RETIME', json.dumps({k: rep[k] for k in ('old_frames', 'new_frames', 'curves', 'keys_moved',
          'keys_removed_in_dropped_frames', 'actions_made_local', 'fractional_keys', 'curve_mismatches', 'seconds')}))
    if bad:
        print('RETIME FAIL', bad[:5]); sys.exit(1)
    bpy.ops.wm.save_as_mainfile(filepath=dst, relative_remap=True)
    print('RETIME SAVED', dst)""",
     """    rep['seconds'] = round(time.time() - t0, 1)
    report_path = os.path.splitext(dst)[0] + '.retime.json'
    print('RETIME', json.dumps({k: rep[k] for k in ('old_frames', 'new_frames', 'curves', 'keys_moved',
          'keys_removed_in_dropped_frames', 'actions_made_local', 'fractional_keys', 'curve_mismatches', 'seconds')}))
    if bad:
        json.dump(rep, open(report_path, 'w'), indent=1, default=str)   # no dst_sha256: nothing was saved
        print('RETIME FAIL', bad[:5]); sys.exit(1)
    bpy.ops.wm.save_as_mainfile(filepath=dst, relative_remap=True)
    rep['dst_sha256'] = sha256_file(dst)   # hashed after save; report (re)written after save
    rep['seconds'] = round(time.time() - t0, 1)
    json.dump(rep, open(report_path, 'w'), indent=1, default=str)
    print('RETIME SAVED', dst)"""),
    ("and nothing is saved. A JSON report is written beside DST.",
     "and nothing is saved. A JSON report is written beside DST after the save, carrying src_sha256 (hashed\n"
     "before editing) and dst_sha256 (hashed after save) so draft/retime_record.py can refuse any file\n"
     "replaced or edited after the retime run (REV-U4-FILMGATE-RETIME)."),
])

patch('draft/retime_record.py', [
    ("  python3 draft/retime_record.py UNIT CHUNK --src GEN.blend --out RETIMED.blend [--expect N]",
     "  python3 draft/retime_record.py UNIT CHUNK --src GEN.blend --out RETIMED.blend [--expect N] [--pauses '[[P,d],...]']"),
    ("""the report names exactly SRC and OUT, curve_mismatches == 0, the edit list re-computed by kit/retime_scene.py's own
order_from_pauses gives the report's new_frames (and --expect when given), the scene property it stored is the same
map (no --orig-from-plan form), and SRC was not modified after the report nor OUT before it. It then hashes SRC and
OUT and writes draft/<unit>/<chunk>/retime.json atomically. film_gate re-hashes OUT at every record/deliver.""",
     """the report names exactly SRC and OUT, curve_mismatches == 0, the edit list re-computed by kit/retime_scene.py's own
order_from_pauses gives the report's new_frames (and --expect when given), the scene property it stored is the same
map (no --orig-from-plan form), --pauses when given is exactly the report's edit list (the intended pauses pinned
from the chunk table, not only the resulting total), and SRC/OUT still hash to the report's src_sha256/dst_sha256
(bound at production time by kit/retime_scene.py, dst hashed after save; a report without them refuses, re-run the
retime). It then writes draft/<unit>/<chunk>/retime.json atomically. film_gate re-hashes OUT at every record/deliver."""),
    ("    ap.add_argument('--expect', type=int)",
     "    ap.add_argument('--expect', type=int)\n"
     "    ap.add_argument('--pauses', help=\"intended edit list as JSON, e.g. '[[119,-9],[1290,-3]]'; refused on mismatch\")"),
    ("""    if a.expect is not None and n1 != a.expect:
        return refuse('retime report new_frames %d != --expect %d' % (n1, a.expect))
    if os.path.getmtime(src) > os.path.getmtime(rp):
        return refuse('source %s modified after the retime report (not the blend that was retimed)' % src)
    if os.path.getmtime(out) < os.path.getmtime(rp):
        return refuse('output %s older than the retime report (not the blend that run saved)' % out)
    rec = {'unit': a.unit, 'chunk': a.chunk, 'source_blend': src, 'source_sha256': fg.sha256(src),
           'output_blend': out, 'output_sha256': fg.sha256(out), 'pauses': pauses, 'orig_frames': n0,""",
     """    if a.expect is not None and n1 != a.expect:
        return refuse('retime report new_frames %d != --expect %d' % (n1, a.expect))
    if a.pauses is not None:
        try:
            want = json.loads(a.pauses)
        except ValueError:
            return refuse('--pauses %r is not JSON [[frame, delta], ...]' % a.pauses)
        if not (isinstance(want, list) and want and all(
                isinstance(w, list) and len(w) == 2 and type(w[0]) is int and type(w[1]) is int for w in want)):
            return refuse('--pauses %r is not a non-empty [[frame, delta], ...] list of integers' % a.pauses)
        if want != pauses:
            return refuse('retime report pauses %r != --pauses %r (not the intended edit list)' % (pauses, want))
    if os.path.getmtime(src) > os.path.getmtime(rp):
        return refuse('source %s modified after the retime report (not the blend that was retimed)' % src)
    hashes = {}
    for key, path, what in (('src_sha256', src, 'source'), ('dst_sha256', out, 'output')):
        bound = rep.get(key)
        if not (isinstance(bound, str) and len(bound) == 64
                and all(c in '0123456789abcdef' for c in bound)):
            return refuse('retime report %s %r is not a SHA-256 (report predates hash-bound provenance): '
                          're-run kit/retime_scene.py' % (key, bound))
        hashes[key] = fg.sha256(path)
        if hashes[key] != bound:
            return refuse('%s %s sha256 %s != retime report %s %s (not the blend that run %s)' % (
                what, path, hashes[key], key, bound, 'retimed' if key == 'src_sha256' else 'saved'))
    rec = {'unit': a.unit, 'chunk': a.chunk, 'source_blend': src, 'source_sha256': hashes['src_sha256'],
           'output_blend': out, 'output_sha256': hashes['dst_sha256'], 'pauses': pauses, 'orig_frames': n0,"""),
])

patch('draft/DRAFT-METHOD.md', [
    ("from PROJ `python3 draft/retime_record.py u4 c01 --src <GEN chunk blend that was dumped> --out <retimed copy rendered by render_chunk.sh> --expect 1950`",
     "from PROJ `python3 draft/retime_record.py u4 c01 --src <GEN chunk blend that was dumped> --out <retimed copy rendered by render_chunk.sh> --expect 1950 --pauses '[[119,-9],[1290,-3]]'`"),
    ("It reads the report the retime wrote beside the copy (`<copy>.retime.json`: src/dst must be exactly these files, curve_mismatches 0, plain `--pauses` map)",
     "It reads the report the retime wrote beside the copy (`<copy>.retime.json`: src/dst must be exactly these files and still hash to the report's src_sha256/dst_sha256 bound at retime time, curve_mismatches 0, plain `--pauses` map exactly the pinned `[[119,-9],[1290,-3]]` from draft/u4/chunks.json)"),
])

patch('draft/selftest_draft.py', [
    ("""    good = {'src': src, 'dst': blend, 'pauses': [[10, -5]], 'old_frames': 100, 'new_frames': 95, 'curve_mismatches': 0,
            'retime_property': {'orig_frames': 100, 'pauses': [[10, -5]]}}""",
     """    good = {'src': src, 'dst': blend, 'pauses': [[10, -5]], 'old_frames': 100, 'new_frames': 95, 'curve_mismatches': 0,
            'src_sha256': _sha(src), 'dst_sha256': _sha(blend),
            'retime_property': {'orig_frames': 100, 'pauses': [[10, -5]]}}"""),
    ("    r = h('--expect', '95'); w = json.load(open(rp)) if os.path.isfile(rp) else {}",
     "    r = h('--expect', '95', '--pauses', '[[10,-5]]'); w = json.load(open(rp)) if os.path.isfile(rp) else {}"),
    ("""    json.dump(good, open(rpt, 'w'))          # report newer than the output: not the blend that run saved
    r = h()
    ok('retime_record.py refuses an output older than its report', r.returncode == 2 and 'older than the retime report' in r.stderr, r.stderr[-300:])""",
     """    # REV-U4-FILMGATE-RETIME plants: provenance hash-bound at production time, intended pauses pinned.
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
       r.returncode == 0 and os.path.exists(rp), r.stderr[-300:])"""),
])
print('ALL PATCHED')
