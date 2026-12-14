# C3-MIGRATE-U10 producer report (row 53087, 2026-12-14 17:19 EST)
STATS: new_items=1 sourced_items=25 gaps_closed=0 json_writes=2
CLAIMS:
1. ONE compartments/3 unit file unit-10 B087-B094.1 (25 beats, words inline, background computer-void once, no music, empty visual layers - no visual doc, audio layer) at work/c3-staging/system/scenes/section-zero/unit-10.json and plans/context/compartments/unit-10.json, sha256 ce742c55058c20f33748c950ebd0c4ed46aee97c8a5e96fa5b5a163f209c8b8d; staged via stage_writer enqueue 1797286796215-C3-MIGRATE-U10 (1 file, new, no base blob, spool != base).
2. consumer-check: compartments_core.py check work/c3-staging/system/scenes/section-zero/unit-10.json --standards plans/context/standards/TIMING_STANDARDS.json exit 0, no findings; scene_load compartment unit exit 0 MAPPED duration 112.3812 background segments 1 SWAP ok; scene_load legacy staged root exit 0 OK.
3. Identity vs live ag46314 audio-layer unit-10 max|dt| beat open/end = 0.000000 s; vs staging-pristine legacy stretch opens max|dt| = 0.286125 s (B094.3 src span exceeds compartment dur, no dur_s; pre-existing retake divergence, dur_s not forced), vs raw src windows 0.747375 s. Full table in row 53087 / work/53087/identity.txt, 26 resolved camera events.
4. Check (4) BLOCKED: no compartments/3 root yet (C3-ROOT row 53289), staging root 0 unit-10 refs, stretch b086b-087 shared with unit-09 beats B086.2-B086.6.
5. compartments.config.json unit-10 file = plans/context/compartments/unit-10.json (landed copy; identical file at c3-staging path).
