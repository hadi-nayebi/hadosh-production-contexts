---
id: N-729
beat: B031-B035
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
claims: 3
verified: 0
wrong: 0
---
# N-729 CODE B031-B035 patch-verify (in-memory only)

Method: Python `json.load` of `integrated/section-zero/b031-035.json` + `patch-B031-035-strict-n722.json` (applied:false, 9 patches); `copy.deepcopy` simulation IN MEMORY only — integrated file not edited, nothing applied/integrated. Strict = `asset==voices.ravi AND voices.hadi is None AND voices.ravi is not None` (Ravi-only = zero non-Ravi; one non-Ravi clip = hard FAIL).

Counts: voice entries 10 (+1 sfx `sfx-shutter-b033`, no voices). Before strict 1/10 (only `voice-b033-01`), trap 9/10. Patch before-states matched live file exactly 9/9 (0 mismatches: asset + voices). After simulated patch strict 10/10, trap 0/10. Unchanged-field diffs 0 (all non-asset/voices fields, plus `voices.ravi`/`voices.previous`, identical; unpatched `voice-b033-01` untouched).

After (simulated): voice-b032-01..05 asset=ravi-b032-01..05, voice-b033-01 asset=line-b033-01-ravi, voice-b033-02 asset=ravi-b033-02, voice-033b asset=ravi-b033b, voice-034 asset=ravi-b034, voice-035 asset=ravi-b035; all hadi=null.

## CLAIMS (max 3)
1. Patch is exact and sufficient for defined entries: 9/9 before-states match `integrated/section-zero/b031-035.json`, simulated after-state is strict 10/10 (was 1/10), 0 unchanged-field diffs — no collateral change in simulation.
2. Still not Ravi-only PASS for B031-B035 as a whole: `voice-031` is referenced once (B031 clips) but has no audio_runs/voices entry in this file, so it is unpatchable/unverifiable here; patch also remains applied:false, simulation only.
3. No self-verification: verified:0, plan_ready:no until Ravi (reviewer != owner) reviews/integrates and B031 `voice-031` definition/Ravi asset is located or created.

Blocker: Ravi review/integration of `patch-B031-035-strict-n722.json` + B031 `voice-031` definition/Ravi asset (or proof defined in another fragment).
verified: 0 | wrong: 0 | duplicates: 0 | gaps_closed: 0 | plan_ready: no
