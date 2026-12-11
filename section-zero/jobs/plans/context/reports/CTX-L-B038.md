# CTX-L-B038 (retry) — 12:13:54–12:15:31 EST (1.6 min)
OBSERVE only; json_writes 0. The earlier 12:11 attempt left only TIMINGS/AGENT_LOG start lines; B038.md still said "TO SYNC".
Output: plans/context/B038.md — STABLE 10 items (live b036-040.json blob d36ccde9), CLOCK (voice-aligned, film−cut 13.82), EVENTS 14 rows (11 ⚠), SOURCES READ, HADI (Doc comment), GAPS (2 closed, 4 open).
Key: live B038 shows the speedboat lift (film 265.515–267.515) and a [6,2,3] chip that the cut does NOT have in B038 (cut lift is in B037; chip gone at cut 250.6). Missing in live: lifted grid, floating houseboat, tags, thick arrows, second green dot (cut 255.1), right-angle bracket (cut 257.1).
Playbook defects: (1) cut-keys sample x.1/x.6, not exact half-seconds; (2) a 5-min L pass cannot also do chat search + fresh ffmpeg frames — split L (live) and C (cut frames) passes.

STATS new_items=26 sourced_items=24 events_added=14 gaps_closed=2 duplicates=0 playbook_defects=2 json_writes=0 plan_ready=no

CLAIMS:
1. voice-b038 = ravi-b038, film 264.455175–273.017133, gain 0.891, hadi null. src: live b036-040.json audio_runs.audio-8[voice-b038]
2. Speedboat lift: points sb/sbChip z0.13→2.481 over node 263.382→265.382 (film 265.515→267.515). src: spaces.b036.points.sb, sbChip
3. Chip crossfade: prim 67 chip-c620 out and prim 68 chip-c623 in over node 265.1819→265.3819; prim 68 fades out 271.6338→272.1338. src: prims[67],[68].tracks.opacity
4. Pulses: say-speed-b038 265.7419 (chip, 0.4), say-axis-b038 267.7019 (label, 0.4), say-directions-b038 269.6019 (houseboat, 0.3). src: cues; signals pulse-*-b038; prims[62,63,68].tracks.scale
5. Cut: [6,2,3] chip present at 250.1, gone at 250.6; second green dot from 255.1; right-angle bracket from 257.1. src: plans/jobs/CTX-B037-038/cut-keys.json i25, i26, i35, i39
