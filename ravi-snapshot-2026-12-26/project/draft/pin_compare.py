#!/usr/bin/env python3
"""Write a unit's compare pin from a TRACED honest run (KIT-BUILD-NO-CI-GATE-4).

    python3 draft/pin_compare.py UNIT SCRIPT DUMP_DIR GEN_LABEL REF_LABEL PROOF_JOB --by JOB [--note TEXT] [--write]
        [--chunk CHUNK] [--ref-dump-dir REF_DUMP_DIR]

Runs SCRIPT under draft/trace_open.py with the standard args (DUMP_DIR --gen GEN --ref REF --out <tmp>; with
--ref-dump-dir, for a split reference dump like Unit 6's, --ref <REF_DUMP_DIR>/<REF> and the pin declares
ref_dump_dir + --ref {ref_prefix}), lists every
project file it read for reading other than the script, the GEN/reference dump files and its own proof, and writes
draft/<UNIT>/compare.json (or draft/<UNIT>/<CHUNK>/compare.json with --chunk, for a chunk drawn from its own GEN
blend) with inputs_sha256 = {path: SHA-256} of exactly those files. Never a hand list. Refuses
(exit 4, no pin) when the honest run is not PASS with integer n_fails 0 and no fails/failures, read a non-system file outside the project,
listed a folder or started a process, the GEN header has no files_sha256 seal, or any input changed during the run.
Without --write it prints the pin it would write. A pin is written only by a reviewed job (named with --by).
"""
import json
import os
import sys
import tempfile
from zoneinfo import ZoneInfo
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film_gate as G  # noqa: E402


def die(msg):
    print('pin_compare REFUSED: ' + msg, file=sys.stderr)
    sys.exit(4)


def main(argv):
    flags = {}
    pos = []
    i = 0
    while i < len(argv):
        if argv[i] in ('--by', '--note', '--chunk', '--ref-dump-dir'):
            if i + 1 >= len(argv):
                die('%s needs a value' % argv[i])
            flags[argv[i]] = argv[i + 1]; i += 2
        elif argv[i] == '--write':
            flags['--write'] = True; i += 1
        else:
            pos.append(argv[i]); i += 1
    if len(pos) != 6 or '--by' not in flags:
        print(__doc__, file=sys.stderr); return 4
    unit, script, dump_dir, gen, ref, proof_job = pos
    real = G._project_file(script)
    if real is None:
        die('script %s is not a regular file inside the project' % script)
    if not G.compare_script_ok(unit, real):
        die('script %s is not the %s GEN compare (unit%s-build/compare_gen_*.py or compare_u%s.py)'
            % (script, unit, unit[1:], unit[1:]))
    script = os.path.relpath(real, G.PROJECT)
    dd = os.path.realpath(os.path.join(G.PROJECT, dump_dir))
    rdd = os.path.realpath(os.path.join(G.PROJECT, flags['--ref-dump-dir'])) if '--ref-dump-dir' in flags else dd
    if not (rdd.startswith(G.PROJECT + os.sep) and os.path.isdir(rdd)):
        die('ref_dump_dir %r is not a folder inside the project' % flags.get('--ref-dump-dir'))
    gh, why = G._header(dd, gen)
    if gh is None:
        die(why)
    why = G.gen_seal_problem(dd, gen, gh)
    if why:
        die(why)
    rh, why = G._header(rdd, ref)
    if rh is None:
        die(why)
    gen_before = G.dump_files(dd, gen)
    ref_files = G.dump_files(rdd, ref)
    script_sha = G.sha256(real)
    with tempfile.TemporaryDirectory(prefix='pin-compare-') as tmp:
        proof, trace = os.path.join(tmp, 'proof.json'), os.path.join(tmp, 'trace.json')
        argv_c = [real, dd, '--gen', gen, '--ref',
                  os.path.join(rdd, ref) if '--ref-dump-dir' in flags else ref, '--out', proof]
        rc, out = G.run_traced(argv_c, trace)
        try:
            t = json.load(open(trace))
        except (OSError, ValueError):
            die('no open-trace written (rc %s): %s' % (rc, out[-400:]))
        if t.get('processes'):
            die('the compare started a process (%s): its reads would be untraced' % t['processes'][0])
        inputs = {}
        for r in t['reads']:
            rp = os.path.realpath(r)
            if any(G._under(rp, root) for root in G.IGNORED_ROOTS) or rp in (os.path.realpath(proof), os.path.realpath(trace)):
                continue
            if os.path.isdir(rp) or not os.path.exists(rp) or rp == real:
                continue
            if (os.path.dirname(rp) == dd and os.path.basename(rp) in (set(gh['files_sha256']) | {gen + '.json'})) \
                    or (os.path.dirname(rp) == rdd and os.path.basename(rp) in set(ref_files)):
                continue
            if not G._under(rp, G.PROJECT):
                die('the compare read %s, outside the project (cannot be pinned)' % rp)
            inputs[os.path.relpath(rp, G.PROJECT)] = G.sha256(rp)
        if rc != 0:
            die('honest compare exited %s (a pin is written only from a PASS run): %s' % (rc, out[-400:]))
        try:
            pr = json.load(open(proof))
        except (OSError, ValueError):
            die('honest compare wrote no readable proof')
        # Mirror film_gate.proof_problem: a PASS verdict carrying fails/failures is not a PASS
        # proof, so it must not mint a pin either (record would refuse it, but the pin writer
        # is the first consumer and refuses by the same rule).
        if pr.get('verdict') != 'PASS' or pr.get('fails') or pr.get('failures') \
                or type(pr.get('n_fails')) is not int or pr['n_fails'] != 0 or pr.get('job') != proof_job:
            die('honest proof is not PASS/int n_fails 0/no fails/failures/job %s: %r' % (
                proof_job, {k: pr.get(k) for k in ('job', 'verdict', 'n_fails', 'fails', 'failures')}))
        if G.sha256(real) != script_sha or G.dump_files(dd, gen) != gen_before or G.dump_files(rdd, ref) != ref_files:
            die('script or a dump file changed during the honest run')
        for rel, h in inputs.items():
            if G.sha256(os.path.join(G.PROJECT, rel)) != h:
                die('input %s changed during the honest run' % rel)
        pin = {'unit': unit, 'script': script, 'script_sha256': script_sha,
               'dump_dir': os.path.relpath(dd, G.PROJECT), 'gen_label': gen, 'ref_label': ref,
               'ref_source_sha256': rh.get('sha256_before'), 'ref_files_sha256': ref_files,
               'inputs_sha256': dict(sorted(inputs.items())),
               'args': ['{dump_dir}', '--gen', '{gen}', '--ref',
                        '{ref_prefix}' if '--ref-dump-dir' in flags else '{ref}', '--out', '{out}'],
               'proof_job': proof_job,
               'pinned_by': flags['--by'],
               'pinned_at': datetime.now(ZoneInfo('America/New_York')).isoformat(timespec='seconds')}
        if '--ref-dump-dir' in flags:
            pin['ref_dump_dir'] = os.path.relpath(rdd, G.PROJECT)
        if '--note' in flags:
            pin['note'] = flags['--note']
        why = G.inputs_shape_problem(pin)
        if why:
            die(why)
        text = json.dumps(pin, indent=1, sort_keys=True) + '\n'
        if flags.get('--write'):
            dst = os.path.join(G.DRAFT, unit, flags['--chunk'], G.PIN) if flags.get('--chunk') \
                else os.path.join(G.DRAFT, unit, G.PIN)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst + '.tmp', 'w').write(text)
            os.replace(dst + '.tmp', dst)
            _, _, why = G.read_pin(unit, flags.get('--chunk'))
            if why:
                die('pin written but does not validate: ' + why)
            print('pinned %s: %d inputs, honest PASS frames %s -> %s' % (unit, len(inputs), pr.get('frames'), dst))
        else:
            sys.stdout.write(text)
        return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
