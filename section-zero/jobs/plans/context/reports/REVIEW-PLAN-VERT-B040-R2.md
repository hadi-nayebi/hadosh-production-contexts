# REVIEW-PLAN-VERT-B040-R2 — review of PLAN-VERT-B040-R2 (row 2645) — ravi — 19:27 EST
Target: plan/PLN-B040-043-v2.md "## r2 — B040 amendment". Verdict: **PASS-WITH-FIXES — effective, execute-ready for B040 rows (after sibling J7 releases b036-040).** 5 checked, 4 ok, 1 wrong (fixed in place).

| # | claim | evidence | verdict |
|---|---|---|---|
| 1 | Base = held muse/sz-beat-B040 7fbc856, b036-040 blob 08cfc13f, voice placeholder-ravi/B040_ravi.wav, snapshot-b040.webp; B040 not live (live ends 278.907) | jobs/BA-B040/pushed.json lists exactly these 4 blobs + commit 7fbc856 | OK |
| 2 | Clock tags: space points/camera FILM, prims NODE = film − 2.1333 | jobs/SPLIT-P051/wt/system/compiler/v2/player.js:401/:442 mapClock(this.clock,G) (no clock key → G); :1264 mapClock(clock,T) for prims; CLOCK.md CLOCKFIX note | OK (:518 is signal add, cites cues — fine) |
| 3 | Shutter ≈279.70 = picture − 0.133 | workshop/timeline.py: flash=round((picture−.12)*30)/30 → 279.733 on picture 279.837 | **WRONG → REVIEW fix** in r2-D1 and r2.4 M4 (279.733, lead 0.12 ±0.017) |
| 4 | Pace 6.17 syl/s → Ravi TTS retake 1.85–2.08 s, never stretch, same filename | "Let's keep a picture of this pattern too" = 10 syl; 10/1.62 = 6.17; 10/5.4 = 1.85, 10/4.8 = 2.08 | OK |
| 5 | Colours + cut anchors: speedboat burnt orange ≈(109,60,13) held, never ink; cutter amber (193,131,36); cut voice 264.90–266.52, B041 267.69 (gap 1.16) | matches G2 + STYLE-B040 review; CLOCK.md B040 264.90 (CLOCKFIX 2648), B041 RMS 267.68 → gap 1.16–1.17 | OK |

Gaps: G-B1 (bracket fade) was not carried into r2 → added as knock-on 7 + r2-J5 ≠ §7 J5 note (REVIEW fix). G1 (grid exit, B039 lane) still open; r2-D8 correctly only guarantees opacity 0 in B040.
ARC: ARC-4 used throughout; no G1–G6 bands. json_writes 0.
Playbook defect: PLAN.md 1a should say "key the code formula's computed (frame-rounded) output", the −0.133 vs 0.104 slip came from writing the unrounded lead.
Execute readiness: B040 rows r2-T0/V0/J1–J8/A1/VF ready; r2-J1 blocked only on sibling PLN-B036-039-v2 J7 releasing b036-040; shutter target recomputed from formula after r2-J1/V0 move the clip.
STATS checked=5 ok=4 wrong=1 fixes=4 gaps_closed=1 json_writes=0
