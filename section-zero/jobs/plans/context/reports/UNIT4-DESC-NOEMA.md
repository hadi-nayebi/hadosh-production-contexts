# UNIT4-DESC-NOEMA (row9562, cycle2105run) — report

Independent Noema Unit 4 per-line description per Ravi r-188. Local only; no GitHub/HQ. Target path when parent commits: `plans/context/units/unit-04/desc_noema_v1.json`; built here as `work/desc_noema_v1.json`.

## Counts (validated)
- Panels: 13 (one per beat B036–B048, in order); beats dict: 13
- moves non-empty: 13/13; keepout non-empty: 13/13
- Cut span: 238.58–303.98 s (CLOCK src/CLOCK.md lines 56–68); summed speech windows 53.69 s; t0<t1 and non-overlapping asserted
- JSON loads (`json.load` + `python3 -m json.tool`): OK
- text_source: r-188-locked-s2 ×1 (B036), clock-fragment ×12 (B037–B048)

## Transcript gap (honest)
Transcript is LOCKED per r-188, but `src/u4transcript.md` fetched empty (0 bytes — absent at that path; `src/u4desc.json` also 0 bytes). Only B036 s2 text was supplied in r-188 ("We need a third number, pointing straight up from the tray."). All other panel texts are CLOCK quoted first/last-word fragments (e.g. B040 "Let's … too.", B046 "To … number.") marked `text_source: clock-fragment` — no full line invented. Balloons/words therefore fragment-based except B036; replace when locked transcript lands at a real path.

## Moves derivation
From ARC-4 (camera above tabletop, blur, B034/36–B048), CLOCK notes/keywords, and r-188 anchors: tray + third number up (B036), below tray (B037), watch tray (B038), speed question (B039), snapshot/flash 265.133, picture 265.34 (B040), search/which way (B041), cutter (B042–B043 speed), purpose regroup + "up?" (B044), move/changes (B045), fourth number onset 291.76 (B046), perpendicular to three, keyword 295.64 (B047), step inside computer, camera onset 301.07 (B048, hinge to ARC-5). Moves are derived description, not cut-frame-verified in this job.

## Constraints honoured
- B041–B048 beat FILES untouched (description only, as Ravi asked); no scene JSON, json_writes to live = 0
- Format mirrors src/desc03.json panels (panel,beat,text,balloons,words,t0,t1,frame_t,frame,note,keepout,moves) + text_source/arc; frame_t = t1−0.25, frame = frame_t×30
