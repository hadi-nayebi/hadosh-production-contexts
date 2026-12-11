# CTX-CLK-B040 — CLK pass, B040 (ARC-4), row 2343 — start 18:26 end 18:29
- Pasted 7 rows into context/B040.md ## CLOCK (above ## STABLE): cut voice start/end, final_clock window, cut flash, NOT-LIVE note, held-branch film times (muse/sz-beat-B040@6bcf6c5), held−cut deltas.
- B040 is NOT live; film times come from the held branch only. Cut→held delta by voice start +14.48 s (end +14.78, "picture" +14.50).
- New OPEN gap: held shutter fires 0.94 s BEFORE the voice; the cut fires it 0.53 s AFTER voice start (on "picture" −0.21) → 1.47 s order mismatch, for PLAN.
- gaps[0] film_t0 closed (as held-branch value, flagged not live).
STATS new_items=7 sourced_items=7 events_added=5 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
playbook defect: final_clock.json "40" starts 0.27 s AFTER the cut voice (264.867 vs 264.60) — CLK rows must use ASR voice start, not final_clock, as the cut beat start.
CLAIMS:
1. Cut voice "Let's" raw ASR 264.50 → 264.60 with +0.10; "too." ends 266.40 → 266.50 — src: plans/jobs/CLK-ALL/words.json entries [264.5,265.02,"Let's"], [266.1,266.4,"too."]; context/CLOCK.md:3 (+0.10 rule), :10
2. final_clock.json "40" = start 264.8667, end 267.6667 — src: ~/workspace/section-zero/assets-intake/review/final_clock.json key "40"
3. Held branch B040 beat 277.907–282.478 — src: GitHub hadosh-production-contexts @6bcf6c5 section-zero/muse-polish/system/scenes/section-zero/b036-040.json beats[id=B040]
4. Held voice-b040 time [279.077466, 281.277883]; sfx-shutter-b040 time [278.128, 279.0002] — src: same file audio_runs.audio-8[5], [4]
5. Cut flash 265.133 (first flash frame) — src: context/B040.md visual.cut_check (ffmpeg grabs of polish/review-cut-2e35928.mp4)
