# CTX-CLK-B008 — beat clock B008 (2026-12-14 02:06-02:08 EST)
Rows pasted into context/B008.md ## CLOCK (3 rows, pass: CTX-CLK-B008) + ## GAPS 1 OPEN line + PASSES; grep -c 'pass: CTX-CLK-B008' context/B008.md = 5.
Clock: fresh 10 ms RMS scan of review-cut-2e35928.mp4 29-38.5 s at fixed -35 dB: cut voice onset 31.48, sustained end 35.62; -40 dB cross-check 31.47-35.70. Film beat 33.478-38.578, voice-08 placed 33.5783, speech 33.58-37.72; film-cut offsets +2.145 window both ends, +2.10 voice both ends. Neighbours B007 film end 33.478, B009 film start 38.578; cut next onset 36.64.
STATS new_items=4 sourced_items=4 events_added=0 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut voice -35 dB onset 31.48 / sustained end 35.62, -40 dB 31.47/35.70, next onset 36.64 — src: review-cut-2e35928.mp4 fresh scan 2026-12-14; plans/context/CLOCK.md:13
2. Film beat 33.478-38.578, voice-08 placed 33.5783 speech 33.58-37.72, neighbours B007/B009 butt exactly — src: system/scenes/section-zero/b006-010.json beats B007/B008/B009 (hash-proven = live, plans/context/units/unit-01/HASH_PROOF.md:6); plans/context/units/unit-01/groundtruth/TIMELINE.md:127-128
3. Film-cut offsets +2.145 s window (vs final_clock #8 31.333-36.433) and +2.10 s voice at both ends — src: assets-intake/review/final_clock.json key "8"; plans/context/CLOCK.md:13
4. OPEN offset definition: CLOCK.md:13 RMS offset 35.82 = last isolated >-35 dB blip end, sustained speech ends 35.62; PLAN must state definition before sync math — src: plans/context/CLOCK.md:13 + fresh scan
