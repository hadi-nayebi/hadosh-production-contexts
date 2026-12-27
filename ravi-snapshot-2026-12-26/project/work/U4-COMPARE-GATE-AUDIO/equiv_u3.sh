#!/bin/bash
# Equivalence: the U4 port on Unit 3's own inputs (U3 C1 GEN dump, v6 reference, U3 spec) must give
# the same verdict and judged counts as compare_gen_u3.py. From PROJ.
set -u
cd ~/workspace/projects/section-zero-blender
W=work/U4-COMPARE-GATE-AUDIO
python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen --gen gen --ref unit3-build/dump/v6 --out $W/equiv-u3.json > $W/equiv-u3.out; echo "u3 rc $?"
python3 unit4-build/compare_gen_u4.py unit3-build/dump-gen --gen gen --ref unit3-build/dump/v6 --spec unit3-build/spec --out $W/equiv-u4.json > $W/equiv-u4.out; echo "u4port rc $?"
python3 - <<'P'
import json
a=json.load(open('work/U4-COMPARE-GATE-AUDIO/equiv-u3.json')); b=json.load(open('work/U4-COMPARE-GATE-AUDIO/equiv-u4.json'))
print('u3 verdict', a['verdict'], 'n_fails', a['n_fails']); print('u4 verdict', b['verdict'], 'n_fails', b['n_fails'])
extra = {k: v for k, v in b['judged'].items() if k not in a['judged']}
same = {k: a['judged'][k] == b['judged'].get(k) for k in a['judged']}
print('judged equal per key', same); print('u4-only judged keys', extra)
print('fails equal', a['fails'] == b['fails'], 'declared_unjudged equal', a['declared_unjudged'] == b['declared_unjudged'])
print('EQUIV', 'PASS' if a['verdict'] == b['verdict'] and all(same.values()) and a['fails'] == b['fails'] else 'FAIL')
P
