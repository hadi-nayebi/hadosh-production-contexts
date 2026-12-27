"""known_bad_shapes catalogue over chk_camera rig branch, base = U3 rail matrix at f1022.
Run from PROJ: python3 work/kit-check-camera-curved-rail/catalogue.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, os.path.join(ROOT, 'kit')); sys.path.insert(0, OPS)
import numpy as np
import selftest_checks as ST
import spec_eval as E
import known_bad_shapes as KBS

S3 = ST._load(os.path.join(ROOT, 'unit3-build/spec'))
base = {'matrix': E.camera_rig_matrix(S3['camera'], 1022).tolist()}

def check(b):
    try:
        M = np.asarray(b['matrix'], float)
    except Exception:
        return False
    ok, _ = ST.chk_camera(S3, lambda S_, f: M, frames=[1022])
    return ok

# Not applicable: base is one 4x4 camera matrix; no declared evidence list, duplicate
# identities, int/bool fields, one-sided sets, identity swaps, spans, timestamps,
# containers-as-records or extents exist in the provider contract chk_camera consumes.
NA = ['declared_evidence_skipped', 'duplicate_keep_last', 'bool_fraction_as_int',
      'one_side_only', 'identity_swap_count_preserving', 'boundary_and_span',
      'timestamp_value', 'wrong_container', 'extent_vs_origin']
ALLOW = {('set_equality_both_ways', '<root> extra entry invented'):
         'wrapper dict is a catalogue harness only; chk_camera consumes a provider '
         'callable returning a matrix, there is no record whose extra keys could pass'}
try:
    rep = KBS.assert_all_fail(check, base, allow_surviving=ALLOW, allow_not_applicable=NA)
    print('CATALOGUE ALL PASS', rep)
except AssertionError as e:
    print('CATALOGUE FAIL:', e)
    sys.exit(1)
