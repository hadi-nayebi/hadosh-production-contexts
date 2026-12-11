# CLK-R-B041 — B041 cut-range re-check (OBSERVE only)

Job: CLK-R-B041, job-list row 1461. Start 12:17:15 EST, end 12:19:24 EST (~2 min). OBSERVE only; no scene JSON, fragment, branch, or asset touched.

## What I found

- CLOCK.md B041 row is CORRECT: cut 267.66–270.24. No edit to CLOCK.md.
- Direct waveform measurement of review-cut-2e35928.mp4 (263–273 s, RMS per 50 ms): silence/music bed until 267.65, voice onset 267.65–267.70, last speech 270.15–270.20, silence from 270.25. Matches CLOCK.md within 0.05 s at start, 0.01 s at end.
- CLK-ALL words.json agrees: "Which" 267.56–267.80 … "way." 269.90–270.14 (raw ASR; +0.10 = 267.66 / 270.24). final_clock '41' 267.667 is +0.01 vs measured. spec.json 264.300 is −3.36 s.
- The W pass's error, precisely: it took cut_range [264.3, 268.467] from review/spec.json beats.41, cross-checked only against workshop/HANDOFF.md (4:24.30) — which shares spec's clock — and never against final_clock.json or the waveform, even though the same pass recorded final_clock '41' start 267.6667 in clock.chatgpt_script_t0, 3.37 s later than its own clock.cut_t0 264.3, without flagging the conflict. spec's range is 3.36 s early at the start and 1.77 s early at the end (it ends mid-line, just after "arrows" 268.40, cutting "still point almost the same way").
- Knock-on for B041.md rows timed on the wrong range (listed, not re-timed — that is the C pass's job): visual[0] "Cut 264.5" flower → B040 range (B040 cut 264.60–266.50); visual[1] "Cut 266.5 cutter chip present" → end of B040, so the cutter appears BEFORE B041 starts; visual[1] "Cut 271.5 thumbnails faded" → B042 (271.54–273.46). story[1] spec beats.42 times 4:28.467–4:30.700 are also spec-clock (measured B042 271.54–273.46). gaps[2] C-pass range must be 267.66–270.24, not 264.3–268.5. open_questions[0] ANSWERED: cutter appears in B040, not B041. GAPS note appended to B041.md; no other edit to it.
- Side finding: film−cut offset at B041 ≈ +14.5 s ("arrows" film 282.558 − cut 268.06; "same" 284.158 − 269.68), in line with the B036–B039 voice drift 12.25–14.33 in CLOCK.md. The W pass's clock.method "contradiction" dissolves once spec is known to run early.

## Start / end

- Cut start 267.66 ("Which" onset; waveform 267.65–267.70; ASR 267.56 + 0.10).
- Cut end 270.24 ("way." end 270.14 + 0.10; waveform last speech 270.15–270.20, silence from 270.25).
- B041.md cut_range [264.3, 268.467] is wrong; CLOCK.md [267.66, 270.24] stands.

## Playbook defects

1. W pass used spec.json/HANDOFF for cut times with no cross-check against final_clock.json or the waveform — CTX.md needs a rule: cut times must be confirmed by final_clock (within ±0.5 s) or direct waveform/ASR before being recorded.
2. The W pass recorded two conflicting clocks in the same file (clock.cut_t0 264.3 vs clock.chatgpt_script_t0 267.6667) and did not flag the 3.37 s conflict — CTX.md needs a rule: when two clock sources disagree by >0.5 s, record the conflict as a gap and do not pick one silently.
3. W pass's own report already listed as defect "no rule to re-check B036 offset at later beats" — still open in CTX.md; the B041 film offset (+14.5 s) confirms drift is per-beat, not global.

STATS new_items=0 sourced_items=5 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=3 json_writes=0 plan_ready=no

## CLAIMS

1. B041 cut start is 267.66 (voice onset 267.65–267.70 by direct waveform RMS of review-cut-2e35928.mp4 263–273 s; ASR "Which" 267.56 in plans/jobs/CLK-ALL/words.json + 0.10; final_clock '41' 267.667).
2. B041 cut end is 270.24 (ASR "way." ends 270.14 in plans/jobs/CLK-ALL/words.json + 0.10; waveform last speech 270.15–270.20, silence from 270.25 in review-cut-2e35928.mp4).
3. CLOCK.md B041 row (267.66–270.24) is correct and needed no edit (plans/context/CLOCK.md B041 row; independent waveform re-measurement this pass).
4. The W pass cut_range [264.3, 268.467] is spec-clock, 3.36 s early at start and 1.77 s early at end (review/spec.json beats.41 4:24.300–4:28.467 vs measured 267.66–270.24; workshop/HANDOFF.md row 4:24.30 agrees with spec, not the cut).
5. The cutter chip appears before B041 starts, in B040: W observed it present at cut 266.5 (plans/context/reports/CTX-W-B041.md line 9; B041.md visual[1]), and B041 starts 267.66 while B040 cut range is 264.60–266.50 (plans/context/CLOCK.md B040 row).
