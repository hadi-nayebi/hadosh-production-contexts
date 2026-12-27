# REV-KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION (Dec 26, 2026)

Verdict: **shortcut** — one must-fix. Evidence: `census.py`/`census.log`
and `probe-rerun.log` beside this file; builder evidence
`work/kit-placement-camera-parent-exception/`.

## Critical list covered

- Real product: builder probe re-run from PROJ
  `python3 work/kit-placement-camera-parent-exception/probe.py`
  diff-empty against probe.log: live problems=0,
  camera_parent_exception 2 of placement 1443 (B033, Flash);
  camera unnamed/wrong/malformed/non-camera, census None with another
  layout parent, census parent set to a different object, reverse
  mismatch, parent_library set each fail naming B033 and Flash.
  Before.log is a real known-bad first (problems=2, no camera_object
  parameter). Selftest log tail: Unit 3 FAIL 25/26, the one failure
  the pre-existing spec-layers TODO (owner LOCK-U3), outside boundary.
- Diff read line by line against the .before copies: exception only
  when census parent is None, no parent_library, layout parent equals
  camera_object, and that layout object is group unit_camera; basis
  judging continues after the exception (no continue); exceptions
  counted. Only caller is kit/selftest_checks.py (grep kit/,
  unit*-build/*.py, draft/*.py) and every call site now names the
  camera from spec/camera.json; guard enumeration mutates every live
  exception object.
- My census (census.py): exactly 1 unit_camera object in each of
  unit1/2/3 layouts, equal to camera.json object; census entries
  missing the parent key 0; parent_library types None/str only.
  Basis still judged on exception objects: loc shifted +0.5 and
  census parentinv shifted each fail by name. Camera-name spelling
  variants (trailing space, lowercase) refused by name, no exception.
- Method: professional code review — tests must fail when the work is
  broken, hostile shapes refused by name (Google eng-practices,
  what to look for in a code review).

## MUST-FIX (c: feeds wrong data to a later step)

The new cam_ok line in kit/check_expect.py placement_problems raises
AttributeError when the camera's layout entry is not a dict:
`(objs.get(camera_object) or {}).get('group')` on a list-valued entry
crashes before the loop that names non-dict entries, so the check
judges none of the 1443 placement objects instead of returning named
problems. The function's own contract: "Missing/malformed census,
paths or entries are problems, never a pass" — a crash is neither.
Reviewer plant (census.log): camera layout entry set to ['x'] ->
RAISED AttributeError: 'list' object has no attribute 'get'.
Redo scope: guard the entry type in cam_ok (non-dict camera entry =
camera_object problem by name, no exception), add the plant to the
probe/guard enumeration. Lesson folded into worker_build rule 3
same hour.

## Archive (3 rows, archive_report --check rc 0)

1. Census entry with the parent key deleted, and parent_library
   ''/0/False, pass via the exception (e.get defaults). Live census:
   0 entries missing parent key, parent_library None/str only, and
   kit/blend_census contract always emits both keys; pre-existing
   shape (missing parent key already passed against layout parent
   None). repeat_key `audit judge: missing key defaults clean`,
   disposition lesson (worker_build rule 3 line above covers the
   guard-every-.get form).
2. Exception keys on group unit_camera, not camera identity: a
   second unit_camera-group object named as camera_object exempts
   its census-None children. Live: exactly 1 unit_camera object per
   unit layout (U1/U2/U3 census), caller names it from camera.json;
   no live input reaches it. repeat_key
   `check exception keys on group not identity`, disposition dropped
   with reason (census above; revisit if a unit ever carries two
   unit_camera objects).
3. Pre-existing same-shape crash site: parent entry non-dict crashes
   `(objs.get(parent) or {}).get('group')` in the parent-library
   branch. Not introduced by this job; outside its boundary.
   repeat_key `check raises on non-dict layout entry`, disposition
   lesson (worker_build rule 3).

Named limits accepted on builder evidence: exception judged on
declared shape, GEN re-parenting proven by composition verify;
known_bad_shapes catalogue boundary excludes kit checks themselves.
