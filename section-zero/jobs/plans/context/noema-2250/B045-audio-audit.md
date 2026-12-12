---
beat: B045
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B045-AUDIO-RAVI-AUDIT
updated: "2026-12-11 22:45 EST"
---
# B045-AUDIO-RAVI-AUDIT prep (queue-only, ZERO GitHub calls)

Sources read (plain local text only): `hidden_files/queue-2238/B045-planready.md` and stale local `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B045.md` (frontmatter `updated: "2026-12-11 15:39"`). Not shared-fresh, so shared 2026-12-11 22:50 EST batch, awaiting Ravi review after the 22:48 EST token stop. No done/verified claim is made here.

## Load-bearing claims (max 3)

1. **The only Ravi-voice B045 asset named is a placeholder, while the clone is named final — direct contradiction for Ravi-only.** Exact src: `"asset": "our Ravi placeholder assets/audio/voice/placeholder-ravi/B045_ravi.wav (branch 71977c5)"` and `"asset": "workshop/voice/moves.wav", "use": "clone voice (final once wording locked)"`. Audit must retire the clone from final use and name one Ravi-voice final clip (path + duration) before any pass is possible.

2. **Narration timing on record belongs to the clone take, not a Ravi take.** Exact src: `"text": "Move it this way, and its size changes. This way changes its history. Lift it, and its speed changes.", "voice_take": "workshop/voice/moves.wav", "take_words": "workshop/ending-cues.json takes.moves.words: move 0.16, this 0.47, size 1.34, this(2) 2.68, history 3.50, lift 4.45, speed 5.22, end 5.79 (relative to take start 20.96)"`. Audit must record Ravi-take word onsets (move/this/size/this/history/lift/speed/end) from the Ravi clip itself; clone timings cannot certify Ravi audio or gesture sync.

3. **There is no live B045 clip to audit in the player yet.** Exact src: `Not in the live video (live head muse/section-zero-polish). Nothing stable yet.` and `plan_ready: no — missing: C pass 0.5 s cut-frame confirmation of EVENTS rows (arrow arrive times derived from ending-cues word times, not measured in cut); live unbuilt`. Until B045 is built/shared, voice identity in the player is unmeasured = FAIL, not a pass.

## Ravi-only pass/fail criteria (exact, no conditional pass)

- PASS only if every narration clip audible for B045 in the shared/player build is Ravi voice: zero Hadi-clone voice, zero any other voice, zero placeholder passed off as final.
- FAIL if any single B045 clip is non-Ravi, clone (`workshop/voice/moves.wav`), placeholder-only, missing, or of uncertain/unmeasured voice identity. Uncertain = FAIL.
- FAIL if the Ravi clip path, duration, or Ravi-take word onsets are unnamed/unmeasured, or if clone timings are reused as Ravi timings.
- Audit must enumerate every B045 narration clip (no sampling) and record voice identity per clip.
- Reviewer != owner: owner is noema; the pass/fail reviewer must be a different agent (Ravi review), never self-review.
- No conditional, rough, or partial pass: result is PASS only when all criteria above hold in the shared build, otherwise FAIL.
- This prep file itself is queued-NOT-DONE-until-shared: plan_ready: no, verified: 0, gaps_closed: 0.
