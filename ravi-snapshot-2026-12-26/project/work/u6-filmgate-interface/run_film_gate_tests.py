#!/usr/bin/env python3
"""Run only the film-gate part of draft/selftest_draft.py (test_film_gate, which calls
test_classified_gate, test_delivery_binding, test_required_built, test_split_ref_compare,
test_chunk_pin, test_assemble_binding, test_retime_record).

The full selftest currently stops earlier in test_preset: kit/render_preset.py (sibling
DOF change, Dec 26 23:36) reads scene.get('sz_camera_dof') and the selftest fake scene
has no .get. That failure is outside this job; this runner proves the film-gate tests
themselves. Run from PROJ:
  render-slot/cpulock --job U6-FILMGATE-COMPARE-INTERFACE -- nice -n 15 python3 work/u6-filmgate-interface/run_film_gate_tests.py
"""
import os
import shutil
import sys
import tempfile

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, 'draft'))
import selftest_draft as S  # noqa: E402

tmp = tempfile.mkdtemp(prefix='film-gate-selftest-')
try:
    S.test_film_gate(tmp)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
bad = [r for r in S.RES if not r[1]]
print('%s: %d/%d film-gate checks' % ('ALL PASS' if not bad else 'FAIL',
                                      len(S.RES) - len(bad), len(S.RES)))
sys.exit(1 if bad else 0)
