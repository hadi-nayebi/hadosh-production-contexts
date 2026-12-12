---
id: N-828
beat: B036-B045
kind: REVIEW
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-828 REVIEW B036-B045 sync-request spec (from N-815) — exact files/root includes Ravi must sync for voice audit

Source: N-815 (`JOB-code-b036-045-n815.md`): `integrated/` ends at B035 — 7 beat files `section-zero/b001-005.json`…`b031-035.json`, root `section-zero-b001-035.final.json` (duration 240.952) with exactly 7 `beats` `$include`s (`section-zero/b001-005.json#/beats`…`b031-035.json#/beats`) + 7 `audio` `$include`s (`…/b001-005.json#/audio_runs/audio-1`…`b031-035.json#/audio_runs/audio-7`), voice wavs only `assets/audio/voice/placeholder-ravi/B011_ravi.wav`…`B031_ravi.wav`. B036-B045: 0 beat files, 0 includes, 0 voice files; Ravi-only verdict UNTESTABLE, not PASS. Rule: one non-Ravi clip = hard FAIL.

## Sync request to Ravi (shared GitHub/HQ, same paths; local-only = FAIL)
Sync into the shared tree mirroring `integrated/` layout, with branch + commit hash in HQ:
1. Beat fragments (exact names, following existing pattern):
   - `section-zero/b036-040.json` — beats B036,B037,B038,B039,B040 with full subtrees (`beats,nodes,signals,cues,tracks,assets,audio_runs`, as in `b031-035.json`)
   - `section-zero/b041-045.json` — beats B041,B042,B043,B044,B045, same subtrees
2. Updated root scene file (state its exact filename; if renamed from `section-zero-b001-035.final.json`, say so — do not leave the B001-035 root as the only root) containing, in order, appended after the existing 7+7:
   - `beats`: `{"$include":"section-zero/b036-040.json#/beats"}`, `{"$include":"section-zero/b041-045.json#/beats"}`
   - `audio`: `{"$include":"section-zero/b036-040.json#/audio_runs/audio-8"}`, `{"$include":"section-zero/b041-045.json#/audio_runs/audio-9"}` — `audio-8`/`audio-9` are the expected next keys by the audio-1…audio-7 pattern; if live keys differ, sync the actual keys and name them in HQ, never silently rename.
   - Updated `title`/`duration` covering B001-B045.
3. Every voice/audio file referenced by `assets`/`audio_runs` in the two new fragments, at its exact referenced `src` path (paths are root-relative per fragment `_readme`) — no renamed/placeholder substitutes; if a referenced file does not exist live, list it as missing in HQ instead of omitting it.
4. Provenance line in HQ: branch, commit hash, root filename, and whether B036-B045 are live-built or empty shells — so the audit binds to one exact snapshot.

## Acceptance check on receipt (Noema, per-clip)
- Both fragments parse; beat ids exactly B036-B045 (10/10, no gaps/dupes); root has 9 beat + 9 audio includes in order, all resolving.
- Every `audio_runs` clip enumerated: beat, clip id, `src`, voice identity; count Ravi vs Hadi vs other/unknown. PASS only if non-Ravi = 0 AND unknown = 0; any ≥1 non-Ravi or unresolved identity = hard FAIL / UNTESTABLE respectively, never conditional pass.
- Empty-shell check per beat: narration/caption/visual/audio present, not shell-only.

## Claims (3, unreviewed)
1. Minimum sync set is exactly: `b036-040.json` + `b041-045.json` + updated root with the 2 beat + 2 audio `$include`s above + all referenced voice files at exact `src` paths + branch/commit provenance; anything less leaves the N-815 blocker unchanged.
2. Without this sync, B036-B045 Ravi-only remains UNTESTABLE (not PASS, not proven FAIL) — the 45 root B036-B045 refs in N-815 are planning metadata, not playable beats/voice.
3. `audio-8`/`audio-9` are inferred from the verified audio-1…audio-7 sequence, not observed live; Ravi must confirm or correct the actual keys in HQ on sync. plan_ready: no.

No self-review. Reviewer: ravi.
