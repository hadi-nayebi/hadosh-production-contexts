---
id: N-525
beat: B030
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 1
duplicates: 0
updated: "2026-12-11 17:52 EST"
branch: muse/sz-jobs
---

# N-525 W B030 primary recheck (glaze)

Primary read (text/grep only, no project code run): `assets-intake/glaze/README.md`, `production-notes.md`, `checkpoint.json`, `scene/README.md`, `source/early.py` (grep/head), `sz-jobs/section-zero/jobs/plans/context/B030.md`. Dedup vs JOB-ctx-w-b030-n247 (wording trap / two-axis guides / B029→B031 continuity — none repeated below).

ARC: not asserted — glaze sources read carry no ARC tag for B030; B030.md CONCEPTS (C026-031-5) already in N-247/B030.md, not re-claimed.

3 load-bearing claims, 0 duplicates:
1. **Flat-camera + label registration constraint:** glaze `production-notes.md` ("Grid-map continuity through Beat 37") requires holding "the original flat camera on both vessels and every lateral trial", keeping "the current 2D label offsets as part of the composition", and verifying "name-to-pin leaders and legibility throughout later flowers". B030's same-size/era guides and kayak leader (B030.md PICTURE) must therefore be built in the registered flat 2D composition that later beats inherit — no B030-only camera move or label re-offset.
2. **Style-sheet cite (closes B030.md "style sheet not cited" gap, pending Ravi):** `production-notes.md` specifies Noto Sans at 1280×720 — vessel tags regular 32px, axis labels bold 28px sentence case on dark plaques, names singular/lowercase; `source/early.py:37` axis plaques read "Longer history" / "More recent designs" / "Size", and `checkpoint.json` type block confirms family/32/28. B030 tags ("larger →", "earlier origin" per B030.md) must be checked against this plaque/tag spec, not twodrev defaults.
3. **Speed trap — do not import glaze's later comparison:** glaze `checkpoint.json` comparison ("They're similar in size and history. But the speedboat is faster…", end_beat 37) and `production-notes.md` ("The two examples share size and history… They differ in speed. Brighten the pair…") describe the later speedboat pair / third-dimension setup, NOT B030's canoe/kayak. B030 must stay purely size×history: no speed cue, no height/lift, no brighten-for-speed treatment.

Gaps remaining: CLOCK.md still no B030 row / placed onsets unmeasured (B030.md), live b026-030 STABLE unsynced, twodrev primary still not in synced intake, plan_ready=no, reviewer=ravi pending-review (never self-review).

STATS: `N-525,B030,W,17:51,17:52,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
