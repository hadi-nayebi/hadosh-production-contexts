# CTX-CLOCKFIX-B036-B040 (row 2648, family CLK, dispatcher C) — 19:21–19:24 EST — observe only, json_writes 0

Sources: local fragment jobs/SPLIT-P051/wt/system/scenes/section-zero/b036-040.json (git hash-object d36ccde9c3c6… = live blob); jobs/SPLIT-P051/wt/system/compiler/v2/player.js lines 238–246 (mapClock), 389 (space clock null when no `clock`), 397 (points → tracks), 401 (camera on mapClock(this.clock,G)), 442 (points sampled on mapClock(this.clock,G)), 1259–1264 (node span + prim tracks on node time T); context/reports/REVIEW-CTX-P-B038.md claim 3; REVIEW-CTX-AUD-B037-PASTE/B038/B039/B040 claim 1; own 10 ms level scan of review-cut-2e35928.mp4 236–240 s for B036.

Fragment check: spaces.b036 keys = camera, points, why (NO `clock`). Animated points are only `sb` and `sbChip` [263.3819→265.3819, z0.13→2.48103, standard] and `axTop` [256.4667→258.0667, z0.13→2.76315, standard]; all other 44 points are static. Camera: 4 spline tracks (eye/target/f/center), 21 keys 248.5997→253.3697. No inline point tracks in any node/prim. Node `b036-world` span [248.5997, ∞] is on node time → drawn from film 250.733.

## Corrected rows (annotated in place, rows not rewritten)
| file:line (STABLE) | row | written (key+2.1333) | corrected film time (= key) |
|---|---|---|---|
| B036.md:128 | clock header "node/prim/camera keys use NODE time" | camera on node time | points + camera = film; node spans + prims = film−2.1333 |
| B036.md:133 | Camera 21 keys | film 250.733→255.503 | keys film 248.600→253.370; on screen 250.733→253.370 (node appears ~2.13 s into the 4.77 s path), fixed from 253.370 |
| B036.md:140 | Speedboat values chip (sbChip) | position not converted, implied on tray | sbChip position lifts film 263.382→265.382; opacity times unchanged |
| B036.md:141 | Not in B036: lift / axTop | lift film 265.5–267.5 (B038) | lift 263.382→265.382 (starts in B037 tail); axTop 256.467→258.067 |
| B037.md:73 | CLOCK row | space/node = film−2.1333 | space points + camera = film |
| B037.md:74 | CAMERA drop end | film 255.503 | film 253.370 |
| B037.md:79 | SPEEDBOAT lift | film 265.515→267.515 (B038) | film 263.382→265.382 — starts 0.82 s before B037 ends (264.205) |
| B037.md:80 | CHIP at sbChip | on tray during B037 | rises with sb from film 263.382 |
| B037.md:81 | SPEED AXIS axTop growth | film 258.600→260.200 | film 256.467→258.067 — done before prim 61 fades in (258.600), so no visible growth; "only thing that moves" also wrong |
| B038.md:40 | CLOCK row | nodes/prims/camera = film−2.1333 | camera + points = film |
| B038.md:42 | CAMERA last key | (already corrected by reviewer) 253.37 | confirmed film 253.370 |
| B038.md:44 | SPEEDBOAT LIFT | film 265.515→267.515 (reviewer-corrected) | confirmed film 263.382→265.382 |
| B039.md:40 | Nodes: camera last key | film 255.503 | film 253.370 |
B040: STABLE says not live — 0 rows. Prim-based rows (fades, chip swap 267.315–267.515, prim 61/62 fades, B039 rays) untouched — correct as written.

Not STABLE, same error, NOT annotated (follow-up for a G/PASTE pass): B036.md:15, :69, :84, :107, :317 (camera 255.503); B036.md:102 (lift 265.515); B037.md:20, :100 (lift 265.5–267.5); B037.md:265 (camera 255.503); B038.md:98, :109 (lift 265.515→267.515 — deltas vs cut shrink by 2.13 s); B039.md:219 (camera 255.503). B037.md:204/:230 and B038.md:234 already report the render evidence. B036 EVENTS rows 84/107 ("settle in parity") become ⚠: live settles 253.370 = voice-rel +2.64 vs cut +4.62…+5.12 → ~2.0–2.5 s early, consistent with P frames row 110 ("end pose ~2 s early").

## CLOCK.md changes
Cut starts struck + corrected: B036 238.48→238.58 (own scan, −35 dB 238.58 / −40 dB 238.57), B037 244.04→244.31, B038 250.64→250.81, B039 260.14→260.31, B040 264.60→264.90 (REVIEW-CTX-AUD-B037-PASTE/B038/B039/B040 claim 1); note paragraph added before "Cross-check". Cut end / film−cut columns not re-measured.

## Proposed CTX.md clock rule (NOT applied — for HQ/hourly review)
Replace any "nodes/prims/camera = film − 2.1333" wording (CTX.md v20 itself has no explicit rule; it lives in beat-file STABLE headers written by L passes) with, in the OUTPUT section after "Clock only from CLOCK.md":
> CLOCK (player): beats, audio, cues, signals, space3d `points` and space `camera` tracks = FILM time (a space with no `clock` key samples G directly, player.js:401/:442); node `time` spans and prim tracks (opacity/scale/draw) = NODE time = film − 2.1333 after 33.47 s (root film clock, player.js:1264). Convert only node/prim keys; never add 2.1333 to a space point or camera key. Cut starts = CLOCK.md measured 10 ms level-scan values (> −35 dB), not ASR onsets.

STATS new_items=13 sourced_items=13 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no

CLAIMS:
1. spaces.b036 has no `clock` key; animated points only sb/sbChip [263.3819→265.3819] and axTop [256.4667→258.0667] — src: jobs/SPLIT-P051/wt/system/scenes/section-zero/b036-040.json spaces.b036.points
2. Camera keys 248.5997→253.3697 (21 keys ×4 tracks) — src: b036-040.json spaces.b036.camera.tracks
3. Points/camera sampled on film G — src: player.js:401, :442, :239 (mapClock(null,t)=t)
4. Node span checked on node time T — src: player.js:1261 `const on = T >= span[0] && T < span[1]`, :1264
5. B036 cut voice start 238.58 (−35 dB) / 238.57 (−40 dB), 10 ms RMS — src: review-cut-2e35928.mp4 236–240 s scan (this job)
