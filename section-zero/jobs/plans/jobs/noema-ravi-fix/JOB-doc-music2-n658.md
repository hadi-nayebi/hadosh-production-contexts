---
id: N-658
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
updated: "2026-12-11 18:15 EST"
branch: muse/sz-jobs
---
# N-658 DOC audit: music spec-vs-evidence packet

Read-only grep of 555 `JOB*.md` in ravi-fix/ only; no project code run. ARC-tag: audio-continuity. Builds on N-646 census without restating it. Never self-review; reviewer ravi pending-review.

Spec (sole source, JOB-CONTEXT-ChatGPT-established.md:45,64): music continuous, bar-line edits, ducked 10–14 LU under voice, final −14 LUFS ±1, TP ≤−1 dBTP; SFX only shutter.

## CLAIMS (3, 0 duplicates)
1. **Continuity/bar-line evidence covers only the first ~240s; the remaining ~593s have no music evidence in the corpus.** Only structural record: v86 root one edit {bars:[1,69], at:0.03}, bpm 67.994, bar 3.529739s, fadeOut 240.052/0.9s (JOB-music-motion-b001-035:28). Arithmetic checks: 0.03+68×3.529739=240.052, so the fade lands exactly on a bar line — that clause is satisfied *for B001–B035*. But B109 voice runs 822.878–833.358 (JOB-ctx-code-b109-n369:25) and no JOB doc records any music edit, stem, or bed span after 240.052s (20/555 files mention `music` at all); ending music settle is unplaced (N-369/N-406). Packet verdict: continuous = UNPROVEN beyond B035, not PASS; Ravi acceptance needs the root music edit list for 240s→end + ending settle placement, or an explicit statement that the bed ends/restarts there.
2. **Duck clause has three mutually unreconciled numbers, so it cannot be passed or failed from docs.** Spec: 10–14 LU under voice (CONTEXT:45). Implementation record: duck −6dB (music-motion:28) — a gain reduction, not a voice-to-music ratio. Measurements: voiceOverScoreDb 27.48 (B010, JOB-ctx-w-b010-n499:22) and 27.6 (B011 preceding edition, N-432) — roughly double the spec band, on non-Ravi/preceding takes. No file states whether 10–14 LU is momentary, short-term, or integrated, nor converts −6dB duck + bed level into a ratio. Packet verdict: duck = UNMEASURABLE AS SPECIFIED; Ravi to fix the measurement definition (window + statistic) and re-measure on Ravi takes before any PASS; do not cite 27.48/27.6 as compliance (they would fail the band if taken literally).
3. **Final-mix loudness clause has zero evidence, and the shutter clause is internally inconsistent.** Every LUFS/TP number in the corpus is a voice take (−20.1 LUFS, TP ≤−2.46…−3.89; JOB-B011-015:36, JOB-B016-020:49, JOB-INTEGRATE-ravi-zero:60) — no final-mix −14±1 LUFS or TP ≤−1 dBTP measurement exists in any JOB doc, so citing take levels as mix compliance is a category error. Separately CONTEXT:45 permits shutter at B033/B040 but its own checklist :64 says "shutter only B033", while B040's fragment has `audio.sfx:[]` "not inventoried" omitting the promised shutter (JOB-ctx-code-b040-n479:17) and B033's shutter is root-audio owned by another worker, unidentified (N-472/N-250). Packet verdict: loudness = NO EVIDENCE (owed: one integrated LUFS+TP measurement of the rendered mix); shutter = SPEC CONFLICT + B040 MISSING — Ravi/Hadi pick B033-only vs B033+B040, then inventory both clips.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-658,ALL,DOC,18:15,18:16,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
