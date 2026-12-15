# FILM-U04-B037-RISE-TIMING producer report
STATS: claimed=1 done=1 gaps_closed=1 json_writes=1 flipped=1 reviewed=0 minted=0
CLAIMS:
- Row 37877 B037 rise timing vs approved Unit4 v7 P4-P5 (PDF sha256 f9f8d28d re-measured): B037 speedboat-climb-start layer [4.7, voice_end-0.19275] removed (climb no longer starts ~1 s before the line; approved P3-P4 speedboat-above-grid / houseboat-below reference read untouched); B038 speedboat-rise time[0] anchored {"word": "B038.w01", "edge": "onset", "off": "std:cut-on-word"}, end P5 1.59, pulse at 0.250175 word B038.w01 (Watch onset beat-local = lead 0.250175 + t0 0.0).
- Depends_on row 52847 done/effective yes; base = current staging rem unit-04.json ba3a543d7a4b (row 37797 spool landed, queue 0), --base-from work/37877/pristine, no regression.
- Staging muse/sz-next via stage_writer enqueue 1797290424322-FILM-U04-B037-RISE-TIMING, spool blob 990b7140c89e != base ba3a543d7a4b.
- compartments_core check unit-04.json --standards TIMING_STANDARDS.json exit 0 (validate 0); scene_load.js exit 0 MAPPED 62.6827 IDENTITY ok, resolved speedboat-rise.start 0.2502, no climb layer in B037; validate_visual_compartments 1 error / 0 warnings identical to pristine (pre-existing tray-world carry until B048, out of scope).
- Check wording note: P4 speedboat is above grid by approved design; satisfied as not yet climbing above its P4 pose. Live not touched; P4/P5 frame check + promotion owed by main/reviewer after staging batch lands.
token FILM-U04-B037-RISE-TIMING
