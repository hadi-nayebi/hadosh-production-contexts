---
beat: B045
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B045-FIXPACKET
updated: "2026-12-11 23:05 EST"
---
# B045 fix packet — apply-ready edits / measurements / ruling questions
Sources: stage-2300/B045-gapclosure.md (13 rows) + stage-2250/B045-{planready,audio-audit}.md + stage-2255/B045-assets-handoff.md. Stale-local B045.md basis, NOT shared-fresh; ZERO GitHub/Drive. No self-review verdict; reviewer: Ravi. Local = NOT DONE until shared.

## Load-bearing claims (max 3)
1. 0/13 gaps can close from text alone: rows 1,2,4,7,10,13 need build/C-pass measurement, 11 needs a Ravi clip, 12 needs generated assets.
2. Text-only apply-ready edits exist now for rows 9,11(clone retirement),12(font/spec) — exact old->new below; applying them closes 0 gaps until Ravi review.
3. plan_ready: no, verified: 0 until execution in shared plans/context/B045.md + Ravi review.

## Gap rows -> exact action
1. film_range unmeasured/not built — MEASUREMENT (post-build only): integrator builds B045 in shared player, record `film_range: <start>-<end>` from player timeline in B045.md replacing `film_range: unmeasured`; do not estimate from CLOCK 284.94. RULING if no integrator: Ravi name integrator+collection (options: Ravi / noema / other lane; rec: Ravi names, since live head muse/section-zero-polish is his integration).
2. film_t0 unmeasured — MEASUREMENT: same build, record `film_t0: <measured>`; must equal film_range start (row1) or explain offset in same edit.
3. Beat-41.pdf not read — MEASUREMENT/READ: worker opens `workshop/beat-notes/Beat-41.pdf`, appends cited extracts (page+quote) to B045.md, replaces gap text with `Beat-41.pdf read <date>, cited pp.<n>`; if file absent in shared tree, record exact absent path as blocker, do not paraphrase from memory.
4. 0.5s cut-frame confirmation owed — MEASUREMENT: C-pass frames at 284.94,285.44,...,291.44 (0.5s grid to 291.5), table frame-time vs EVENTS row confirmed/corrected per row; derived ending-cues word times marked `derived` until frame-confirmed.
5. Axis directions/projection — MEASUREMENT: from demonstrate() record table `axis 0->Size, 1->History, 2->Speed` (per trio criterion) PLUS exact 3D direction vector + projection per axis, amps 0.52/0.52/0.43, origin z=2.20977; if demonstrate() mapping differs from 0/1/2 order, table shows source order, not assumed order.
6. B041-B044 houseboat/cutter tags green as in cut? — MEASUREMENT: check each B041,B042,B043,B044 tag colour in cut frame vs shared build, table beat|cut|build|match; any mismatch = continuity edit row for that beat, not B045.
7. Not in live / EVENTS missing x13 — RULING for Ravi: who integrates B045 into live and in which collection? Options: (a) Ravi integrates, (b) noema builds on muse/sz-jobs for Ravi merge, (c) defer. Rec: (b) — keeps live head Ravi-only while making EVENTS testable. No text edit closes this.
8. C### ids pending, CPT B041-B045 not run — MEASUREMENT: CPT worker runs B041-B045, writes assigned C### ids into B045.md replacing `C### ids pending`; until then keep explicit blocking row, do not invent ids.
9. duplicates:13 — APPLY-READY EDIT (shared B045.md, after dedupe): old `duplicates: 13` -> new `duplicates: 0` ONLY with deduped body + `gaps_open: <recounted listed rows>` in same commit; if body unchanged, leave 13. Recount must equal listed open rows (13 minus any Ravi-confirmed closures).
10. CLOCK 284.94 vs final_clock 285.167 — MEASUREMENT: C-pass worker states which is beat start from primary cut (first B045 frame/word onset), edit B045.md to one `start: <value> (source: <frame/onset>)`, other value retained as `superseded: <value> — <reason>`; delta is 0.227s, do not average.
11. Placeholder Ravi + clone-as-final — APPLY-READY EDITS now: old `"use": "clone voice (final once wording locked)"` -> new `"use": "RETIRED clone — never final (Ravi-only)"`; old `"asset": "our Ravi placeholder assets/audio/voice/placeholder-ravi/B045_ravi.wav (branch 71977c5)"` -> new `"asset": "PENDING Ravi final clip — path/duration/Ravi word onsets (move/this/size/this/history/lift/speed/end) to be measured from Ravi take; placeholder is not final"`. Clone word times (move 0.16...end 5.79) stay labelled clone-only, never copied as Ravi timings. Closing needs named Ravi clip + Ravi listen.
12. Bracket/arrow specs, no assets — APPLY-READY SPEC EDIT + generation step: old `bracket strip: generate from strip() spec (font pfont, rounded rect fill (238,231,209,246) outline (154,145,118))` -> new `bracket strip: generate from strip() spec (font NotoSans 30, rounded rect fill (238,231,209,246) outline (154,145,118), rust highlight (149,70,32), x=132,y=562 1280x720) — asset path PENDING`. Then generate/name bracket + green mesh arrow (74,103,29)/dashed ghost/tag assets, rebuild BA-B045 from demonstrate(), delete houseboat-image-move keys; write exact shared paths into B045.md.
13. Exit hand-off to B046 — MEASUREMENT (post C-pass): record `exit: arrow=<original pose>, bracket=<grey/fade state>, flower=<pose>, tags=<state>, camera=<pose>, end=<time>` in B045.md and copy verbatim as B046 entry; no values invented pre-measurement.

## Objectively incorrect thing found + corrected
Gapclosure row 4 / B045.md `gaps[4]` labelled `CLOSED (grid laid)` contradicts 21:27 review `fresh 0.5s cut-frame confirmation still owed, not closed`. CORRECTED in this packet: row 4 is OPEN; apply-ready edit old `CLOSED (grid laid)` -> new `OPEN — grid laid, 0.5s cut-frame confirmation owed` before any gaps_open recount.
