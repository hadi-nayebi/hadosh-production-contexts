# REVIEW-CODE-B041-B042 — review report (row 2059)

Reviewer: REVIEW-CODE-B041-B042. Start 14:04 EST, report written 14:05 EST. HARD 3-MIN CAP.
Reviewed worker reports plans/context/reports/CTX-CODE-B041.md and CTX-CODE-B042.md
against the intake code (~/workspace/section-zero/assets-intake/). json_writes=0 (neither
worker touched scene JSON/fragments/assets; review touched only report, STATS.csv, job list,
and B041.md maturity/line-number corrections).

## Verdicts — B041 (CTX-CODE-B041, row 2016)

Sourced items counted in B041.md: 10 bullets carry `pass: CTX-CODE-B041` with `src:` (8 picture
claims + 2 OPEN items). Worker claimed 8; file has 10.

1. OK — 13 arrows from one origin, z=2.20977. Verified: names list has 13 vessels
   (flower.py L16), z=2.20977 (L10), a=P(origin) (L27), s.arrow draws (L35-36).
   NOTE: worker cited L8/L13; true lines are L10/L16 (cites off by 2). Corrected in beat file.
2. OK — fixed low-angle camera at t=1, 1280x720 @30fps. Verified: cam=s.camera(1) (flower.py
   L10), camera(t) yaw .86t / dist 29.44975 / pitch 61-56t deg / focal 1120+2927.93 (scene.py
   L14-17), 1280x720 -r 30 in export (flower.py L55). Worker cited L8/L57 (off by 2).
3. OK — pair highlight rings houseboat 6.2s / cutter 7.35s, radius 4+7*alpha, outline
   (255,231,151) w3. Verified: focus E(t,5.85,6.70) (pair.py L5), ring loop (L8), alpha envelope
   (L9), radius (L12), outline (L14). Worker cited L3-11 (off by 2).
4. OK — name plates rounded rect r5, active teal / inactive cream. Verified: plate() (flower.py
   L19-24), fills/text (L21-22), locations houseboat (371,478) cutter (583,494) (L17).
   Worker cited L20-25/L43; true L19-24/L41.
5. OK — pair differs ~2.20 deg in 3D, closest; speed offsets teaching values. Verified:
   README.md L3 (exact sentence), vessels.json houseboat pin L72-77, cutter pin L86-89.
   Cites exact.

B041: verified_ok=5, verified_wrong=0. Gaps closed checked in file: gaps[3] + open_questions[2]
(partly) = 2. EFFECTIVE=yes (sourced 10>=3, gaps_closed 2>=1, wrong 0, json_writes 0,
authority_read=y, PICTURE rows present in B041.md, cites corrected to exact lines below).
Row 2016 flipped done (was done-partial, missing only its STATS row — now supplied).

## Verdicts — B042 (CTX-CODE-B042, row 2017)

Sourced items counted in B042.md: 0 bullets carry `pass: CTX-CODE-B042` — the worker was
interrupted before the beat-file edit (row 2017: "pending (report written 14:01, needs review;
worker interrupted)"). NO `## PICTURE (from code)` section exists in B042.md. The worker's
claims themselves verify fine against the code:

1. OK — image38(7.28) through fixed camera(1). Verified: pair.py L2, flower.py L10 (worker
   cited L7), scene.py L14-19 (yaw .86, dist 29.44975, pitch 5 deg, focal ~4047.93, look
   (-2.92, 2.82, 1.71)).
2. OK — non-pair rays dim to 26% alpha, tags to 30%. Verified: strength=1-focus*.74
   (flower.py L41, cited L42), k*=1-.7*focus (L48, cited L47-48).
3. OK — focus blend 5.85-6.70, 0.20-1.05 s into the B042 line. Verified: pair.py L5, L7,
   voice 39-pair.wav at 5.65 s (L16, cited L19).
4. OK — tip rings pale yellow (255,231,151), radius 4-11 px, houseboat 0.55-1.61 s /
   cutter 1.70-2.76 s into the line. Verified: pair.py L8-14 (6.2-5.65=0.55, 7.35-5.65=1.70,
   1.06 s envelope).
5. OK — tags (371,478)/(583,494) go teal (25,77,76) when focus>.55. Verified: flower.py
   L17, L19-24, L47 (cited L46).

B042: verified_ok=5, verified_wrong=0, BUT EFFECTIVE=no — the CODE-effective rule requires
`## PICTURE (from code)` rows in the beat file and there are none (worker interrupted before
the edit; gaps_closed in file = 0, worker's claimed 1 not in file). Row 2017 left pending for
a CODE-finish re-dispatch (add the PICTURE section from this verified report, then flip done).
No duplicate STATS rows: neither job had one before this review.

## Playbook fix

None from CTX.md. FINDING (worker citation habit, not playbook): both workers cited
flower.py/pair.py line numbers systematically ~2 low (e.g. L8 for L10, L13 for L16, L3 for
L5). Content was right in every claim; line numbers corrected in B041.md during this review.
Suggest a CODE-family note in CTX.md: cite lines by re-checking with `grep -n` before writing
the report, not from memory of the read.

## STATS rows appended

- CTX-CODE-B041,B041,CODE,13:59:09,14:00:00,0.9,10,10,5,0,0,0,yes,REVIEW-CODE-B041-B042,0,0,2,no,y
- CTX-CODE-B042,B042,CODE,13:59:10,13:59:45,0.6,0,0,5,0,0,0,no,REVIEW-CODE-B041-B042,0,0,0,no,y
  (B042 end 13:59:45 approx — worker wrote "13:59:4x"; new/sourced/gaps counted in beat file = 0.)
