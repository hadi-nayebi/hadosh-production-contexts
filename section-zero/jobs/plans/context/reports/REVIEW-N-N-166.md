# REVIEW-N-N-166 — N-166 (REVIEW, B044)

Reviewer REVIEW-N-N-166, 2026-12-11 19:42 EST. Noema row N-166: REVIEW B044, 15:28–15:29, new 10 / sourced 10 / gaps_closed 0 / authority_read y, effective pending-review (src: Drive HQ n-042).

N-166 reviewed CTX-CODE-B044's 10 `## PICTURE (from code)` bullets (the only 10-item set on B044 matching her counts). Her per-claim job doc is not available locally ("on her machine, not here" per B044.md), so all 10 claims were re-checked here against the primary sources in assets-intake — not a 5-sample, a full 10.

## Verdicts (10 claims checked against primary sources)

1. Houseboat image — OK. pair/beat41.py:12 `houseboat18.png`, :14 `boat=tight(hull_full)`, :79 `vis=smooth(t,.30,1.12)`, :82 `center=[356.,399.]`, `length=174.`; green leader :85-86.
2. Cabin window — OK. pair/beat41.py:33 `cx,cy=162,59`, :34 radius 14 / 13.5, :38 warm `(75+49*lamp, 152+67*lamp, 212+38*lamp)`, :40 strength `u*.94*(1-.76*bright)`.
3. Cabin glow timing — OK. pair/beat41.py:79 `glow=smooth(t,2.37,2.82)`; pair/visual41.json `window_light_seconds [2.37, 2.82]`.
4. Reflected trace — OK. pair/beat41.py:88-89 `pulse=smooth(t,.21,.55)*(1-smooth(t,.92,1.58))`, origin→tip line, green `[155,219,176]`.
5. Workshop reuse — WRONG as cited. Bullet cites workshop/ending.py:118-123; lines 118-123 are endframe() focus/mix code. The hull reuse (`if T['home']['start']-.2<t<T['moves']['start']`, comment "The actual ceramic hull…", `hull=tabletop(...)`) is at ending.py:125-129. Substance true, cite off by 7 lines — off-by-a-few = WRONG per CTX.md. Annotated in B044.md.
6. Coordinate strip — OK. workshop/ending.py:36-57: bracket `[ size, history, speed ]`, 49 px tall, cream fill `(238,231,209)`, highlight `(149,70,32)`; coords :53-54 `y=562; x=132`.
7. Camera — OK. pair/beat41.py:70-71 `u=smooth(t,4.52,7.02); z=2.02+.16*u`; plate is last frame of 40-picture.mp4 (:105-106 `-sseof -1`).
8. Flower positions — OK. flower/flower.py:17 locations `houseboat:(371,478)`, `cutter:(583,494)`; :32 green `if selected and focus>.6`.
9. Pair narration — OK. pair/checkpoint41.json narration: "The houseboat. It's designed to be a home. Which of our three numbers tells you that?" — exact.
10. Pair dissolve — OK. pair/beat41.py:97-101 dissolve `d=smooth(t,4.72,5.44)`, glass settles 7.02; pair/visual41.json `match_dissolve_seconds [4.72, 5.44]`, `glass_camera_settles_seconds 7.02`.

## Counts

STATS new_items=10 sourced_items=10 verified_ok=9 verified_wrong=1 duplicates=8 playbook_defects=4 effective=no json_writes=0 events_added=0 gaps_closed=0 plan_ready=no authority_read=y

- verified_ok 9 / verified_wrong 1; effective no — N-166 is a REVIEW job, so effectiveness is whether its verdicts were right. She filed verified_ok=0 / verified_wrong=4; re-check finds 9 of 10 claims correct, only 1 wrong (and that one only as a cite — substance true). Her review misjudged the work it reviewed, so the review itself was not effective.
- STATS-NOEMA.csv row N-166 updated: verified_ok 9, verified_wrong 1, effective no, reviewer REVIEW-N-N-166. duplicates=8 and playbook_defects=4 left as filed — unevidenced without her job doc, flagged here, not silently rewritten. (Note: her duplicates=8 likely counts the CODE pass restating W-pass visual[3]; but re-deriving with file:line cites is the CODE family's defined job, not duplication of new items.)
- B044.md: 9 PICTURE bullets maturity raw→checked (REVIEW-N-N-166); workshop-reuse bullet annotated WRONG with correct lines 125-129.
- Side flag (not a verdict, out of N-166 scope): her n-051 blocker claim says B044 workshop/pair primary is "absent in assets-intake" — pair/beat41.py + workshop/ending.py + flower/flower.py all exist and were read here. That blocker claim looks wrong; belongs to N-261's review, not this one.

## Playbook fix

- REVIEW-N sampling needs the worker's per-claim job doc reachable before review starts — same as REVIEW-N-N-152 found: a row whose job doc lives only on Noema's machine cannot be claim-verified, only file-verified; HQ should require the doc on the shared branch (or a pasted CLAIMS list) before a REVIEW-N job is dispatched.
