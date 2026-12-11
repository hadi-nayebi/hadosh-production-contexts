# CTX-C-B037-CTX — CONCEPTS + PROPOSED + HADI for B037 (split part 2 of C-B037)

Job: CTX-C-B037-CTX (row 1497). Start 12:57:34, end 13:02:40 EST 2026-12-11 (5.1 min — just over the 5-min cap; a slow background grep and the db schema lookup ate time). OBSERVE-only; no scene JSON/fragment/branch/asset written. FRM part (row 1496) was done: 15-row EVENTS table, CLOCK + SOURCES READ. This job added CONCEPTS + PROPOSED + HADI only; no frames re-extracted, EVENTS untouched.

## What was done
- Live fragment b036-040.json verified 200 via gh.py (correct path section-zero/muse-polish/system/scenes/section-zero/b036-040.json).
- Authority package glaze/ re-read: scene.py:113 (lift=ease(t,6.88,10.48), height 2.07977·lift), :148-153 (dashed Speed axis + 'Speed' label + chart('Reference speed', lift) at grid corner, gated on lift>.02), :157-160 (brown speedboat vector (153,77,31) w9/6); style.py chart() (Bold 28 plaque, dark (22,54,64)); spatial.py frame() (clock interp t→[6.1…14.0], teal overlay arrow (36,97,96) w5, alpha=1−E(lift,.05,.75)).
- doc_comments.py "reference speed"/"grid"/"speed": 2 B037-relevant Hadi quotes 2026-12-07 (04:03 grid wave/ripple; 04:01 camera) + (8,−5) sign comment.
- Hadi chat words: NOT found this pass — muse.db schema lookup failed (relation muse.messages not in catalog); H2 still pending (page main-chat transcript 10:14–10:21 / 11:04).
- Added to B037.md: ## CONCEPTS (C036-039-1 temporary id; CPT-B036-B039 not yet run), ## HADI (2 verbatim Doc quotes + sign comment + explicit chat none-found), 6 new PROPOSED items (grid-lift-parity, refspeed-conflict, chip-retime, brown-teal-arrows-missing, houseboat-float-drop, speed-label-keep), ## GAPS section. plan_ready still no.

## Findings
- **"Reference speed" conflict recorded, not resolved:** scene.py:153 draws chart('Reference speed', lift) at the grid corner once lift>.02, and B036.md maps scene t 6.88→cut ~244.88, so the recipe predicts the label visible from ~cut 245.06 onward — but FRM found it absent in all 12 frames 244.04–249.54. Both sides recorded in PROPOSED (refspeed-conflict) and GAPS; needs a C pass at 0.1 s sampling 245.0–246.5 or a spatial.py frame render. Do not guess; do not add the label.
- **Teal-arrow alpha contradiction (new):** spatial.py frame() teal overlay alpha = 1−E(lift,.05,.75) fades OUT as lift grows, but FRM shows the teal SPEED arrow growing 248.04–249.54. Flagged in GAPS for a G pass.
- **Above/below meaning reuse (flag for CPT-MERGE):** C021-025-3 already uses above/below for era (above = old); B037 reuses above/below for speed relative to the reference plane. Same visual, different meaning — PLAN must keep them distinct.
- **open_questions[1] closed:** houseboat at grid height at cut 249.1, below the plane by 249.54.
- **Hadi 04:03:26Z quote is the B037 beat:** "The level grid establishes the speed reference…" — his comment: "The motion graphic needs work and perfection on all metrics, the grid appears without any effect like a wave or ripple" — the grid lift needs a wave/ripple effect, not a pop.

## Playbook defects
- muse.db: the transcript table name in the brief (muse.messages) is not in the db catalog; the schema guide must be read before a db search, or the brief should name the correct table. (No time inside this cap.)

STATS new_items=9 sourced_items=9 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no

CLAIMS:
1. "Reference speed" label is drawn by glaze/scene/scene.py:153 — chart('Reference speed', lift) at the grid corner, gated on lift>.02 — src: ~/workspace/section-zero/assets-intake/glaze/scene/scene.py:148-153.
2. The label is absent in all 12 fresh cut frames 244.04–249.54 — src: plans/jobs/CTX-C-B037-FRM/cut_*.jpg (FRM report CTX-C-B037-FRM.md).
3. Hadi Doc comment 2026-12-07T04:03:26Z: "The motion graphic needs work and perfection on all metrics, the grid appears without any effect like a wave or ripple" — src: plans/context/doc_comments.json (33 comments, "reference speed"/"grid"/"speed" query).
4. B037 teaches C036-039-1 "The lifted grid is a reference speed" — first line "Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below." — src: .sz_jobs_base/jobs/P062-full-video/final_script.json (B037 line); plans/knowledge/concepts/ (CPT-B036-B039 not yet run, temporary id).
5. Live fragment b036-040.json returns 200 at the correct path — src: gh.py GET /repos/hadi-nayebi/hadosh-production-contexts/contents/section-zero/muse-polish/system/scenes/section-zero/b036-040.json?ref=muse/section-zero-polish (status 200, 13:00 EST).
