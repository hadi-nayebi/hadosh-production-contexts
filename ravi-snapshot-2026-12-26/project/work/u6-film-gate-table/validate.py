#!/usr/bin/env python3
"""Validate draft/u6 table + pin with draft_core/film_gate's own loaders.

Prints every verdict, including the refusals that block recording today.
Exit 0 only when the table validates AND the pin's own shape/inputs/seal
checks pass; read_pin/record refusals are printed as named blockers, not
hidden (they are the pending interface fix, not a table defect).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'draft'))
import draft_core as D  # noqa: E402
import film_gate as G  # noqa: E402


def main():
    bad = 0
    table = json.load(open(os.path.join(ROOT, 'draft/u6/chunks.json')))
    problems = D.validate_chunks(table, table['frames'], unit='u6')
    print('validate_chunks problems', problems)
    bad += bool(problems)
    n, why = G.unit_frames('u6')
    print('film_gate unit_frames', n, why)
    bad += why is not None
    argv, why = G.draft_frames_argv('u6', 'c01')
    print('film_gate draft_frames_argv c01', argv, why)
    bad += why is not None

    pin = json.load(open(os.path.join(ROOT, 'draft/u6/compare.json')))
    print('pin keys', sorted(pin))
    print('pin keys == PIN_KEYS', set(pin) == G.PIN_KEYS)
    bad += set(pin) != G.PIN_KEYS
    print('inputs_shape_problem', G.inputs_shape_problem(pin))
    bad += G.inputs_shape_problem(pin) is not None
    print('inputs_problem', G.inputs_problem(pin, 'now'))
    bad += G.inputs_problem(pin, 'now') is not None
    print('script sha matches pin',
          G.sha256(os.path.join(ROOT, pin['script'])) == pin['script_sha256'])
    dd = os.path.join(ROOT, pin['dump_dir'])
    gh, why = G._header(dd, pin['gen_label'])
    print('gen header', None if gh is None else gh['frames'], why)
    print('gen_seal_problem', G.gen_seal_problem(dd, pin['gen_label'], gh))
    bad += G.gen_seal_problem(dd, pin['gen_label'], gh) is not None
    rh, why = G._header(os.path.join(ROOT, 'unit6-build/dump'), pin['ref_label'])
    print('ref header (unit6-build/dump)', None if rh is None else rh['frames'], why)
    print('ref source matches pin', rh['sha256_before'] == pin['ref_source_sha256'])
    print('ref files match pin',
          G.dump_files(os.path.join(ROOT, 'unit6-build/dump'), pin['ref_label'])
          == pin['ref_files_sha256'])

    loaded, pin_sha, why = G.read_pin('u6', 'c01')
    print('film_gate read_pin u6 c01 loaded', loaded is not None, 'refusal', why)
    m, why = G.chunk_manifest('u6', 'c01')
    print('chunk_manifest c01', None if m is None else (m['start'], m['end']), why)
    proof = os.path.join(ROOT, 'work/u6-film-gate-table/compare-proof-current.json')
    print('proof_problem current proof', G.proof_problem(proof, pin, m))
    print('validate bad', bad)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
