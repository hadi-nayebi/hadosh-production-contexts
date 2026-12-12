---
id: N-268
row: CTX-W-B071
beat: B071
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:09 EST"
attempts: 1
report: JOB-ctx-w-b071-n268.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 1}
start: "17:08"
end: "17:09"
branch: muse/sz-jobs
---

# N-268 W B071 primary observe

ARC: ARC-9 House tour (B06x–B077, second tour duplicating boat sequence on house side) closing toward ARC-8/10 return — pull-back from local homes to shared house direction before cutter/patrol and sphere. `src: hadi-chat 2026-12-11 16:35 ARC-9`; 13-arrow rule `src: hadi-chat 2026-12-11 16:47 ARC-13ARROW` (see claim 3).

Preflight PASS (primary reachable, text-only, no code run): `assets-intake/computer/` — `Direction-section-transcript.txt`, `notes.py`, `home_space.py`, `purpose_return.py`, `polish-ledger.txt`, `review-clock.json`, `review-word-timing.json`, `shot_clock.py`, `README.md`; final_script B071; HADI_ARC; Ravi `plans/context/B071.md` (plan_ready:no, sources_read:0, gaps: W intake unread — this pass closes that). final_script B071 kind:same src:est>cut start 479.29 dur 6.9 speech 6.1: "Pull back from the homes. Their arrows draw together again, and the direction they share comes back into view." (B069/B070 absent — script jumps B068→B071.)

3 load-bearing claims, 0 duplicates vs B071.md (which held only narration + generic Hadi decisions):
1. **ID trap: final B071 = computer beat 63, NOT computer beat 71.** Transcript 2:46 line = B071 verbatim; `review-word-timing.json` beat "63" start 165.74, words Pull 165.87 → view. 171.43; `review-clock.json` ["63",6.4]; `shot_clock.py` poses '63':153.9 → '63a':157.55. Computer beat "71" is the later English/languages pull-back (255.11) — pulling its assets/timing for B071 would be wrong-beat. Clocks do not transplant: final dur 6.9/speech 6.1 (est>cut) vs review 6.4 vs pose span 3.65 scene-seconds; pulses for pull-back/arrows-together/shared-direction must be measured on placed Ravi take, primary timings are relative shape only.
2. **Motion is restore-then-recede, in two beats — B071 must not finish the resolution.** `notes.py` '63': "Restore the house snapshot orientation, recede along the house shafts, and reveal their shared mean." Mechanism: q=t−121.4 (`purpose_return.py`), so beat 63 pose 153.9 ⇒ q≈32.5; `home_space.local_geometry` rotate reverses ease(q,32.7,35.2), material tint/planes/labels fade 32.6–35.2 (un-tilt, un-tier first); `visit=ease(u,34.75,50.6)*(1−ease(q,35.22,38.34))` then reverses the dolly (zoom 1+2.2·visit), slowed so "camera clears the home examples before returning to boats" (polish-ledger 75–76, unstretched take, camera time independent of voice). Contraction to overlap + house/boatness labels + trace to common origin belong to 63a/B072 (notes '63a', polish 77–82, depart/back labels q≥36.6) — a simple zoom-out, or resolving fully into the mean inside B071, contradicts primary and steals B072.
3. **12 homes + 1 mean = the 13 shafts; do not invent a 13th home.** `home_space.HOMES`: 12 illustrative examples, 4 each wood/brick/stone; `house_plane=area_age/3.2` "in the plane perpendicular to the house mean, before local zoom" — individual spread is deviation around the mean, not independent directions. Reveal branch (`purpose_return.py`, q 35.25–39.5): 12 arrows tail→blend(center,target,reveal·(1−ease(q,36.35,37.95))) ink (134,185,216) w4.0, plus house-mean arrow tail→center w5.5 — "draw together" is spread factor →0 onto the mean shaft. Satisfies ARC-13ARROW as 12+mean; PLAN must keep mean visibly distinct (thicker) while individuals contract, material inks (wood/brick/stone) fading with mat ease before contraction so shared direction reads as one ink.

Gaps: placed Ravi onsets unmeasured, live b071-075 fragment not re-opened this pass, B069/B070 retirement reason unverified, plan_ready=no, json_writes=0.

STATS: `N-268,B071,W,17:08,17:09,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
