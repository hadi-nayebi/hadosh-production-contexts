# C3-MIGRATE-U02 producer report (row 52767, 2026-12-14 16:59 EST)
STATS: new_items=1 sourced_items=12 gaps_closed=0 json_writes=1
CLAIMS:
1. ONE compartments/3 unit file for unit-02 (B010-B021, 12 beats, words inline) at work/c3-staging/system/scenes/section-zero/unit-02.json and plans/context/compartments/unit-02.json, sha256 b313e0f3e338b336cae0532a34d0de7ebeec0e2c757cf1dcae47ca2949fd041f; staged via stage_writer enqueue queued 1797285548025-C3-MIGRATE-U02 (1 file, new, no base).
2. consumer-check: compartments_core.py check work/c3-staging/system/scenes/section-zero/unit-02.json --standards plans/context/standards/TIMING_STANDARDS.json exit 0, no findings; scene_load.js compartment_player.js on the unit file exit 0, MAPPED duration 83.8537, background segments 1.
3. Identity check (2) FAILS as written: max |dt| beat open/end vs old-tree timing.src windows = 9.8275 s (audio-clock span 83.8537 s vs legacy src span 93.6812 s; B010 take 4.8799 s > src window 4.7 s); vs pre-fix generated conversion max |dt| = 0.1550 s (lead clamps B010/B012). Table work/52767/identity.txt.
4. Check (4) BLOCKED: stretch files shared across units (b006-010, b021-025) and no compartments/3 root yet (C3-ROOT); old pieces stay in root include list until root migration.
5. Check (5) PASS as written: compartments.config.json unit-02 file = work/c3-staging/system/scenes/section-zero/unit-02.json.
