# CTX-CLK-B004 — beat clock B004 (2026-12-14 02:04-02:07 EST)
Rows pasted into context/B004.md ## CLOCK (4 rows, pass: CTX-CLK-B004) + ## GAPS 1 OPEN line; grep -c 'pass: CTX-CLK-B004' context/B004.md = 6.
Clock: fresh 10 ms RMS scan of review-cut-2e35928.mp4 at fixed -35 dB: cut voice 14.61-15.54; -40 dB cross-check 14.61-15.55. Film beat 14.100-16.267, voice-04 clip 14.5666-15.6066; film-cut active-voice offset 0.00 start / 0.00 end (same take). Neighbours B003 cut end 14.09 and B005 cut start 16.72 consistent; film windows abut exactly.
STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut voice -35 dB 14.61-15.54, -40 dB 14.61-15.55, ASR authority 14.64-15.42 — src: plans/context/CLOCK.md:9; review-cut-2e35928.mp4 scan 2026-12-14
2. Film beat 14.100-16.267, voice-04 14.5666-15.6066 gain 0.8821 — src: plans/jobs/CTX-L-B001/b001-005.live.json beats[B004] + audio_runs voice-04
3. Film-cut active offset 0.00/0.00, clip padding -0.04/+0.07, beat lead-in 0.51 tail 0.73 — src: scan + b001-005.live.json beats[B004]/voice-04
4. Neighbours B003 end 14.09 (0.52 s gap), B005 start 16.72 (1.18 s gap), film windows abut, final_clock #4 14.100-16.267 per CLOCK.md — src: plans/context/CLOCK.md:8-10; plans/context/B003.md CLOCK; plans/context/B005.md CLOCK
5. final_clock.json absent at cited assets-intake/review/ path in this checkout, window verified via CLOCK.md:9 + live fragment (OPEN provenance gap) — src: plans/context/CLOCK.md:2,9; ls check 2026-12-14
