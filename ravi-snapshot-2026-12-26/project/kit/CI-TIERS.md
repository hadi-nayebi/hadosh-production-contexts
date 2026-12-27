# CI tiers: which checks may refuse a Blender session, render or draft

SYS-GATE-FILM-ONLY, Dec 25 2026 (Hadi's yes 18:32, structural change 1). Source of truth: `TIERS` in `kit/ci.py`; `kit/test_ci_tiers.py` (T8) fails if this table and `TIERS` disagree.

- **film**: tests what a viewer would see: builder, gate, compare, frame/label/arrow/audio/fade/asset logic on spec or real scene data. A film FAIL (or NOT RUN) refuses admission.
- **report**: code tidiness, staging/import scanners, catalogues, ops/dashboard/register suites. A report FAIL is printed by `--require` ("does not block") and gets a job; it never refuses.
- Missing or misspelled tier = film (fail closed). An untiered test file found by discovery also refuses.
- Freshness: the gate hashes every `kit/*.py` module plus the closure of every film check (wherever it lives). The only files left out are report-check entry scripts no film check runs or imports, and ops/ files reached only by report checks. A kit module is never left out (editing `kit/arrow_seat.py` refuses).
- Duplicate result rows for one check name in `ci-last.json` refuse (corrupt record).
- Fast admission run: `python3 kit/ci.py --tier film` (runs only film checks), then `python3 kit/ci.py --require`.

| check | tier | reason |
|---|---|---|
| `build-checks` | film | proves the builder's frame expectations (check_expect) used by build_unit verify |
| `builder-verify` | film | builder VERIFY path derives from the spec under build; wrong verify = wrong scene passes |
| `builder-dryrun` | film | every spec key the builder dereferences, exercised before Blender; build breaks are scene faults |
| `builder-preflight` | film | every build_unit layer on the unit spec; a layer failure means the scene cannot be built right |
| `encode-splice` | film | BT.601/709 colour at joins; wrong tag changes the colours the viewer sees |
| `eval-state-plain` | film | evaluated-state reader that frame checks and compares depend on |
| `grid-asset-pure` | film | grid asset placement/look (visible grid) |
| `overlap-stable` | film | label/arrow overlap resolution (visible collisions) |
| `sparse-keys` | film | keyframe/motion sampling (visible motion) |
| `loudness` | film | audio loudness the viewer hears |
| `qa-join-music` | film | music-bed level across unit joins (duration + near-silence depth) the viewer hears |
| `audio` | film | unit audio build: voice placement, music bed, effects |
| `fades` | film | fade timing/shape (visible pops) |
| `leader-fade` | film | leader-line fades (visible) |
| `u2-check-fades` | film | Unit 2 fade check on scene data |
| `presence` | film | object presence keying (things appearing/disappearing on screen) |
| `compare-gen` | film | every-frame compare against reused footage |
| `set-expose-compare` | film | workshop set exposure compare (visible set) |
| `gate-motion-audit` | film | gate motion audit: arcs, grid stability on evaluated frames |
| `u2-export-fades` | film | fade input export feeding the fade check |
| `u2-check-dump` | film | dump acceptance: the scene data every film check reads |
| `u2-look-auto` | film | render look settings (Cycles look the viewer sees) |
| `u2-set-link` | film | linked workshop set incl. LANGUAGE MODELS sign |
| `u2-preview` | film | preview assembly and stutter scan (what Hadi watches) |
| `u2-cam-rig` | film | camera rig (only the camera moves) |
| `ci-tiers` | film | the admission gate itself; a broken gate could admit a film failure |
| `arrow-logic` | film | arrow head seat and size (P1/P2, screenshots #5/#6), tethers following their word at both ends every frame (P3/P4, screenshot #7), overlap shrink (P5c), arrow_pair one source, world settled-head tie (K7) and the known-bad catalogue of these checks; no Unit 3 gate runs them on a real scene yet (gap G3), so this test is today's only guard and must block |
| `arrow-layer` | film | build_unit's arrows layer (KIT-BUILD-ARROWS-GRID, G1): arrows/history rods/leaders/hub grid built from spec through the gate's own plan functions; refuses per-arrow hub height, grid off the hub, v6-size heads, missing overlap key, v6 anim lengths; what the viewer sees of every arrow and the grid comes from here |
| `draft-selftest` | film | draft render preset (40%, samples 1, step 3), chunk render and draft assembly: the code that makes the drafts Hadi watches |
| `ci-snapshot` | film | CI run machinery (frozen snapshot, lock-wait timeout); a broken runner can hide or fake film results |
| `cpu-lock` | film | CI run machinery: kit/ci.py takes the CPU slot through kit/cpulock.py as a critical caller; a broken lock starves CI so film checks never run (Dec 25 19:36: 26 of 28 not run) |
| `ci-render-detect` | film | CI run machinery: serial mode only for a real Blender binary or a held blender.lock, and one lock wait per serial run; a false serial starved the film gate (Dec 25 19:36) |
| `chunk-scope` | film | decides which rows a chunk build (`--range`) keeps: a wrong scope builds a chunk with a missing or stray object on screen (KIT-CHUNK-SCOPED-BUILD-2) |
| `selftest-info` | film | the GEN build launches whatever kit/selftest_checks says and writes its result beside the build (`<out>.selftest.json`); a refusal there would stop a correct chunk reaching the screen (KIT-SELFTEST-CHECKS-OFF-BLENDER, Hadi 21:19 Dec 25) |
| `spec-eval-delta` | film | composition expectations include layout delta transforms the way Blender composes matrix_basis; without them the verify flags correct objects (86 in U3 C1) or misses a real offset (KIT-SPEC-EVAL-DELTA, Dec 25) |
| `text-facing` | film | declared label FONT faces the camera by Damped Track TRACK_Z (rotation only); a missing/wrong constraint or an engraved label constrained is wrong on screen (KIT-TEXT-FACING) |
| `staging-imports` | report | code-structure scanners only: single entry point (no gate calls the arrow checks directly) and staging-import scan; staging copies are non-importable `*.py.retired` since KIT-RETIRE-NONIMPORTABLE, so a scanner miss cannot change any frame |
| `chunk-stills` | report | picks which still to show for review; does not change any frame |
| `look-census` | report | prepared look node setups in asset libraries vs spec groups; the GEN ensure_look_input read-back remains the gate, this only warns earlier |
| `drawn-opacity` | report | drawn-opacity model for fade/label/text checks; report tier only during the Unit 3 pipeline freeze (Hadi Dec 25 21:19: no new gate in front of the film mid-unit) -- promote to film between units |
| `drift` | report | ops drift rules on the register |
| `redo-chain` | report | register redo-chain bookkeeping |
| `constraint` | report | dashboard constraint panel |
| `under-review-cap` | report | under-review WIP counting/reporting, cap decision Hadi's |
| `rules-0155` | report | register rules |
| `method-panel` | report | dashboard method panel |
| `focus` | report | register focus / launch ordering |
| `strip-counter` | report | dashboard counter |
| `headline-watchable` | report | dashboard headline |
| `verdict-per-job` | report | register verdict bookkeeping |
| `roles` | report | ops role jobs |
| `roles-fix` | report | ops role jobs |
| `verdict-rereview` | report | register review bookkeeping |
| `dash-problem-stale` | report | dashboard staleness |
| `rework-gate` | report | register rework gate |
| `throughput-first-round` | report | throughput metrics |
| `ready-count` | report | register ready count |
| `dailies-trigger` | report | dailies reminder logic |
| `dashboard-atomic-png` | report | dashboard image write |
| `known-bad-shapes` | report | known-bad catalogue tooling |
| `render-policy` | report | ops render-policy wording/checks |
| `throughput` | report | throughput metrics |
| `lanes` | report | ops lane counts |
| `skill-render-policy` | report | skill text check |
| `debt-duplicate` | report | request ledger duplicate rule |
| `claim-dims` | report | register claim-proof gate |
| `photo-apply` | film | photograph re-expose apply: wrong-frame/other-blend/changed image or missing record means the wrong picture on screen |
| `dash-panels-agree` | report | dashboard panels share one debt computation |
| `future-timestamp-gate` | report | register refuses new/changed future timestamps |
| `timestamp-order-gate` | report | register timestamp spelling/order gate |
| `auditor-dailies-rule` | report | auditor DAILIES rule on the register |
| `blender-detect` | report | ops Blender-process detector (one source) |
| `chat-scan` | report | clerk chat-scan verbatim-body gate |
| `code-done-evidence` | report | register code-done evidence gate |
| `daily-feeds-constraint` | report | constraint-chain launch ordering |
| `skills-panel-match` | report | dashboard skills panel worker identity |
| `started-kind-gate` | report | register started_at/kind-at-launch gate |
| `wrangler-draft` | report | render wrangler chunk-draft target |
| `skills-table-r2` | report | skills-audit table judgment refusal (skills tooling) |
| `long-job-split` | report | register long-job split-reason gate (est_min over 25 needs long_reason or split_into) |
| `estimate-rebase` | report | register estimate-rebase gate (stale sibling est_min under last actual refused) |
| `code-done-review-entry` | report | register code-done review-coverage gate (build/research code-done needs scheduled/running review or verdict) |
| `dead-worker-held-state` | report | held hold-reason refusal + running job with finished worker named (drift/dashboard) |
| `finished-at-on-done` | report | register finished_at-on-done gate (entering done auto-stamps named or refuses garbage/future) |
| `overrun-cause-on-done` | report | register overrun-cause-on-done gate (entering done past est_min needs a measured overrun_cause; unmeasurable done refuses by name) |
| `archive-report` | report | review-archive report: dead targets and skill-gap baselines (rows since source fix, census-bound) |
| `review-spelling-evidence` | report | register review-close spelling/shape evidence gate (census + unseen plant, or claim none with reason) |
| `prose-count-evidence` | report | register code-done prose count evidence gate (evidence prose digit tokens bound to stored logs or exempt by name, or claim none with reason) |
| `census-evidence` | report | register code-done census evidence gate (census universe is every member of the named source: judged + named-unjudged = source count bound to a stored log, or claim none with reason) |
| `corrective-wait-unblock` | report | register corrective-job unblock gate (a job declaring corrects_finding may not depend, directly or transitively, on the waiting-on-Hadi job causing the finding) |
| `hadi-wait-blocker` | report | structured waiting-on-Hadi blocker (waiting_on who/since/delivered accepted by STALEHOLD, validated by jobsdb, counted by dashboard; malformed fires/refuses by name) |
| `audit-admission-film-use` | report | register audit-admission gate (video research AUDIT entering running/code-done needs film_use naming an existing build/gen consumer + film element; scheduled open, history untouched) |
| `judged-dimensions` | report | register judged-dimensions gate (video research AUDIT entering code-done records every printed dimension judged or named unjudged with reason + consumer; scheduled open, history untouched) |
