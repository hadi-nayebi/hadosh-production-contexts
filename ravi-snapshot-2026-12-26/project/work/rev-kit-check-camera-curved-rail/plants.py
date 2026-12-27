import os, sys
sys.path.insert(0, 'kit')
import selftest_checks as ST, spec_eval as E
import numpy as np
S = ST._load('unit3-build/spec')
def run(name, prov):
    try:
        r = ST.chk_camera(S, prov)
        print(name, '->', r[0], r[1].get('bad', [])[:1])
    except Exception as ex:
        print(name, '-> CRASH', type(ex).__name__, ex)
run('string matrix', lambda S,f: [['x']*4]*4)
run('None provider', lambda S,f: None)
run('ragged list', lambda S,f: [[1,2],[3]])
run('huge 1e308', lambda S,f: np.full((4,4), 1e308))
run('bool identity-ish', lambda S,f: np.eye(4, dtype=bool))
run('correct list-of-lists', lambda S,f: E.camera_rig_matrix(S['camera'], f).tolist())
run('rot perturbed 1e-4', lambda S,f: E.camera_rig_matrix(S['camera'], f) + np.diag([1e-4,0,0,0]))
