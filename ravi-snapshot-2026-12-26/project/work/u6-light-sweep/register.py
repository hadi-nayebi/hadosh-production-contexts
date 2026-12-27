import sys, datetime
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb
now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def fn(d):
    ids = {j['id'] for j in d['jobs']}
    for j in d['jobs']:
        if j['id'] == 'U6-LIGHT-SWEEP':
            j['status'] = 'code-done'
            j['evidence'] = 'work/u6-light-sweep/README.md; glow_runs in unit6-build/spec/arrows.json; dryrun 1836-2323 PASS'
            j['code_done'] = {
              "derived": [
                {"claim": "glow=2 intended=28 hostile=5", "source": "spec/arrows.json glow_runs + intended Light entries + hostile plants", "basis": "Unit 6 MF6", "cwd": "PROJ", "command": "python3 work/u6-light-sweep/check.py", "log": "work/u6-light-sweep/check.log"},
                {"claim": "step original span 1843 1871 length 0.011604 peak_alpha 0.691225", "source": "v5g dump via derive.py", "basis": "short step GEN", "cwd": "PROJ", "command": "python3 work/u6-light-sweep/check.py", "log": "work/u6-light-sweep/check.log"},
                {"claim": "house mean span 1873 1894 length 0.155185 peak_alpha 0.780097", "source": "v5g dump via derive.py", "basis": "long direction GEN", "cwd": "PROJ", "command": "python3 work/u6-light-sweep/check.py", "log": "work/u6-light-sweep/check.log"}],
              "hostile": [
                {"shape": "duplicate glow id", "result": "refused by name: glow_runs.items[2] duplicate id"},
                {"shape": "alpha above 1", "result": "refused by name: color alpha outside range"},
                {"shape": "unknown tip id", "result": "refused by name: id nope not a tip arrow id"},
                {"shape": "zero length", "result": "refused by name: glow length must be > 0"},
                {"shape": "missing center_keys", "result": "refused by name: center_keys must be {x,y,z}"}]}
            j['prose_count_evidence'] = {"files": [{"path": "work/u6-light-sweep/README.md", "cwd": "PROJ",
              "logs": ["work/u6-light-sweep/derive.log", "work/u6-light-sweep/check.log", "work/u6-light-sweep/dryrun-1836-2323.log"],
              "exempt": [{"token": t, "reason": r} for t, r in [
                ("MF6", "must-fix id"), ("shaft_d/2", "kit construction"),
                ("0", "segment index"), ("13", "segment index"),
                ("1843-1871", "GEN span"), ("1873-1894", "GEN span"), ("before.sha256", "evidence filename")]]}]}
            j['census_evidence'] = {"censuses": [{"source": "Light on segment objects in v5g dump census",
              "source_count": 28, "judged_count": 28, "named_unjudged_count": 0, "unjudged_reasons": [],
              "command": "python3 work/u6-light-sweep/check.py", "log": "work/u6-light-sweep/check.log", "cwd": "PROJ"}]}
    if 'REV-U6-LIGHT-SWEEP' not in ids:
        d['jobs'].append({
          "id": "REV-U6-LIGHT-SWEEP", "type": "review", "kind": "video", "unit": ["U6"], "request": "H205",
          "est_min": 10, "status": "scheduled", "title": "Review U6-LIGHT-SWEEP glow_runs MF6",
          "task": "Review U6-LIGHT-SWEEP: 28 Light on segments -> 2 kit glow_runs (step original GEN 1843-1871, house mean GEN 1873-1894) in unit6-build/spec/arrows.json vs v5g dump derivation work/u6-light-sweep/derive.py+README; fades alpha 0 ends max step 0.15, centre clamp, length envelope, intended MF6+28 entries, TODO row dropped, dryrun 1836-2323 PASS. Hadi call flag: flicker vs sweep. Verdict right way or shortcut, must-fix/archive.",
          "depends_on": ["U6-LIGHT-SWEEP"], "reviews": ["U6-LIGHT-SWEEP"], "worker": None,
          "created": now, "started_at": None, "film_consumer": "Unit 6 GEN C4 chunk for Hadi",
          "skills": ["~/workspace/custom-skills/worker_review/SKILL.md", "~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md", "~/workspace/custom-skills/section_zero_standards/SKILL.md"],
          "claim_proof": {"scope": "single", "boundary": "Unit 6 MF6 light sweep only",
            "reference": "work/u6-gen-inputs/README.md MF6; accepted v5g dump",
            "known_bad": "segment pops at full alpha; tube behind hub; alpha step pop",
            "live_shape": "28 segment objects, 2 glow sweeps GEN 1843-1894"}})
jobsdb.update(fn)
print('registered code-done + REV-U6-LIGHT-SWEEP', now)
