# ATOM-B066-GAP-MAX — row 6076, B066→B067 pacing gap (2026-12-13 00:06 EST)

Staging-check-first, already fixed, no retime, no JSON enqueued. Staging fragment system/scenes/section-zero/b066-071.json blob c86511138cceecf564fc9edae74371c79546b7ca equals stage_writer state.json rem at head 457a7a39 (local copy work/u04-staging, hash-verified). voice-b066 clip [433.368249, 439.648124], voice-b067 clip [440.039749, 444.920082], SKEL-FIX-B067 why states onset = B066 speech end + 0.650 gap. Waveform census at -35 dB on staging-identical clips (B066_ravi.wav blob 484f2aac, B067_ravi.wav blob a7c92f87): B066 last above-threshold at film 439.583, B067 first at film 440.233, gap 0.650 s. Measured gap 1.45 s (cut) -> 0.650 s (staged), inside the 0.6-1.2 s band. Deliberate key-idea hold tag absent from staging JSON (grep key-idea/deliberate/question-breath = 0 hits); the tag exists only in context. Not needed: gap already in band.
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Between-line gap band is 0.6-1.2 s, target 0.8-1.0 s, measured speech end to next speech start on the waveform — src: plans/knowledge/PACING.md:8
2. Cut B066-end to B067-start gap was 1.45 s, above cap unless tagged deliberate key-idea/unit hold — src: plans/context/B066.md:187
3. B067 std.pacing.gap was closed by GAPCLOSE row 6550 tagging both gaps deliberate, no tightening — src: plans/context/B067.md:203
4. Staged gap re-measured 0.650 s (439.583 -> 440.233, -35 dB census on staging-identical clips, fragment blob c8651113 == state.json rem) — src: plans/jobs/ctx/6076.md
