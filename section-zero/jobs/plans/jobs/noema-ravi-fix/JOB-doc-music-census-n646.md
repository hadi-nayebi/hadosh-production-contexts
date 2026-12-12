---
id: N-646
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:14 EST"
branch: muse/sz-jobs
---
# N-646 DOC audit: music/score defects census

Read-only grep of 546 `JOB*.md` in ravi-fix/ only; no project code run. ARC-tag: audio-continuity. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **No per-beat music inventory exists in the corpus — defects are scattered singletons, not a census.** Only 18/546 files mention `music` (28 lines) and 34 mention `score` (38 lines, many false positives: similarity/measured score); `score-` stems appear in 13 files, `score-bed` in 2, `duck` in 2. The concrete open defects found: B002 score-bed is a stand-in with source/mix origin open (N-441, restated N-635); B083 has no music/sfx track despite a beat music note (N-343); B107 music "not inventoried per beat" and removed-river-sfx decision unencoded (N-367); ending music settle unspecified/unplaced, repeated in 6 files (N-369/N-388/N-397/N-406/N-398/N-407 — one defect, five restatements, count once). Decision: PLAN needs one beat-by-beat music table (stem, span, source, settle) before any beat can claim music PASS; absence of a mention is not evidence of a correct bed.
2. **Spec vs measured evidence do not meet.** Spec (JOB-CONTEXT): music continuous, bar-line edits, ducked 10–14 LU under voice, final −14 LUFS ±1, TP ≤−1 dBTP. Only structural evidence: v86 root single edit {bars:[1,69], at:0.03}, bpm 67.994, fadeOut 240.052/0.9s, duck −6dB (JOB-music-motion) — −6dB duck is not obviously the spec's 10–14 LU under voice, and no file reconciles the two numbers. `LUFS` appears in 14 files/45 lines but almost entirely as Ravi voice-take level (−20.1 LUFS), not final-mix −14; voice-over-score measurements exist in only 3 files (B010 27.48dB, B011 27.6, B013/B014 preceding-edition) and explicitly do not transfer to Ravi-only takes. Listen verification is still owed (9 files say listen owed, incl. music start/end+duck R4). Decision: do not cite voice LUFS or preceding-edition mix numbers as music compliance; owed = one listen + final-mix LUFS/TP measurement + duck reconciliation.
3. **Stale FAIL and fixed state coexist unreconciled, so grep-based music verdicts flip by file age.** JOB-CONTEXT still lists "music join jumps" as a known FAIL to recheck, while JOB-music-motion records joins FIXED in v86 (one edit replacing 7 hand clips incl. the 212.2s −17.2s jump; "PASS by JSON; listen still owed") and JOB-VERIFY-ravi-zero lists music among checklist items not re-verified. All three can be true (fixed in JSON, unheard in player, stale checklist), but any worker quoting only one gets FAIL, PASS, or unknown respectively. Mitigating structure: early beats have separable voice/score stems (score-10/11/13/14/16/17/19 etc.), so Ravi voice swaps must retain score spans/tails and re-anchor, never re-render music to a shorter take (N-504/N-505). Decision: mark join-jump defect FIXED-UNHEARD (not open, not passed) until R4 listen; update CONTEXT checklist or date-stamp it.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-646,ALL,DOC,18:13,18:14,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
