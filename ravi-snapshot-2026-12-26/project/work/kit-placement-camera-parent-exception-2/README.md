# KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION-2 (Dec 26, 2026)

Redo of KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION, scope exactly the
reviewer's MUST-FIX (work/rev-kit-placement-camera-parent-exception/
README.md): `cam_ok` in kit/check_expect.py placement_problems raised
AttributeError when the camera's layout entry was not a dict, so the
check judged none of the 1443 placement objects instead of returning
named problems.

## Known-bad first

from PROJ `python3 work/kit-placement-camera-parent-exception-2/probe.py`
before the fix (before.log): camera layout entry ['x'], 'unit_camera'
and 42 each ERROR AttributeError, no camera_object problem named;
the falsy entries 0, '', False, None already named problems through
the old `or {}` default. The same-shape archive site (non-dict parent
layout entry, child '01 | enamel') also ERROR AttributeError.

## Fix

- `kit/check_expect.py`: cam_ok reads the camera entry only when it
  is a dict (`isinstance(cam_entry, dict)`); a non-dict camera entry
  makes cam_ok False, so the existing camera_object problem is named
  and no exception applies. Basis judging is unchanged.
- Same guard at the archive same-shape site: the parent entry is read
  only when it is a dict, in both the parent-library role read and
  the no-library-coverage problem; a non-dict parent entry yields
  group None and a named problem, never a raise.
- `kit/selftest_checks.py` guard enumeration: camera entry ['x'], 0
  and 'unit_camera' plants beside the first-round camera_exception
  mutations, each requiring a new problem naming the camera and no
  camera_parent_exception counted.
- Diffs against check_expect.py.before / selftest_checks.py.before
  beside this file.

## Proof

from PROJ `python3 work/kit-placement-camera-parent-exception-2/probe.py`
(probe.log, rerun.log diff-empty): PROBE PASS. Live placement
problems total 0, camera_parent_exception 2 of placement 1443
(B033, Flash) unchanged. Every non-dict camera entry shape now
returns problems 4 naming B033 and Flash plus the camera_object
problem, exception not applied. Parent entry ['x'] returns named
problems, exception count still 2.

Selftests (selftest.log): Unit 1 PASS 32/32, Unit 2 PASS 26/26,
Unit 3 FAIL 25/26, the one failure the pre-existing spec-layers TODO
(owner LOCK-U3), outside this boundary, same as first round.

## Named limits

- Container shapes above the entry level (layout/anim/assets not a
  dict, unhashable group) still raise; no live caller passes them
  (only caller kit/selftest_checks.py passes spec dicts, reviewer
  census first round), and they are outside the redo scope. Disposition:
  dropped with reason unless a caller ever feeds untrusted containers.
- Exception judged on declared shape, GEN re-parenting proven by
  composition verify (first-round limit, unchanged).
- known_bad_shapes catalogue boundary excludes kit checks themselves
  (first-round limit, unchanged); probe + guard enumeration are the floor.
