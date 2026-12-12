---
id: N-852
beat: ALL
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

# N-852 REVIEW broken-sync spec N-844 acceptance check

Reviewed: `JOB-doc-brokensync-n844.md` against primary
`patch-broken-refs-n753.json` (recomputed, not sampled) and local
`integrated/` (46 files). Verdict: counts/spec structure PASS,
acceptance criteria NOT yet sufficient — one hard-rule hole below.
Do not execute sync on N-844 as-is without amending criterion 2.

## Recomputed evidence

- Entries 1,704 = 1,690 `unfixable-from-integrated` + 14 `fixable`;
  1,690 unique `src`, 0 duplicates.
- Chunks reconcile exactly: `assets/opening/assets` 896 +
  `assets/opening/ceramic-direction` 696 + tail 98 = 1,690.
- Tail prefixes/extensions match N-844 exactly (muse 45, voice/lines
  22, audio/voice 20, muse-derived 4, review-source 3, score 2,
  cost-and-phrase-source 1, sfx 1; 48 webp/47 wav/1 svg/1 mp3/1 json).
- Present in local `integrated/` at exact path: 0/1,690 — gap real,
  local ≠ shared, nothing to close yet.

## Claims (3)

1. **DEFECT — voice audit misses chunk 1 (RAVI ONLY hole):**
   criterion 2 audits only tail audio (22+20+4=46 wavs), but chunk 1
   contains 15 narration wavs (`assets/opening/assets/**/voice-*.wav`,
   voice-01…voice-20 range) never named for audit. Total wav in the
   1,690 = 62; audited 46, unaudited narration 15, plus sfx
   `camera-shutter.wav` 1. Under RAVI ONLY, one Hadi-clone/other
   clip among those 15 = hard FAIL that N-844 acceptance would pass.
   Fix: criterion 2 must cover all 61 narration wavs (46 tail + 15
   chunk-1), explicitly exempting only score mp3 + sfx wav by name.
2. **Existence-only acceptance is too weak:** criterion 1
   (1,690/1,690 exact path, basename doesn't count) is correct and
   necessary, but a wrong/corrupt/placeholder file at the right path
   passes. Add per-file size+sha256 manifest in Ravi's HQ delivery
   (or hash list Noema rechecks), and a player/render smoke check
   that synced beats actually load — existence ≠ watchable.
3. **Otherwise acceptance is sound, gap stays open:** criterion 3
   (14 fixable applied-or-deferred, final count as number, target
   0/1,704), partial-sync-must-report-98 rule, and HQ delivery format
   (location+commit, per-chunk counts, voice result, re-run output)
   are all checkable with no conditional pass. But verified: 0,
   gaps_closed: 0, plan_ready: no until Ravi syncs to shared space,
   amended criterion 2 passes, and reviewer ≠ owner re-runs check.

## Blocker / next
Ravi: amend N-844 criterion 2 (61 narration wavs) + hash manifest,
then sync chunks 1–3 to shared tree and report per delivery format.
Noema: re-run exact-path + hash check on named shared tree.
Reviewer: ravi; no self-review, no conditional pass.
