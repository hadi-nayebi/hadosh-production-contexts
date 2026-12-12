---
beat: B045
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B045-ASSETS-HANDOFF
updated: "2026-12-11 22:55 EST"
---
# B045 assets/hand-off (shared 2026-12-11 22:55 batch, awaiting Ravi review; no conditional pass)

Sources: queue-2238/B045-planready.md, queue-2245/B045-audio-audit.md, plans/context/B045.md (frontmatter updated 2026-12-11 15:39 + 21:27 review). shared 2026-12-11 22:55 batch, awaiting Ravi review; plan_ready: no, verified: 0.

## Load-bearing claims (max 3)
1. **Bracket/arrow are specs, not named shared assets; axis mapping open.** Exact src: `"asset": "bracket strip: generate from strip() spec (font pfont, rounded rect fill (238,231,209,246) outline (154,145,118))"` and `"text": "Exact 3D axis directions/projection for the arrow displacement in our player (ChatGPT uses project() of mesh points); need to map axis 0/1/2 to our tray Size/History/Speed axes."`
2. **Held build moves the wrong thing and must be rebuilt.** Exact src: `resolution: cut wins (camera/motion established by cut): rebuild BA-B045 from demonstrate()` — held keys move houseboat IMAGE; cut moves only arrow (green mesh (74,103,29), dashed ghost, tag restamped teal).
3. **Hand-off timing/exit unmeasured, live unbuilt.** Exact src: `plan_ready: no — missing: C pass 0.5 s cut-frame confirmation of EVENTS rows (arrow arrive times derived from ending-cues word times, not measured in cut); live unbuilt` and `plan_ready: no — needs C-pass 0.5s cut-frame confirmation, EVENTS time reconciliation (CLOCK 284.94 vs final_clock 285.167), dedupe, Ravi review`.

## Objectively incorrect thing
Bracket font conflict: assets row says `font pfont` while PICTURE/strip() spec says NotoSans 30. One is wrong; generating from pfont would not match cut. FIXED in this handoff: NotoSans 30 (per B045.md PICTURE/strip() L36-47) is the spec; pfont is deleted/superseded and must not be used. Reviewer != owner still confirms against cut frame before plan_ready. Also clone-as-final (`"use": "clone voice (final once wording locked)"`) contradicts Ravi-only — already flagged in audio audit, must be retired, not carried into hand-off.

## Exact assets/hand-off pass/fail criteria to close plan_ready (ALL required, else FAIL)
PASS only if, in shared muse/sz-jobs plans/context/B045.md + named shared asset paths (local-only = FAIL):
- Bracket strip asset/text-layer named with exact shared path, NotoSans 30, cream fill (238,231,209,246), outline (154,145,118), rust highlight (149,70,32), position x=132,y=562 (1280x720), highlight/fade timings from coords().
- Houseboat-arrow/ghost/tag assets named: green mesh arrow (74,103,29), dashed line (100,117,91), dot (107,122,94), guide line (89,107,70), teal tag; stripped() flower (houseboat removed); hull fade; NO houseboat-image move keys remain in BA-B045.
- Axis mapping table axis 0/1/2 -> Size/History/Speed with exact 3D directions/projection in our player, amps 0.52/0.52/0.43, origin z=2.20977, launch/arrive(+0.08)/return(next launch-0.01) per gesture.
- C-pass 0.5s cut-frame confirmation recorded (not derived word times), CLOCK 284.94 vs final_clock 285.167 reconciled to one start, exact exit state for B046 entry (arrow back at original, bracket state/grey/fade, tags, camera pose, end time).
- Ravi-only audio criteria from queue-2245/B045-audio-audit.md also pass (single Ravi clip, zero clone/placeholder-final); assets alone do not close plan_ready.
- Reviewer != owner (Ravi review), dedupe done, gaps recounted.
FAIL if any asset unnamed/spec-only, axis mapping open, image-move keys remain, timing derived/unreconciled, exit state unrecorded, evidence local-only, or reviewer == owner. No conditional/rough pass.
