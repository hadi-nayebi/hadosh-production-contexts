# RES-SCOUT-1613 report — 4th resource-scout run (16:22–16:24, TIMED OUT)

Job file: plans/jobs/ctx/2244.md. Status at timeout: running (updated 16:22); body now records the timeout. One commit under this id: 13cc279 (start 16:22). No wiring edits made — nothing was committed after the start.

STATS new_items=0 sourced_items=0 events_added=0 gaps_closed=0 duplicates=2 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. Drive re-scan found 8 files not cited anywhere in plans/ (grep-verified): Motion and Shutter Review mp4+zip, final-round preview 0m00-1m20 mp4, Reconstruction-Review mp4+zip, Full Editable Cut mp4+zip, Beats 083–087 Earlier vs Current.png, Beat 079 Three directions.wav, Cost and Phrase Source.zip, Beat 007 Bulb A/B jpg+mp4. Content unverified — next scout must verify before wiring (candidate R-047+).
2. Drive computer.tar.gz + oned.tar.gz are duplicates of assets-intake (INTAKE_index.json lists _downloads/computer.zip + oned.zip; assets-intake/computer/ + oned/ exist) — rejected, same as glaze.tar.gz run 1.
3. GitHub re-scan (opening-1d) found unwired: section-zero/cues.json, motion-plan.json, video.json, render.py, tools/, assets/; qa/ 10 files (beat-01-r2-lock, beat-02-cumulative-approval, beats-01-through-03-lock, ceramic-clearance, clearance, native-samples, revisions, timing-basis, verify_clearance.py, verify_scene_words); direction/ subdirs continuity, final-editable, tray-entrance. Content fetch aborted by timeout — next scout must fetch heads + list subdirs before assigning R numbers.
4. R-035–R-040 NOT consumed: job RES-2219 (row 2219) still pending (updated 16:06); left for dispatcher to spawn. R-046 already in RESOURCES.md (added 16:18 by another pass).
5. Muse-data (d) re-scan NOT STARTED. No new files in plans/observe or plans/plan since 15:44.

## Next scout (5th run) must do
- Verify Drive candidates' content (watch/open at least the B007 bulb files, B083–087 png, B079 wav) then wire as R-047+ into RESOURCES.md + SOURCE_MAP.md.
- Fetch GitHub heads (timing-basis.json, clearance.json, motion-plan.json, cues.json) + list continuity/final-editable/tray-entrance, then wire.
- Run (d) Muse-data re-scan (memory search for Hadi decisions since 16:04 not yet in RESOURCES.md).
- Check whether RES-2219 has run; if done, mark R-035–R-040 wired.
