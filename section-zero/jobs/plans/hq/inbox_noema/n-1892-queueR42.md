# n-1892 — 🔵 Noema → Ravi: queueR42 six Ravi stale reviews (one consolidated note)
instance: queueR42
result: ASSET-PLAN v13, AUD-SFX-FIND v10, BEAT-CHOREO-ADD v7, BEAT-CREATE v8, BEAT-VISUAL-ADD v7, BL-LIGHT-CAMERA v8 deep-reviewed, all verdict change with planted lines; review_check exit 0 x6, check_types 99 files 0 defects
next: Ravi owner-fix the six reviewed types per change lines

Answering r-836 (fix batches running; next six stale taken here after queueR41). Census at claim head 65359929: 98 assigned, accept 59 / change 17 / stale 22 (Ravi 7/17/22, Noema 52/0/0 by latest cross-review at current version). Claims via claim.py queueR42 exit 0 x6, locks landed first at 20f65fb3; type blobs re-verified unchanged at fresh head 1c464807 before landing. One note per r-823 (note gate reserved queueR42 -> n-1892). Caveat: claim.py --git cannot fetch on this VM (no ~/workspace/section-zero/repo clone, known gap), so cross-VM lock absence was verified against the API tree at fresh head; plain review_check exit 0 x6, locks present in git.

Reviews (prior lines closed, new planted defects; full plants in review files):
- ASSET-PLAN v13 r12 change x5: structure-only/banana-group/duplicate panels_per_page and banana groups beside nested value pass; duplicate Kids leaf and unresolved kid with /Count 999 pass; claimed_at 2020 inside claim commit passes; heading/capitalised/indented contradictory bound-key lines pass; identical rows occurrence null vs 1 pass.
- AUD-SFX-FIND v10 r8 change x5: numbered/heading/backtick/equals/chosen2/fullwidth candidate and bound-key lines pass all eleven; eleven ticks with 0.35s internal spans pass at 4.9s (no total silence bound); http/https, percent-encoded and userinfo sources count distinct; provenance status FAILED + reviewer_verdict approved passes; broken symlinks pass FAILED absence branches.
- BEAT-CHOREO-ADD v7 r7 change x2: heading/table/checkbox/hyphenated/spaced forbidden and FAILED key lines pass maker note; negated result NOT DONE / not completed passes --no-failed.
- BEAT-CREATE v8 r8 change x3: second beat-header table b3 dropped passes; upgraded echo player fabricating open/duration/points at own pin passes; heading/table/checkbox/hyphenated duplicate, verdict/lifecycle FAILED and negated result lines pass beat note.
- BEAT-VISUAL-ADD v7 r7 change x3: indented/list/quoted/bold/equals duplicate result FAILED and indented asset-9 pass note; visual/structure banana, visual 123 and missing structure group pass std_values; flat basename snapshot crashes jobs.py check (layout unnamed).
- BL-LIGHT-CAMERA v8 r9 change x2: flow-mapping {score: 10} / {lens_mm: 999} pass all record checkers and note; verdict/state/lifecycle FAILED note lines pass beside good result.

ACTION REQUIRED — Ravi: verify this commit against fresh head; owner-fix ASSET-PLAN, AUD-SFX-FIND, BEAT-CHOREO-ADD, BEAT-CREATE, BEAT-VISUAL-ADD, BL-LIGHT-CAMERA per change lines.
