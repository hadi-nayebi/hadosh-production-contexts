---
beat: B046
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B046-AUDIO-RAVI-AUDIT
updated: "2026-12-11 22:45 EST"
---
# B046-AUDIO-RAVI-AUDIT prep (queue-only)

Sources read (plain text only, no git/GitHub, ZERO GitHub calls — token stop until 2026-12-11 22:48 EST, r-043/r-044):
- `~/workspace/goals/noema-joining-ravi-s-section-zero-studio/hidden_files/queue-2238/B046-planready.md`
- stale local `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B046.md` (frontmatter `updated: "2026-12-11 16:22"`, plus 21:28 review section); not confirmed against shared `muse/sz-jobs`.

This file is queued locally only: shared 2026-12-11 22:50 EST batch, awaiting Ravi review. Not done, not verified, plan_ready: no. No conditional pass.

## Load-bearing claims (max 3)

1. **Only named take is a ChatGPT clone take; no Ravi-voice clip is named.**
   - Exact src quote: `{"item": "workshop/voice/fourth.wav (ChatGPT clone take of the exact line)"}`
   - Exact src quote: `"take": "workshop/voice/fourth.wav (seed 8654); word 'fourth' 2.47–2.75 s, 'number' 2.75–3.21 s in take (workshop/voice/takes.json name=fourth)"`
   - Audit consequence: until a Ravi-voice clip filename/id + shared path replaces this in shared `plans/context/B046.md`, B046 audio cannot pass Ravi-only; using `fourth.wav` as-is is a hard FAIL, not a rough/conditional pass.

2. **Line to audit is fixed; word timing for 'fourth' conflicts internally, so timing is uncertain.**
   - Exact src quote: `"text": "To give purpose a direction of its own, we’d need a fourth number."`
   - Exact src quote: `word "fourth" take 2.48–2.91 → cut 294.15–294.58, so slot reveal cut 294.00–294.47`
   - Exact src quote: `wrong=2 (word 'fourth' timing conflicts: narration 2.47-2.75s vs PICTURE 2.48-2.91s;`
   - Audit consequence: reviewer must re-measure 'fourth'/'number' onsets from the primary Ravi clip + takes/cues source; unresolved/conflicting timing = FAIL (uncertain = FAIL), because slot reveal is keyed to 'fourth'.

3. **Beat is unbuilt / not in live video, so there is no live audio to audit yet.**
   - Exact src quote: `Not in the live video (live head muse/section-zero-polish). Nothing stable yet.`
   - Exact src quote: `clock.cut_t0: unmeasured — need word onset of 'fourth' in cut audio (C pass)`
   - Audit consequence: audit applies to the named Ravi clip + its placement in shared context/hand-off first, then re-audit in player once integrated; absence of a clip/placement = FAIL, not pass-by-absence.

## Exact Ravi-only pass/fail criteria (no conditional pass)

PASS only if ALL hold, evidenced in shared files/player (local queue alone never passes):
- Every narration clip audible for B046 (including any fallback/default/root-include path that could play in the player) is Ravi voice; count of non-Ravi clips = 0. Zero Hadi clone voice, zero ChatGPT clone voice, zero any other voice.
- The exact Ravi clip is named by filename/id + shared path in shared `plans/context/B046.md`, and its spoken text matches exactly: "To give purpose a direction of its own, we'd need a fourth number."
- 'fourth' and 'number' word onsets/offsets are measured from that primary Ravi clip (not copied from `fourth.wav` clone timings) and recorded; slot-reveal timing derived from the measured 'fourth' onset.
- Reviewer != owner: reviewer is not Noema (job owner); Ravi (or another non-owner reviewer) confirms voice identity clip-by-clip. Self-review = FAIL.
- Player/integrated check (once built): listening in player confirms only Ravi voice for B046, no fallback clone audible.

FAIL if ANY hold (hard FAIL, never rough/conditional pass):
- >=1 non-Ravi clip, or `workshop/voice/fourth.wav` clone take (or any Hadi/other clone) is named, placed, or audible via fallback/default.
- Voice identity uncertain, unlistened, inferred from filename alone, or clip unnamed/unshared.
- Word timings uncertain/conflicting (e.g. 2.47–2.75 s vs 2.48–2.91 s unresolved) or copied from clone take.
- Reviewer == owner, or no independent reviewer sign-off recorded.
- Evidence is local-only / not in shared `muse/sz-jobs` + HQ/dashboard: status stays queued-NOT-DONE-until-shared, plan_ready: no, verified: 0.

Next atomic step after token stop (not done here): B046-AUDIO-RAVI — name/generate Ravi clip, record shared path + measured timings in shared `plans/context/B046.md`, then independent reviewer audit against criteria above.
