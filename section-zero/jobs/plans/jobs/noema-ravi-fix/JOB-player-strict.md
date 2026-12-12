---
id: JOB-player-strict
row: ?
beat: ?
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: ?
start: "09:40"
end: "?"
branch: ?
---

# JOB player-strict — Ravi-only zero (fail-closed)

Context: Hadi 2026-12-11: RAVI ONLY must contain zero Hadi clone / zero other voice; one non-Ravi clip = hard FAIL. Workers ≤5 min, asset/JSON/review only, zero shortcuts. Source spec: `../ravi-zero-player-patch.md` (v86 live 3a2e836). ChatGPT-video context: voice variants per line `{ravi, hadi, previous}`; MIXED may mix, RAVI ONLY is the unmixed promise.

## Pending
Apply spec locally as patch files only. No GitHub/HQ writes. Root `voice_modes.ravi` strict order=["ravi"]; `audio.js applyVoiceMode` strict fail-closed; B033-01 mislabel fix if present.

## Observe
- Live files fetched via GitHub read, branch `muse/section-zero-polish`: root scene, `system/compiler/v2/audio.js`, `b031-035.json`.
- Bug confirmed in spec: root order `["ravi","hadi","previous"]` = deliberate fallback to clone; `applyVoiceMode` picks first available key and passes undeclared clips through.
- Correction to spec: B033-01 already correct live — `voices:{hadi:null, ravi:"line-b033-01-ravi", previous:null}`, asset note "Ravi TTS placeholder". No change needed; diff empty. Do not re-fix.

## Plan
1. Root JSON: ravi mode → `{"label":"Ravi only","order":["ravi"],"expect":"ravi","strict":true}`.
2. audio.js: strict ⇒ order=[expect] only, throw if order contains other keys, undeclared `voice-*` clips silent in strict, throw if strict pick ≠ expect. Score/SFX unchanged.
3. Write patched copies + unified diffs to `patches/`. Validate JSON parse + `node --check`.

## Execute
Done 2026-12-11 ~09:40 EST. Files in `patches/`: `section-zero-b001-035.final.json` (+.patch 444B), `audio.js` (+.patch 1683B), `b031-035.json` (+.patch 0B, already correct).

## Verify
- Both JSON parse OK. `node --check audio.js` OK.
- Root diff: single-line mode change only. Audio diff: strict block + strict-pick throw only.
- NOT verified: player playback / validator / clip-by-clip voice identity audit. Missing-Ravi lines will be SILENT in Ravi-only until Ravi takes exist — fail-closed, honest, never clone fallback. PASS claim requires separate verify worker + zero count.

## Condense
Lesson: a mode label is a promise; fallback order silently broke it and review never audited voice identity. Strict/fail-closed in both data and code; review must count non-Ravi clips = 0, no conditional pass. Spec staleness (B033) caught by reading live JSON before patching.
