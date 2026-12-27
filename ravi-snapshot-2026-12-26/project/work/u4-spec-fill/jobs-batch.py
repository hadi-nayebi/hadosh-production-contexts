import json, subprocess, sys
now = subprocess.check_output(['bash','-c','TZ=America/New_York date +%Y-%m-%dT%H:%M:%S%:z']).decode().strip()
P = '~/workspace/projects/section-zero-blender'
fill = {"id": "U4-SPEC-FILL", "status": "code-done", "code_done_at": now,
  "evidence": "unit4-build/SPEC-FILL.md",
  "outputs": ["unit4-build/spec/", "unit4-build/extract_spec_u4.py", "unit4-build/apply_c1_decisions_u4.py", "unit4-build/read_keys_u4.py",
              "unit4-build/split_b047.py", "unit4-build/spec/check_skeleton.py", "unit4-build/spec/DECISIONS-APPLIED.json",
              "unit4-build/spec/TODO-FILL.tsv", "unit4-build/proof/spec-fill-audit.json", "unit4-build/audio/takes/B047-a.wav", "unit4-build/audio/takes/B047-b.wav"],
  "code_done": {"derived": [
    {"claim": "dump objects 1376 = kept 1135 + deleted 100 + excluded 141; u4_props 459 = U4-ASSETS groups.json members 459; layout objects 1132 = kept 1135 - dropped 3; layout names not in dump 0",
     "source": "unit4-build/spec INDEX/layout vs dump-v3.json + assets/groups.json", "basis": "every object of the accepted v3 dump",
     "cwd": "PROJ", "command": "python3 work/u4-spec-fill/reconcile.py", "log": "work/u4-spec-fill/reconcile.log"},
    {"claim": "C1 decisions spec 31 kit 26 declared 5 pending 18 none 4; intended differences 29; boats_map rows 13; owned TODO rows 21",
     "source": "spec/DECISIONS-APPLIED.json, intended-differences.json, boats_map.json, TODO-FILL.tsv", "basis": "C1 rows of gen-inputs-decisions.json",
     "cwd": "PROJ", "command": "python3 work/u4-spec-fill/reconcile.py", "log": "work/u4-spec-fill/reconcile.log"},
    {"claim": "CHECK_RESULT", "source": "unit4-build/spec/check_skeleton.py (U3 port: consumer scan, audio enumeration, live, mutants)",
     "basis": "the filled spec", "cwd": "PROJ", "command": "python3 unit4-build/spec/check_skeleton.py", "log": "work/u4-spec-fill/check_skeleton.log"}],
   "hostile": [
    {"shape": "frame_end from the 1908-frame inventory", "result": "refused by name: render.frame_end 1908 != sound.mix.frames 1962 (check_skeleton mutant)"},
    {"shape": "B047 second half at 1684 / B047 split lost", "result": "refused by name (check_skeleton mutants)"},
    {"shape": "grid z_axis true (kit spindle + B036 speed axis twice)", "result": "refused by name (check_skeleton mutant)"},
    {"shape": "TODO marker with empty source / owned TODO field deleted", "result": "refused by name (check_skeleton mutants)"}]},
  "prose_count_evidence": {"files": [{"path": "unit4-build/SPEC-FILL.md", "cwd": "PROJ", "logs": ["work/u4-spec-fill/reconcile.log"], "exempt": []}]},
  "census_evidence": {"censuses": [{"source": "every object in the accepted v3 dump unit4-build/dump/dump-v3.json", "source_count": 1376, "judged_count": 1376,
     "named_unjudged_count": 0, "command": "python3 work/u4-spec-fill/reconcile.py", "cwd": "PROJ", "log": "work/u4-spec-fill/reconcile.log"}]},
  "note": "overran 2x (est 25, limit 14:41): measured causes = per-object memmap visibility reads >10 min (rewritten vectorised) and kit decimator 1-12 s/channel under shared CPU (cache partial, dense keys kept exact); 84 C1 rows + 6 coordinator decisions added mid-job. Pending C1 items each name an owner in spec/DECISIONS-APPLIED.json."}
rev = {"id": "REV-U4-SPEC-FILL", "type": "review", "kind": "video", "lane": "video", "unit": "U4", "status": "ready", "est_min": 6,
  "registered_at": now, "depends_on": ["U4-SPEC-FILL"], "reviews": ["U4-SPEC-FILL"], "requests": ["H201"],
  "skills": ["~/workspace/custom-skills/worker_review/SKILL.md", "~/workspace/custom-skills/worker_build/SKILL.md", "~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md", "~/workspace/custom-skills/section_zero_standards/SKILL.md"],
  "claim_proof": {"scope": "single",
    "boundary": "unit4-build/spec values + C1 decision application only; out of scope: camera rig/hub values (U4-RIG-FILLS), boat-attached prop re-placement and rig merge (U4-SPEC-MERGE), retime pauses, GEN build, render",
    "reference": "unit3-build/extract_spec_u3.py + unit3-build/spec as built (U3 right way); accepted v3 dump unit4-build/dump/",
    "known_bad": "value typed from notes not dump; 1908-frame inventory frame; kit grid spindle plus B036 speed axis (Z twice); story-order element before its narration (SO-1 speed grid before f143); B047 take unsplit; stale shutter sample 1104043 / preceding frames 8217",
    "live_shape": "spec/ layers for every build_unit read; check_skeleton live PASS with mutants refused; reconcile 1376 = 1135 + 100 + 141; TODO only owned rows (21) each naming owner; DECISIONS-APPLIED.json disposition per C1 row"},
  "task": "Review U4-SPEC-FILL in ~/workspace/projects/section-zero-blender: unit4-build/extract_spec_u4.py, apply_c1_decisions_u4.py, spec/*.json, spec/check_skeleton.py, spec/DECISIONS-APPLIED.json, SPEC-FILL.md, work/u4-spec-fill/{reconcile,check_skeleton}.log, proof/spec-fill-audit.json. Judge against the v3 dump (not a Python copy): SO-1 +67 f shift of speed-grid keys (story order: nothing before narration introduces it) vs Size and history subtrees fixed; z_axis false + B036 reason; B040/Photograph/Flash parent = camera name; shutter 1115243 nulling vs v2 effects; 12 Unit 3 boats_map rows + cutter; dense baked channels exact; pending items each owned. Verdict right way or shortcut, must-fix/archive split."}
json.dump([fill, rev], open(sys.argv[1], 'w'), indent=1)
