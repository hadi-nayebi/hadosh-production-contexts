"""Known-bad catalogue probe for ci.gate_decision (SYS-CI-FILM-INPUTS self-probe).

Base: a synthetic green record over checks f1/f2 (film) + r1 (report), one kit file
and one non-Python film input recorded and unchanged. check(rep) truthy = gate admits.
Mutants of the record must refuse, except equivalent ones (fields the gate does not
read: suites verdict, kit verdict) which are triaged in the report output.
"""
import os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import ci
from known_bad_shapes import probe

CH = [('kit', 'f1', ci.ROOT, ['p', 'a.py'], 1), ('kit', 'f2', ci.ROOT, ['p', 'b.py'], 1),
      ('ops', 'r1', ci.OPS, ['p', 'c.py'], 1)]
TI = {'f1': ci.FILM, 'f2': ci.FILM, 'r1': ci.REPORT}
SHA = {'kit/x.py': 'a', 'draft/CHUNKS.json': 'b', ci.NONPY_MARKER: 'set-a'}
KEYS = {'kit/x.py', 'draft/CHUNKS.json'}
BASE = {'suites': {'kit': 'PASS'},
        'kit': {'verdict': 'PASS', 'kit_sha256': dict(SHA),
                'results': [{'name': 'f1', 'verdict': 'PASS'},
                            {'name': 'f2', 'verdict': 'PASS'},
                            {'name': 'r1', 'verdict': 'PASS'}]}}


def check(rep):
    return ci.gate_decision(rep, dict(SHA), KEYS, [], CH, TI)[0]


if __name__ == '__main__':
    rep = probe(check, BASE)
    for sid, r in sorted(rep.items()):
        print(sid, 'mutants', r['mutants'], 'survived', r['passed_wrong'],
              'crashed', r['crashed_detail'], 'na', r['not_applicable'])
