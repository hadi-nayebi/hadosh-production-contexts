# CLK-R-B044 — B044 cut-range re-check (OBSERVE only)

Job: CLK-R-B044, job-list row 1462. Start 12:30:07 EST, end 12:31:42 EST (~1.6 min). OBSERVE only; no scene JSON, fragment, branch, or asset touched. CLOCK.md NOT edited (row stands).

## What I found

- CLOCK.md B044 row is CORRECT: cut 280.74–284.02. No edit to CLOCK.md.
- Direct waveform measurement of review-cut-2e35928.mp4 (276–290 s, RMS per 50 ms, then per 10 ms at the onset): silence (RMS <100) from 280.40 through 280.95, first energy 280.96 (401), full voice from 280.97 (3677). True voice onset ≈ 280.96–280.97. CLOCK start 280.74 is 0.22 s before the audible onset — inside the 0.25 s tolerance and inside CLOCK.md's own whisper-onset caveat (segment-initial ASR onsets 0.1–0.4 s early). final_clock 280.933 agrees with measured onset within 0.03 s.
- Cut end: last speech 283.90, silence from 283.95. ASR "up?" ends 283.92; CLOCK end 284.02 is within 0.07–0.10. B043 ends "speed," 280.16; B045 "Move" starts 284.84 — clean gaps on both sides.
- CLK-ALL words.json agrees: "but" 280.64 → "up?" 283.92 (raw ASR; +0.10 = 280.74 / 284.02, exactly the CLOCK.md row). spec.json 277.567 is −3.39 s vs measured onset 280.96; spec range [277.58, 281.79] ends mid-line, before "up?" 283.92.
- The W pass's error, precisely: it took cut_range [277.58, 281.79] from review/spec.json beats.44 / HANDOFF, cross-checked only against HANDOFF — which shares spec's clock — and never against final_clock.json or the waveform, even though the same pass recorded final_clock '44' start 280.9333 in clock.chatgpt_script_t0, 3.35 s later than its own clock.cut_t0 277.58, and listed the conflict as open without measuring. Same root cause as CLK-R-B041.
- Knock-on for B044.md rows timed on the wrong range (listed as gaps, not re-timed — that is the C pass's job): visual[0] "Cut 277.6" flower → B043 range (274.06–280.26), 3.14 s early; visual[1] "Cut 278.5–280.5" feature tag + 'history' tint at 279.5 → all B043, before B044 starts 280.74. visual[2] "Cut 281.5" houseboat image is IN-BEAT (280.74–284.02) — stands. visual[3] pair recipe is relative seconds, not cut-absolute — C pass must re-anchor it to 280.74–284.02. conflicts[1] RESOLVED: final_clock wins (Δ0.03 vs measured), spec rejected. open_questions[0] ANSWERED: houseboat image at 281.5 is in-beat B044, not B045's start (B045 starts 284.94, 3.44 s later).
- Side finding: the W pass's 5 sampled cut frames (277.6–281.5) fall almost entirely outside the true beat — only 281.5 is in-beat. Sampling on an unconfirmed clock wastes the visual observations, not just the times.

## Start / end

- Cut start 280.74 (CLOCK; ASR "but" 280.64 + 0.10; audible onset 280.96–280.97, 0.22 s later — within tolerance, whisper-onset caveat).
- Cut end 284.02 (ASR "up?" ends 283.92 + 0.10; waveform last speech 283.90, silence from 283.95).
- B044.md cut_range [277.58, 281.79] is wrong; CLOCK.md [280.74, 284.02] stands.

## Playbook defects

1. W pass sampled its cut frames (277.6–281.5) on the spec clock before confirming it, so 4 of 5 frames are B043's, not B044's — CTX.md needs a rule: sample frames only after the clock is confirmed, or re-sample when the clock moves >0.5 s.
2. B041 defect 2 still open in CTX.md: the W pass recorded two conflicting clocks in the same file (clock.cut_t0 277.58 vs clock.chatgpt_script_t0 280.9333) and left the conflict open without measuring — the conflict-flag rule is still missing.

STATS new_items=0 sourced_items=5 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=2 json_writes=0 plan_ready=no

## CLAIMS

1. B044 cut start is 280.74 (CLOCK.md B044 row; audible voice onset 280.96–280.97 by direct waveform RMS of review-cut-2e35928.mp4 276–290 s — silence RMS <100 through 280.95, first energy 280.96, full voice 280.97; ASR "but" 280.64 in plans/jobs/CLK-ALL/words.json + 0.10; final_clock '44' 280.933).
2. B044 cut end is 284.02 (ASR "up?" ends 283.92 in plans/jobs/CLK-ALL/words.json + 0.10; waveform last speech 283.90, silence from 283.95 in review-cut-2e35928.mp4).
3. CLOCK.md B044 row (280.74–284.02) is correct and needed no edit (plans/context/CLOCK.md B044 row; independent waveform re-measurement this pass; final_clock within 0.03 s of measured onset).
4. The W pass cut_range [277.58, 281.79] is spec-clock, 3.16 s early at start and 2.23 s early at end, ending mid-line before "up?" (review/spec.json beats.44 4:37.567 vs measured 280.96; workshop/HANDOFF.md cut table agrees with spec, not the cut).
5. The houseboat image at cut 281.5 is in-beat B044, not B045's start: B044 runs 280.74–284.02 and B045 starts 284.94 (plans/context/CLOCK.md B044/B045 rows), so 281.5 is 3.44 s before B045.
