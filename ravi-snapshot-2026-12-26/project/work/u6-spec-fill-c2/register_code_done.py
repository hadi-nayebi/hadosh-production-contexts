import datetime, sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).isoformat(timespec='seconds')
rev = {"id": "REV-U6-SPEC-FILL-C2", "type": "review", "kind": "video", "unit": ["U6"], "request": "H205", "est_min": 15,
 "skills": ["~/workspace/custom-skills/worker_review/SKILL.md", "~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md", "~/workspace/custom-skills/section_zero_standards/SKILL.md"],
 "status": "scheduled", "title": "Review Unit 6 spec fill extension C3+C4 GEN 1320-2323 staged in spec-pending",
 "task": "Review U6-SPEC-FILL-C2 staged fill unit6-build/spec-pending/spec-full-2323 (+pending arrows/facing) vs MF1-MF16 and work/u6-spec-fill-c2/README.md: census 243 library/107 later, MF3 house not drawn before GEN 1892, cam rig preserved verbatim (dolly ends 1319, owner U6-CAM-RIG-C34), props 243 declaration owner U6-PROPS-LIB-2, light sweep 28 pending owner U6-LIGHT-SWEEP, TODO owners live, dryruns 1320-1835/1836-2323 only L4/L4b props failure; merge step stated. Verdict right way or shortcut, must-fix/archive.",
 "depends_on": ["U6-SPEC-FILL-C2"], "reviews": ["U6-SPEC-FILL-C2"], "worker": None, "created": now, "started_at": None,
 "film_consumer": "Unit 6 GEN C3/C4 chunks for Hadi",
 "claim_proof": {"scope": "single", "boundary": "Unit 6 C3+C4 spec fill only", "reference": "work/u6-gen-inputs/README.md MF1-MF16; accepted v5g dump",
  "known_bad": "house drawn before story; cam rig overwritten; TODO owner dead; census residue unnamed", "live_shape": "GEN 2323f C3 1320-1835 C4 1836-2323"}}
code_done = {
 "derived": [
  {"claim": "kept=243 later=0", "source": "unit6-build/spec-pending/spec-full-2323/layout.json objects + excluded.later_chunk", "basis": "full GEN scope, library objects", "cwd": "PROJ", "command": "python3 work/u6-spec-fill-c2/check_fill.py", "log": "work/u6-spec-fill-c2/check.log"},
  {"claim": "census=501 later_objects=107 props_library_now=136", "source": "dump census, layout excluded, props blend census in dryrun", "basis": "all dump objects; props blend current", "cwd": "PROJ", "command": "python3 work/u6-spec-fill-c2/check_fill.py", "log": "work/u6-spec-fill-c2/check.log"},
  {"claim": "mf3_objects=74 house_mf3=26 home=48", "source": "extract mf3_alpha transforms, hide runs", "basis": "house/home library objects", "cwd": "PROJ", "command": "python3 work/u6-spec-fill-c2/check_fill.py", "log": "work/u6-spec-fill-c2/check.log"},
  {"claim": "todo_rows=35 sweep=28 axis=60 arcs=48", "source": "TODO-FILL.tsv + pending arrows", "basis": "staged fill", "cwd": "PROJ", "command": "python3 work/u6-spec-fill-c2/check_fill.py", "log": "work/u6-spec-fill-c2/check.log"}],
 "hostile": [
  {"shape": "TODO owner done (U5-ARROW-3D finished mid-job)", "result": "refused by name: AssertionError TODO owner not live in check_fill.py; rows re-owned to U6-ARROWS registered scheduled"},
  {"shape": "missing dump sibling for staged dryrun", "result": "refused by name: DRYRUN SCOPE REFUSED no depsgraph reference dump in spec-pending/dump; symlink for dryrun, removed after"},
  {"shape": "always_hidden overlapping objects (never-drawn pair)", "result": "refused by name: hide layer lists overlap in dryrun L4b; fixed to runs=[] + never_drawn_gen, dryrun L4b then only props cascade"}]}
exempt = [{"token": t, "reason": r} for t, r in [
 ("1-2323", "full GEN scope span"), ("1-1319", "cam rig coverage span"), ("1714-1717", "house first-drawn GEN frames, MF3"),
 ("1319", "C2 end frame"), ("C3+C4", "chunk ids"), ("live-spec-before.sha256", "evidence filename"),
 ("unit6-build/spec", "path"), ("U6-CAM-RIG's", "job id possessive"), ("MF9", "must-fix id"), ("MF7", "must-fix id"),
 ("MF3", "must-fix id"), ("mf3_alpha", "function name"), ("alpha10", "alpha threshold name"), ("MF6", "must-fix id"),
 ("unit6-build/spec-pending/spec-full-2323", "path"), ("unit6-build/spec-pending/spec-full-2323-pending", "path"),
 ("unit6-build/spec-pending/dump", "path")]]
prose = {"files": [{"path": "work/u6-spec-fill-c2/README.md", "cwd": "PROJ",
  "logs": ["work/u6-spec-fill-c2/extract-2323.log", "work/u6-spec-fill-c2/check.log", "work/u6-spec-fill-c2/dryrun-1320-1835.log", "work/u6-spec-fill-c2/dryrun-1836-2323.log"],
  "exempt": exempt}]}
census = {"censuses": [{"source": "accepted v5g dump objects via extract census", "source_count": 501, "judged_count": 501,
  "named_unjudged_count": 0, "unjudged_reasons": [], "command": "python3 work/u6-spec-fill-c2/check_fill.py",
  "log": "work/u6-spec-fill-c2/check.log", "cwd": "PROJ"}]}
def fn(d):
    ids = {j['id'] for j in d['jobs']}
    if rev['id'] not in ids: d['jobs'].append(rev)
    for j in d['jobs']:
        if j['id'] == 'U6-SPEC-FILL-C2':
            j['status'] = 'code-done'; j['code_done'] = code_done
            j['prose_count_evidence'] = prose; j['census_evidence'] = census
            j['overrun_cause'] = "Two full-scope extract runs (19m + 18m wall, ~5m CPU each at nice 15 under load 5-6 on 1.5 cpu); second run after census showed 241 kept vs 243 declared (2 drum-engraved objects drawn only inside MF7 cut, now always-hidden). Est 25m assumed one run."
            j['evidence'] = "work/u6-spec-fill-c2/README.md; staged unit6-build/spec-pending/spec-full-2323 + spec-full-2323-pending; dryruns C3/C4 only L4/L4b props-library failure owner U6-PROPS-LIB-2; REV-U6-SPEC-FILL-C2 registered"
    return d
try:
    jobsdb.update(fn); print('code-done recorded', now)
except Exception as e:
    print('REFUSED:', str(e)[:6000])
