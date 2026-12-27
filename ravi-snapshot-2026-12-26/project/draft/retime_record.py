#!/usr/bin/env python3
"""retime_record.py - write the retime provenance record film_gate reads for a chunk drawn from a RETIMED copy of
the GEN blend (U4-FILMGATE-RETIME, Dec 26 2026).

  python3 draft/retime_record.py UNIT CHUNK --src GEN.blend --out RETIMED.blend [--expect N] [--pauses '[[P,d],...]']

Run it right after kit/retime_scene.py saved RETIMED.blend (and before or after render_chunk.sh). It reads the
report kit/retime_scene.py wrote beside the output (<out without .blend>.retime.json) and refuses by name unless:
the report names exactly SRC and OUT, curve_mismatches == 0, the edit list re-computed by kit/retime_scene.py's own
order_from_pauses gives the report's new_frames (and --expect when given), the scene property it stored is the same
map (no --orig-from-plan form), --pauses when given is exactly the report's edit list (the intended pauses pinned
from the chunk table, not only the resulting total), and SRC/OUT still hash to the report's src_sha256/dst_sha256
(bound at production time by kit/retime_scene.py, dst hashed after save; a report without them refuses, re-run the
retime). It then writes draft/<unit>/<chunk>/retime.json atomically. film_gate re-hashes OUT at every record/deliver.
Exit 0 written, 2 refused (nothing written).
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film_gate as fg  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('unit'); ap.add_argument('chunk')
    ap.add_argument('--src', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--expect', type=int)
    ap.add_argument('--pauses', help="intended edit list as JSON, e.g. '[[119,-9],[1290,-3]]'; refused on mismatch")
    a = ap.parse_args(argv)

    def refuse(why):
        print('RETIME RECORD REFUSED %s %s: %s' % (a.unit, a.chunk, why), file=sys.stderr)
        return 2

    src, out = os.path.abspath(a.src), os.path.abspath(a.out)
    for n, p in (('--src', src), ('--out', out)):
        if not os.path.isfile(p):
            return refuse('%s %s is not a file' % (n, p))
    if os.path.realpath(src) == os.path.realpath(out):
        return refuse('--src and --out are the same file')
    folder = fg.chunk_folder(a.unit, a.chunk)
    if not os.path.isdir(folder):
        return refuse('no chunk folder %s' % folder)
    rp = os.path.splitext(out)[0] + '.retime.json'
    try:
        rep = json.load(open(rp))
    except (OSError, ValueError) as e:
        return refuse('retime report %s unreadable (%s): run kit/retime_scene.py first' % (rp, e.__class__.__name__))
    if not isinstance(rep, dict):
        return refuse('retime report %s is not an object' % rp)
    if rep.get('src') != src or rep.get('dst') != out:
        return refuse('retime report names src %r dst %r, not %s %s' % (rep.get('src'), rep.get('dst'), src, out))
    if type(rep.get('curve_mismatches')) is not int or rep['curve_mismatches'] != 0:
        return refuse('retime report curve_mismatches %r is not the integer 0' % (rep.get('curve_mismatches'),))
    pauses, n0, n1 = rep.get('pauses'), rep.get('old_frames'), rep.get('new_frames')
    if not (type(n0) is int and type(n1) is int and n0 >= 1 and n1 >= 1):
        return refuse('retime report old_frames/new_frames %r %r are not positive integers' % (n0, n1))
    if rep.get('retime_property') != {'orig_frames': n0, 'pauses': pauses}:
        return refuse('retime report scene property %r is not the keyed map (orig_frames %r, pauses %r)' % (
            rep.get('retime_property'), n0, pauses))
    if a.expect is not None and n1 != a.expect:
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
           'output_blend': out, 'output_sha256': hashes['dst_sha256'], 'pauses': pauses, 'orig_frames': n0,
           'new_frames': n1, 'retime_report': rp, 'retime_report_sha256': fg.sha256(rp),
           'produced_by': 'draft/retime_record.py', 'time': time.strftime('%Y-%m-%dT%H:%M:%S%z')}
    dst = os.path.join(folder, fg.RETIME)
    tmp = dst + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(rec, f, indent=1)
    os.replace(tmp, dst)
    r, order, _, why = fg.retime_record(a.unit, a.chunk)     # the gate's own reader judges what was written
    if why or r is None:
        os.unlink(dst)
        return refuse('written record rejected by film_gate: %s (removed)' % why)
    print('RETIME RECORD %s %s: %s -> %s, %d -> %d frames, written %s' % (
        a.unit, a.chunk, rec['source_sha256'][:12], rec['output_sha256'][:12], n0, n1, dst))
    return 0


if __name__ == '__main__':
    sys.exit(main())
