---
id: N-520
beat: B025
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 1
duplicates: 0
updated: "2026-12-11 17:51 EST"
branch: muse/sz-jobs
---

# N-520 W B025 primary recheck

Primary read (text/grep only, no project code run): `assets-intake/glaze/source/make_map.py`, `assets-intake/glaze/scene/style.py`, `assets-intake/glaze/production-notes.md`; `sz-jobs/.../plans/context/B025.md` (plan_ready:no, sources_read:0, CLOCK row missing). Dedup vs N-242 (narration text, label at (403,537) small+modern, B024→B026 continuity) — none repeated below. ARC: not tagged; no ARC source in primary or B025.md read this pass.

3 load-bearing claims, 0 duplicates:
1. **Label style is namefont, not axis plaque:** make_map.py rewrites `label(d,xy,name,face,a)` → `label(d,xy,name,namefont,a)`; style.py `namefont` = NotoSans-Regular 32px (axis bold 28px is only for `chart()` plaques). Production-notes: vessel names singular/lowercase, keep current 2D label offsets, verify name-to-pin leaders. Closes B025.md "style sheet not cited" gap for the runabout label; PLAN must not render 'runabout' as a bold dark plaque.
2. **Pin coordinate U is not in the glaze package:** make_map.py only string-replaces the label offset `('runabout',U,(422,542))` → `(403,537)` in `words.py` loaded from `/mnt/data/cut31` (absent on this machine, verified). So glaze alone sources the label position, NOT the runabout pin/arrow tip; any plan citing pin coordinates needs words.py or live fragment, not this package.
3. **No highlight/pulse mechanism for runabout in glaze:** `pair`/`select()` highlight logic covers only speedboat/houseboat; runabout is a static word in `flat=scene(9)`. If B025 wants a pulse on 'runabout'/'yacht' mentions, it must be added — nothing to inherit/reuse from the map pass.

Gaps remaining: CLOCK B025 row/clock unmeasured, live b021-025 STABLE unsynced, pin coordinate U unsourced locally, plan_ready=no. Reviewer ravi, pending-review; never self-reviewed.

STATS: `N-520,B025,W,17:50,17:51,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
