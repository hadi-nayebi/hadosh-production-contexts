#!/usr/bin/env python3
"""U6-FILM-GATE-TABLE: write draft/u6/chunks.json + draft/u6/compare.json.

Chunks are derived from work/u6-gen-inputs/chunks.json (GEN ranges + beats,
the retime map_B basis: v5g 2346 -> GEN 2323). The pin follows the exact
draft/u3/compare.json shape (film_gate PIN_KEYS). inputs_sha256 is traced
from a real compare_u6.py run on the current GEN dump, mirroring
draft/pin_compare.py's read classification -- except pin_compare refuses a
non-PASS run and this compare currently FAILs (C1 redraw pending), so the
pin is preparation only: its note says so, and no PASS is recorded.
--ref is omitted from args: compare_u6.py's default --ref is the reference
prefix unit6-build/dump/v5g, while film_gate would substitute the bare
ref_label 'v5g', which compare_u6 would resolve to <root>/v5g.
"""
import json
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'draft'))
import film_gate as G  # noqa: E402

WORK = os.path.join(ROOT, 'work/u6-film-gate-table')
SCRIPT = 'unit6-build/compare_u6.py'
DUMP_DIR = 'unit6-build/dump-gen'
REF_DIR = os.path.join(ROOT, 'unit6-build/dump')
GEN, REF, PROOF_JOB = 'gen', 'v5g', 'U6-GEN-C1'


def main():
    src = json.load(open(os.path.join(ROOT, 'work/u6-gen-inputs/chunks.json')))
    chunks = [{'id': 'c%02d' % (i + 1), 'start': c['gen'][0], 'end': c['gen'][1],
               'beats': c['beats']} for i, c in enumerate(src['chunks'])]
    table = {
        'unit': 'u6',
        'frames': src['gen_length'],
        'source': ('U6-FILM-GATE-TABLE Dec 26 2026: GEN basis %d frames '
                   '(work/u6-gen-inputs/chunks.json gen ranges + beats; '
                   'retime map_B v5g 2346 -> GEN %d, '
                   'work/u6-gen-inputs/retime.json). Draft basis = GEN basis; '
                   'the reference retime lives inside compare_u6.py, so no '
                   'film_gate retime record applies.'
                   % (src['gen_length'], src['gen_length'])),
        'chunks': chunks,
    }
    os.makedirs(os.path.join(ROOT, 'draft/u6'), exist_ok=True)
    with open(os.path.join(ROOT, 'draft/u6/chunks.json'), 'w') as f:
        f.write(json.dumps(table, indent=1) + '\n')
    print('chunks.json frames', table['frames'],
          ' '.join('%s %d-%d beats %s' % (c['id'], c['start'], c['end'],
                                          ','.join(c['beats']))
                   for c in chunks))

    proof = os.path.join(WORK, 'compare-proof-current.json')
    trace = os.path.join(WORK, 'compare-trace-current.json')
    argv = [os.path.join(ROOT, SCRIPT), os.path.join(ROOT, DUMP_DIR),
            '--gen', GEN, '--ref', 'unit6-build/dump/v5g', '--out', proof]
    rc, out = G.run_traced(argv, trace)
    sys.stdout.write(out)
    pr = json.load(open(proof))
    print('compare rc', rc, 'verdict', pr['verdict'],
          'failures', len(pr['failures']),
          'failure_kinds', json.dumps(pr['failure_kinds'], sort_keys=True),
          'frame_range', pr['frame_range'], 'job', pr['job'])
    for f in pr['failures']:
        print(' failure', f['kind'], f['object'], 'frames', f['frames'],
              f['first_gen'], '-', f['last_gen'])

    # inputs: pin_compare.py's classification, widened only to exclude the
    # reference dump files in their own folder (unit6-build/dump/v5g.*),
    # which the pin carries as ref_files_sha256.
    t = json.load(open(trace))
    assert not t['processes'], t['processes']
    script_real = os.path.realpath(os.path.join(ROOT, SCRIPT))
    dd = os.path.realpath(os.path.join(ROOT, DUMP_DIR))
    gh, why = G._header(dd, GEN)
    assert gh is not None, why
    rh, why = G._header(REF_DIR, REF)
    assert rh is not None, why
    ref_files = G.dump_files(REF_DIR, REF)
    inputs = {}
    for r in t['reads']:
        rp = os.path.realpath(r)
        if any(G._under(rp, root) for root in G.IGNORED_ROOTS) \
                or rp in (os.path.realpath(proof), os.path.realpath(trace)):
            continue
        if os.path.isdir(rp) or not os.path.exists(rp) or rp == script_real:
            continue
        if os.path.dirname(rp) == dd and os.path.basename(rp) in \
                (set(gh['files_sha256']) | {GEN + '.json'}):
            continue
        if os.path.dirname(rp) == os.path.realpath(REF_DIR) and \
                os.path.basename(rp) in ref_files:
            continue
        assert G._under(rp, ROOT), rp
        inputs[os.path.relpath(rp, ROOT)] = G.sha256(rp)
    print('traced inputs', len(inputs), 'named_unjudged 0')
    for rel in sorted(inputs):
        print(' input', rel, inputs[rel])
    print('ref files', len(ref_files))
    for name in sorted(ref_files):
        print(' ref', name, ref_files[name])
    print('gen header frames', gh['frames'], 'ref header frames', rh['frames'])

    pin = {
        'unit': 'u6',
        'script': SCRIPT,
        'script_sha256': G.sha256(script_real),
        'dump_dir': DUMP_DIR,
        'gen_label': GEN,
        'ref_label': REF,
        'ref_source_sha256': rh['sha256_before'],
        'ref_files_sha256': ref_files,
        'inputs_sha256': dict(sorted(inputs.items())),
        'args': ['{dump_dir}', '--gen', '{gen}', '--out', '{out}'],
        'proof_job': PROOF_JOB,
        'pinned_by': 'U6-FILM-GATE-TABLE',
        'pinned_at': datetime.now(ZoneInfo('America/New_York')).isoformat(
            timespec='seconds'),
        'note': ('PREPARATION ONLY, no PASS: pinned before the C1 redraw '
                 '(houseboat alpha + Mean geometry); compare on the current '
                 'GEN dump FAILs, and film_gate read_pin refuses this pin '
                 '(script name is not compare_gen_*, reference dump lives '
                 'outside dump_dir, compare proof lacks n_fails/frames). '
                 'Re-pin with draft/pin_compare.py after the redraw and the '
                 'film_gate/compare interface fix; see '
                 'work/u6-film-gate-table/README.md. args omits --ref: '
                 'compare_u6.py defaults to unit6-build/dump/v5g.'),
    }
    why = G.inputs_shape_problem(pin)
    assert why is None, why
    with open(os.path.join(ROOT, 'draft/u6/compare.json'), 'w') as f:
        f.write(json.dumps(pin, indent=1, sort_keys=True) + '\n')
    print('compare.json script', pin['script'], pin['script_sha256'])
    print('compare.json dump_dir', pin['dump_dir'], 'gen', GEN, 'ref', REF,
          'ref_source', pin['ref_source_sha256'], 'proof_job', PROOF_JOB)
    return 0


if __name__ == '__main__':
    sys.exit(main())
