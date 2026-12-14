# C3-MIGRATE-U01 producer report (row 52647, 2026-12-14 17:33 EST)
STATS: new_items=1 sourced_items=9 gaps_closed=0 json_writes=1
CLAIMS:
1. ONE compartments/3 unit file for unit-01 (B001-B009, words inline, no music) at work/c3-staging/system/scenes/section-zero/unit-01.json and plans/context/compartments/unit-01.json, sha256 82a5ffa83766af38400a1e409413ee4ca8c45b9856bd0fa062328be6f0c39c79; this run fixed core C26 B009.w15 yacht zero-span (+1 ms) and staged via stage_writer enqueue queued 1797287588409-C3-MIGRATE-U01 (1 file, new, spool != absent base). Never live.
2. consumer-check: compartments_core.py check work/c3-staging/system/scenes/section-zero/unit-01.json --standards plans/context/standards/TIMING_STANDARDS.json exit 0, no findings; scene_load.js compartment_player.js on the unit file exit 0, MAPPED duration 46.2998, background segments 1, music none, SYNTHETIC/IDENTITY ok.
3. Identity check (2): max |dt| = 0.4899 s vs old-tree timing.src windows (ag46314-live b001-005+b006-010) AND 0.4899 s vs onset beat_start/end windows; <=1 ms does not hold (placeholder takes vs cut windows, B003/B006 take > src window), no dur_s forced. Full table in row 52647 report + work/52647/identity.txt.
4. Check (4) DEFERRED: no compartments/3 root at work/c3-staging/section-zero-b001-035.final.json, stretch b006-010 shared with B010 unit-02; root include removal owed at C3-ROOT row 53289.
5. Check (5) superseded as written: compartments.config.json unit-01 file = plans/context/compartments/unit-01.json (landed copy, sha identical to staging copy; L-838), not the staging mirror.
