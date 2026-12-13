# UNIT3-DESC-9511 row 9511 beats B021-B036 family DOC (local only, NO GitHub/HQ/Drive)
counts: new=1 sourced=4 gaps_closed=0 duplicates=0
plan_ready=no json_writes=0

## Given facts (parent, not re-verified remotely)
Ravi r-185 L-371: unit desc empty moves/keepout counted by jobstats `unit_desc_empty_moves`; unit-03 31/31 fix row9511. t-042: Unit3 desc owed 20:50, land next cycle. cycle2040 found no desc_v1 locally.

## What exists / absent (evidence, searched 2026-12-12 ~20:54 EST)
Searched `~/workspace/section-zero/cycle20*/work` (cycle2000..cycle2050), `cycle2050/src`, `~/workspace/goals/*/hidden_files` by filename (`*unit*03*`,`*desc*`,`*9511*`) + grep `desc_v1|unit_desc_empty|UNIT3-DESC|unit-03`:
- ABSENT: no unit-03 desc file, no `desc_v1` for Unit 3 anywhere local. Confirms cycle2040 `work/report-UNIT3-DESC-STATUS-2040.md` (row9431: NOT FOUND; only JSONs then were cycle2025 b051-055.json/meta.json).
- `cycle2050/src/r9511.md` exists but is 0 bytes (empty row stub — the 31 empty moves/keepout are NOT in it; nothing to fill locally, the desc itself is missing, not merely blank fields in a local file).
- EXISTS (Unit 2 pattern only): `cycle1905/work/desc_v1.json` = `cycle1910/work/desc_v1.json`, job UPDF-DESC-U02 row6998, 13 beats B009(part)-B021(part), keys job/row/cycle/version/boundary/clock_source/beats[]/unknowns; per-beat keys beat/speech_start/speech_end/line_summary/screen_movement_note. It has NO moves/keepout fields — so the unit-03 schema (moves+keepout) is newer than the only local desc_v1; do not copy U02 schema blindly.
- U02 boundary note (usable hinge fact): "Unit 3 opens on camera move on word 'add' in B021"; U02 closes through B020 + B021 sentence 1.
- grep hits in hidden_files were HQ-*.json copies + run-1420 tree rows 6150/6998 (U02), not a unit-03 desc. HQ bodies not read (out of scope).

## Exact fix spec — author unit-03 desc_v1, 31 empty moves/keepout -> 0
Arithmetic check: B021-B036 = 16 beats x 2 fields (moves, keepout) = 32 slots; jobstats counts 31 empty => exactly one slot already non-empty in the shared copy (which one is UNKNOWN locally — author must read the shared desc first and preserve that slot verbatim, not overwrite). Done = jobstats `unit_desc_empty_moves` for unit-03 = 0/31, verified by re-running the counter, not by eyeball.
Per beat, fill BOTH:
- `moves`: non-empty list; each entry {what moves (object/camera/label), from->to (screen position/state), t_on (cut s + trigger word), duration_s, easing if known, src cite}. "Static/hold" is a valid explicit entry; empty list / "" / "TBD" is not.
- `keepout`: non-empty {region(s) nothing may enter/occlude (caption band, labels, arrows, centre focus), why, src cite}. "None — full frame clear because ..." explicit is valid; blank is not.
- Plus U02-pattern fields: speech_start/speech_end from CLOCK (below), line_summary (exact transcript sentence(s); sentence count must equal panel count — lessons.md:3742), balloons <=1/panel (lessons.md:3865 L-350), unknowns[] honest.
- UNKNOWN rule: where no frame/code evidence exists write `UNKNOWN — needs cut frames at <t>` inside the field (non-empty, honest) rather than inventing motion; count those separately in the report so 0-empty is not confused with 0-unknown.

### Per-beat anchors (cycle2050/src/CLOCK.md cut speech; ARC.md ARC steps)
| beat | cut speech | ARC | moves/keepout must at minimum cover |
|---|---|---|---|
| B021 | 121.84-128.68 | ARC-3 (B021-B033/35) | opening camera move on word "add" (U02 hinge); 2D tilt begins, objects lift above table |
| B022 | 129.68-135.90 | ARC-3 | tilt/lift state change or explicit hold |
| B023 | 137.16-143.74 | ARC-3 | ditto |
| B024 | 144.99-149.74 | ARC-3 | ditto |
| B025 | 150.90-158.10 | ARC-3 | speech ends past final_clock window (CLOCK OPEN) — keepout must not clip last word caption |
| B026 | 158.98-165.00 | ARC-3 | tilt/lift state |
| B027 | 166.04-168.26 | ARC-3 | arrow drawn centre->each boat (cut line); CLOCK warns beat-file clock 172.12-174.03 is B028, do not use |
| B028 | 170.18-175.82 | ARC-3 | arrows/boats state |
| B029 | 176.92-185.22 | ARC-3 | ditto |
| B030 | 186.59-192.12 | ARC-3 | wording changed vs script (CLOCK OPEN) — line_summary from cut/new take, flagged |
| B031 | 193.68-195.46 | ARC-3 | speech outside final_clock window (CLOCK OPEN) |
| B032 | 196.94-207.30 | ARC-3 | long beat: moves entries per sub-event, not one blob |
| B033 | 208.28-215.83 | ARC-3 end | shutter/print moment (CLOCK); keepout around print frame |
| B034 | 218.04-224.12 | ARC-4 (B034/36-B048) | camera goes above tabletop, background blur begins |
| B035 | 225.52-237.00 | ARC-3/4 straddle | blur/focus-centre state; long beat, sub-events |
| B036 | 238.58-243.16 | ARC-4 | above-table focus; tray line; 13-arrow local space rule applies from here (ARC 13-arrow) |
ARC cite form: `src: hadi-chat 2026-12-11 16:35 ARC-3` / `ARC-4` (ARC.md:26-27). CLOCK cites: CLOCK.md:26-40 (B021-B035), :56 (B036, CLOCKFIX 2648 start 238.58).

## Gaps (honest, OPEN)
1. Shared unit-03 desc file itself not present locally — authoring/filling must happen where jobstats counts it; this report lands no desc content and claims none landed.
2. Which 1 of 32 slots is already filled: UNKNOWN locally.
3. Actual per-beat motion/keepout content: UNKNOWN until cut frames/code read per beat; spec above is the fill contract, not the fill.
4. B027/B030 wording + B025/B031 window OPENs from CLOCK carry into line_summary.
plan_ready=no json_writes=0
