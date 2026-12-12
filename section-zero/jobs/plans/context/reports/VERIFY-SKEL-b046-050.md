# VERIFY-SKEL-b046-050 — PASS (skeleton scope, read-only)

2026-12-11 21:36 EST · batch sha 9c3da4c (gate) on muse/sz-next head fa19b6f · local tree goal hidden_files/layered/skel-wt · no JSON edits, no GitHub, live NOT touched (fast-forward remains Ravi's, batches in film order).

## Checks (measured this run)
- Contiguous: B045 end 305.677 = B046 start; B046 305.677–309.527, B047 309.527–315.178, B048 315.178–319.228, B049 319.228–327.797, B050 327.797–334.247 = B051 start. No gaps/overlaps.
- Voice: Ravi placeholder wavs present, sha256 match JSON 10/10 assets (5 voice + 5 captions). Voice windows start +0.25 s into each beat; inter-line silence uniformly 0.450 s (incl. B045→B046 and B050→B051) — natural, even pauses. Head silence in files 0.21–0.54 s, tail 0.20–0.50 s → no clipped first/last words. Raw RMS −7.3..−6.9 dB, peak 0.0 dBFS in file, played at gain 0.891 (−1 dB rule) → no playback clipping. Coordinator mix check stands: RMS −19.3..−16.6 dB in voice windows, validator 0 errors, identity render 526 frames equal.
- Captions: still sheet b046-050.png read visually — all 5 cards match narration text exactly, large white on black, ≤4 lines, readable at phone width. CPS 15.5–17.5 (B047 17.5, marginally over 17 target, under 20 cap; LAYER pace check owns it).
- Music: root score continuous, gain 0.06, auto-duck −6 dB from voice; anchor B049 → bar 9 starts U05 score section on the beat (inside-the-computer turn), no bar-1 jump. Music present under whole batch by construction.
- Skeleton honesty: black + caption card only, labelled "skeleton (picture comes in later layers)"; ARC tags B046–B048 ARC-4, B049–B050 ARC-5. No picture claimed.

## Not done here
- Phone + ear listen end-to-end is Ravi's gate before any live fast-forward; this verify is the measured pre-check. Wording is Ravi placeholder voice (one-for-one swap), not Hadi clone.

## Verdict
PASS for skeleton layer. Next: LAYER-B046..B050-1..5 (background/space, assets, camera, pulses, pace). Live fast-forward only by Ravi after ear check, in film order.

STATS new_items=0 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat times contiguous 305.677–334.247 — src: skel-wt system/scenes/section-zero/b046-050.json beats[] (measured).
2. Voice gaps 0.450 s uniform, head/tail silence ≥0.20 s — src: audio_runs/audio-skel-b046-050 + wav analysis of B046–B050_ravi.wav.
3. Assets sha256 match JSON 10/10 — src: b046-050.json assets{} vs files under system/scenes/assets/.
4. Captions match narration, readable — src: stills/sheets/b046-050.png (visual read) + CPS computed.
5. Music anchored B049 bar 9 with duck — src: root section-zero-b001-035.final.json music.plan.anchors / music.duck.
