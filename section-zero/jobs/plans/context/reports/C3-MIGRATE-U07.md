# C3-MIGRATE-U07 producer report (row 52967, 2026-12-14 17:11 EST)
STATS: new_items=1 sourced_items=13 gaps_closed=0 json_writes=2
CLAIMS:
1. ONE compartments/3 unit file unit-07 B066-B079 (13 beats, words inline, background computer-void once, no music, empty visual layers - no visual doc, audio layer) at work/c3-staging/system/scenes/section-zero/unit-07.json and plans/context/compartments/unit-07.json, sha256 96f56477c30b03ba6af7aad08e5b3ab0aa273c345b26af596c9d08f781f0fe05; staged via stage_writer enqueue 1797286204122-C3-MIGRATE-U07 (1 file, new, no base blob, spool != base; queue drained, head faa75431 match).
2. consumer-check: compartments_core.py check work/c3-staging/system/scenes/section-zero/unit-07.json --standards plans/context/standards/TIMING_STANDARDS.json exit 0, no findings; scene_load compartment unit exit 0 MAPPED duration 79.4749 background segments 1; scene_load legacy staged root exit 0 OK duration 1202.63869.
3. Identity vs live ag46314 audio-layer unit-07 max|dt| beat open/end = 0.000000 s; vs staging-pristine legacy stretch src windows max|dt| = 0.659020 s constant pre-existing offset (B066 src span excludes pause its timing.dur_s includes). Full table in row 52967 / work/52967/identity.txt, 14 resolved camera events.
4. Check (4) BLOCKED: no compartments/3 root yet (C3-ROOT), staging root 0 unit-07 refs, stretch b076-080 shared with unit-08 beats B079.1-B080.1.
5. compartments.config.json unit-07 file = work/c3-staging/system/scenes/section-zero/unit-07.json.
