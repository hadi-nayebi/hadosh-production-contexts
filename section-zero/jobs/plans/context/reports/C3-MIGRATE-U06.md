# C3-MIGRATE-U06 producer report (row 52927, 2026-12-14 17:07 EST)
STATS: new_items=1 sourced_items=10 gaps_closed=0 json_writes=1
CLAIMS:
1. ONE compartments/3 unit file for unit-06 (B057-B065 + B059.1, 10 beats, words inline) at work/c3-staging/system/scenes/section-zero/unit-06.json and plans/context/compartments/unit-06.json, sha256 4209d0d441768284a3cf05a35ef76934577c89dae585746ff1c02a14bf69c934; staged via stage_writer enqueue queued 1797286031308-C3-MIGRATE-U06 (1 file, new, no base).
2. consumer-check: compartments_core.py check work/c3-staging/system/scenes/section-zero/unit-06.json --standards plans/context/standards/TIMING_STANDARDS.json exit 0, no findings; scene_load.js compartment_player.js on the unit file exit 0, MAPPED duration 69.7625, background segments 1, SWAP/IDENTITY ok.
3. Identity check (2): vs old tree work/ag46314-live unit-06 derived (lead+take+tail) max |dt| = 0.0000 s EXACT; vs staging stretch timing.src windows (b056-060/b061-065, offset B057) max |dt| = 1.3225 s (B057-B060 exact, B061-B065 +0.9145 s VAL-CONTIG seam, B065 end +1.3225). Full table in row 52927 report + work/52927/identity.txt.
4. Check (4) BLOCKED: no compartments/3 root yet at work/c3-staging/section-zero-b001-035.final.json (C3-ROOT) and stretch b056-060 shared with B056 unit-05; old pieces stay in root include list until root migration.
5. Check (5) PASS as written: compartments.config.json unit-06 file = work/c3-staging/system/scenes/section-zero/unit-06.json.
