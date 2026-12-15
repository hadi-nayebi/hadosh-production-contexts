# VOID-U05-IMPL producer report (row 58017)
STATS: claimed=1 done=1 gaps_closed=1 json_writes=1 flipped=1 reviewed=0 minted=0
CLAIMS:
- Unit 5 background is now ONE self-contained object in unit-05.json unit.visual.background: {asset: null, state: invisible, kind: none, track [@B049 invisible, @B056 invisible], fade_in/fade_out anchored spans, halo: null, src VOID-RECIPE-1844 ADDENDUM}. Void = invisible/none; no gradient file, no void.png, no halo asset (halo would be a separate image layer). Dead computer-void/void.png registry entry removed (grep void.png = 0).
- Generic compiler/validator: compartment_player.js paints a background segment only when asset present AND state != invisible; validate_visual_compartments.py accepts asset null only with state invisible (unit + beat override).
- Staging muse/sz-next via stage_writer enqueue 1797293826933-VOID-U05-IMPL, --base-from work/esc1912/pristine, spool blob 1f389087f185 != base ba882ab9ae3a.
- Checks: scene_load.js unit-05 exit 0, MAPPED duration 106.6522, background segments 0 (void, no workshop bleed); check_all edited == pristine (1 pre-existing C23 carry_in finding, unit-04 0); validator unit-05 10 errors/23 warnings == pristine (pre-existing ravi-* path errors), no new findings.
- Frames via tools/render_slot.sh (fast, 3 frames): work/esc1912/frame-b049-void-master.png + frame-b052-void-master.png, 1280x720 all-black void. Honest limit: composed from the mapped scene (background #000, 0 bg segments); no staging warm-server checkout exists on this VM, so a warm staging capture is still owed by reviewer/main after the batch lands.
- Parent 20595 closes only after different-worker review of this row.
token VOID-U05-IMPL
