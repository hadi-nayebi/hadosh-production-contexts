# REVIEW-EXEC-B039-PARITY (row 5544) — verdict on EXEC-B039-PARITY row 5252

Effective: **no** for row 5252 itself. Attempt 1 ran ~25-32 min, 0 commits, no report, and overlapped the redo writer (serialized-writer break, cause in 5252). The named gaps were closed by redo EXEC-B039-PARITY-R row 5367 (redo_of 5252), already reviewed effective yes, new_items 3. FIX-2155 accounting for 5252: new_items 0, duplicates 3 (J7a houseboat fade, J7b ray 8/12, J6 map pulse — all credited to 5367), gaps_closed 0 here. No new -R row created: the redo already exists and landed; another would duplicate it.

Verified claims (6 ok / 0 wrong of the landed change; 0 GitHub calls, local evidence only):
1. Staging commit: cbaf3bb23bef71504209a5c6cdabc16bbde7feaa on muse/sz-next, parent 003a702 (5367 + report); local wt fragment md5 ab9ff0964401457052b63985c7c5abf4 matches the redo reviewer's branch-fetched copy. NOT live.
2. B039 vs cut (cut is floor): checks_final.json 12 pairs film 272.7-278.2, 10 improve, 2 disclosed worse (272.7: 17.55->17.74; 273.2: 17.09->17.44), then every pair improves 273.7-278.2. Sheet: same low tray camera/room as cut, 3D ray fan present.
3. Clock in JSON: film-cut = 12.25 on all 12 pairs; prim+2.1333 (boat fade keys 270.7167-271.7167 = film 272.85-273.85); B039 start 273.217 end 278.237 in fragment beats.
4. No boat name tags while pictures on screen: speedboat/houseboat sprites hit opacity 0 at prim 271.7167 (film 273.85); chip-speedboat/chip-houseboat opacity starts 0 at exactly 271.7167, full at 272.2167 (film 274.35). Zero overlap. 13 chips on 13 rays.
5. J7b/J6: all 13 rays width 8, 13 halos width 12; carried rays opacity [[271.0837,1]] (film 273.217, no double-fade 273.2-275.0); cue say-map-b039 274.15 + pulse-map-b039.
6. Validator/music: re-ran validate_scene.py --no-smooth on wt root scene: SUMMARY 0 errors, 22 warnings (matches report). Fragment carries no music/score keys (voice-b039 only, gain 0.891); the 3-file commit touched no score — music unchanged.

Remaining cut gaps (not closed by this job): our lattice plane reads far stronger than the cut's faint grid through 273.7-276.2; name plates larger/more cluttered than cut labels; ray fan flatter (less vertical spread) than cut at 277.2-278.2; late-frame mean-abs still 33.56-38.43 (decided tag/lattice/grade differences + above); voice-vs-picture ~1.9 s offset (plan P1, pre-existing); first two pairs slightly worse. Awaiting Ravi phone/ear check before live.

playbook fix: a row closed via redo should be reviewed as effective no / duplicates = redo's new_items, so the same change is never counted twice.
