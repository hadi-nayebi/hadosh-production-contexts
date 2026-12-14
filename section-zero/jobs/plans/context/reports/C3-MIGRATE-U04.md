# C3-MIGRATE-U04 producer report (2026-12-14 17:04 EST)

STATS: 1 staged file (system/scenes/section-zero/unit-04.json, spool sha
7711830fa194e3e4cce46c82ad5d0828ad24442c, base 9133e488c13e95dad366d7f7dc1a009dd90e7501,
queue id 1797285853218-C3-MIGRATE-U04); 12 beats B037-B048; identity max |dt| = 0 ms.

CLAIMS:
- compartments/3 unit-04 file built (to_compartments3 --gen-audio + work/52847/fix.py);
  words inline, tray-world once as unit node, B038 spanning layers as unit nodes,
  B040 shutter SFX, pauses B038 2.862666 / B044 0.337271.
  Check: compartments_core check unit-04.json --standards TIMING_STANDARDS.json exit 0.
- Identity: every beat open equals old film open, dt 0.0 ms, max |dt| = 0 ms
  (table work/52847/identity.txt; B044 onset start stale, chain-derived).
- scene_load compartment_player unit-04 exit 0, MAPPED duration 62.6827, SWAP moved+0.5.
- Check (4) root include removal NOT in this commit: deferred to C3-ROOT row 53289
  (depends all units; U02 precedent; U05 root 9eecf8c7 queued same window).
- Config unit-04 already points at work/c3-staging/system/scenes/section-zero/unit-04.json.
