# REV-U4-GEN-INPUTS — verdict: SHORTCUT (2 must-fix, both in the retime/pause rows)

Reviewed: unit4-build/GEN-INPUTS-DECISIONS.md + gen-inputs-decisions.json (116 rows) + work/u4-gen-inputs/ (task.txt, items_*.py, write_decisions.py; census.py named in claim_proof does not exist there).
Read-only. Dec 26 2026, 14:01–14:15 EST. Focus: must-fix only, the four points named in the brief.

Live facts used (commands from PROJ):
- `ffprobe` unit4-ravi-v2/work/audio/u4-v2-voice.wav and clean-music/units/u4-clean-bed.wav: both 65.400 s, 48 kHz = 1962 frames exactly.
- kit/build_unit.py L104: `for k, v in r['scene_props'].items(): sc[k] = v` (a custom property, nothing retimes). kit/retime_scene.py runs separately on a scene COPY, drops frames P+1..P+n, proof built in.
- unit4-build/compare_gen_u4.py: judges GEN frame f vs v3 frame f; only per-entry `judge {kind: time-shift}`; no global frame map.
- spec/render.json skeleton: frame_end = dump frames (1962). spec/sound.json: `pauses = []` "the v2 log takes are already retimed; a pause map would retime them twice".
- work/u4-camera-motion-audit/README.md L36-39: opening swing f2-96, settles f96, 47 still frames before B037. Decisions GA-2: tray divisions shrink ending f93; SO-1: speed grid enters ~f143.
- work/u4-retime-frame-map/README.md L16-17: the 1908-basis edits (… 1272-9, 1272-8, 1514+17, 1685+28, 1785+20) are already baked into the 1962 basis.
- Census `python3 work/rev-u4-gen-inputs/census.py` (log census.log): 3 rows name a retime edit; 2 outside the "new 1962-basis edit" set (PA-3 ~f1274, U4-47 f1685+28). Unseen plant `retime edit list entry at f1272 (−8)` (unicode minus, old-basis edit): recognised as old basis (plant.log).

## MUST-FIX 1 — PA-1 (B036→B037 trim 1.81→1.50 s) as written is not executable and would show a jump [a + c]
The trim itself is right (1.81 s breaks the idea bound 1.1–1.5 s, Hadi's rule). The route is wrong:
1. `render.json scene_props retime` only stores `sc['retime']`; build_unit never retimes. Built scene stays 1962 f, voice unchanged, pause stays 1.81 s → rule still broken while the row reads "done".
2. If kit/retime_scene.py is applied with P=91 (the row's "frame 91 -9"), it drops picture frames 92–100: the last 4 moving frames of the camera swing (settles f96) and the end of the division shrink (ends f93) → a visible snap at the settle. The decision says "voice only" but the picture must drop the same 9 frames or voice drifts 9 f early against every word-synced event after f91.
3. Exact consequence of a correct −9 trim: unit length 1962 → **1953 frames (65.1 s)** (→1950 if PA-3 later trims 3 f). C1 1–680 → **1–671**, C2 681–1298 → **672–1289**, C3 1299–1962 → **1290–1953**; the every-3rd-frame draft grid is on the retimed basis. Compare vs v3 dump: **unchanged only if compare runs on the 1962-frame build before the retime**; comparing the retimed 1953 scene frame-for-frame vs v3 misaligns every frame after the cut (compare has no global map). Audio: voice wav needs the same 9-frame (14,400-sample) cut inside the B036→B037 silence (sound.json `pauses=[]` becomes `[[P,-9]]`; its "would retime twice" note is about the old 1908 edits only); bed re-cut from in-point 8574735 to 65.1 s (one continuous run, shorter end, never stretched); Unit 5 bed in-point moves 14,400 samples earlier so it continues where Unit 4 is cut; Unit 5 offsets in joined films −0.3 s.
**Fix (into the row):** cut point P inside the still span f97–133 (so P+1..P+9 ≤ 142, before the speed grid at ~f143), proven still from the built 1962 dump (presence+matrix identical over the dropped frames). Build the spec on 1962 → run the existing compare vs v3 unchanged → kit/retime_scene.py `--pauses '[[P,-9]]'` on a copy → drafts/assembly from the 1953-frame copy; voice cut at the same P; chunk ranges and bed length as above. No scene_props entry.

## MUST-FIX 2 — U4-47 and PA-3 name old-basis edits in "the edit list" [c]
PA-1 defines "one edit list applied by kit/retime_scene.py". U4-47 says "Retime edit at f1685 (+28) kept in the edit list" — f1685+28 is a 1908-basis edit already in the 1962 dump and the v2 voice; written into the GEN list it would apply twice (the B047 pause ~2.5 s, everything after shifted +28). PA-3 "~f1274" sits on the old 1272 edits with no basis named.
**Fix:** state in both rows: GEN edit list = new edits on the 1962 basis only (PA-1, plus PA-3 if measured > 1.65 s, at its 1962 frame); U4-47's 1.6 s pause already exists in the 1962 basis, no edit.

## Checked, right (with conditions; ARCHIVE, not blocking)
- (b) NE-1 size/history axes kept past f93 through B043, shrink before the B045 register (~f1300): correct — B038 names both, they were introduced in Unit 3 (story order holds), only the divisions leave. Condition: compare will see them where v3 has none; U4-SPEC-FILL declares the span in intended-differences.json (currently 0 HISTORY entries).
- (c) SC-2 fleet rescale to locked scale: correct (same asset same size film-wide, avoids a size jump at the 3→4 join; focus by colour per standards L52). Condition: cards, pins, focus rings, leader ends derive from the rescaled hull bounds, not v3 matrices (SC-3 already says cards from the kit label builder); boat matrices declared as intended difference.
- (d) CM-3 rush from B048 onset easing to rest at f1962: acceptable for the Unit 5 join only if the f1962 end pose stays exactly the v3 f1962 pose (only interpolation changes), so Unit 5's first frame still matches; WL-3's housing-leave fallback covers the slower approach to the screen plane. Note: with PA-1 the rush ends at f1953.

Archive rows written to ops/review-archive.jsonl. Must-fix rule added to section_zero_unit_upgrade "Checks by job type".
