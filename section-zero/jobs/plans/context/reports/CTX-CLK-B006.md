# CTX-CLK-B006 — beat clock B006 (2026-12-14 02:06-02:08 EST)
Rows pasted into context/B006.md ## CLOCK (3 rows, pass: CTX-CLK-B006) + ## GAPS (CTX-CLK-B006) 1 OPEN line; grep -c 'pass: CTX-CLK-B006' context/B006.md = 4.
Clock: fresh 10 ms RMS scan of review-cut-2e35928.mp4 18-26 s at fixed -35 dB: cut voice 20.38-23.48 (pause 21.68-22.24); -40 dB cross-check 20.37-23.49. Film beat 20.300-23.900, voice-006 clip 20.17-23.85; film-cut beat offsets -0.08 start / +0.42 end, clip -0.21/+0.37. Neighbours B005 ends 20.300, B007 starts 23.900; cut gaps 0.65 in / 0.57 out.
STATS new_items=4 sourced_items=4 events_added=0 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut voice -35 dB 20.38-23.48 segments 20.38-21.68/22.24-23.48, -40 dB 20.37-23.49 threshold-stable — src: plans/context/CLOCK.md:11; review-cut-2e35928.mp4 scan 2026-12-14
2. Film beat 20.300-23.900, voice-006 20.17-23.85, neighbours B005/B007 consistent — src: pipeline/base/section-zero-b001-035.final.json beats B005/B006/B007 + audio voice-006; plans/context/CLOCK.md:10-12 final_clock #6
3. Film-cut offsets beat -0.08/+0.42, clip start -0.21 / end +0.37 vs cut speech — src: scan + CLOCK.md:11
4. OPEN clock-placement: film onset 0.21 s before cut onset but waveform end matches cut RMS end; AUDIO-BASE must state onset-vs-end anchor — src: CLOCK.md:11 + B006.md AUDIO voice_span
