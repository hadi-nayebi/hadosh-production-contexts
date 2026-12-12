---
id: N-637
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:13 EST"
branch: muse/sz-jobs
---
# N-637 DOC audit: label/plaque legibility defects census

Read-only grep of `JOB*.md` in ravi-fix/ only (537 files at snapshot, concurrent writes); no project code run. Standards in corpus: cap ≥34px @1280×720 target, 27px hard floor, contrast ≥4.5:1 floor / ≥7:1 target, legible 412×915 portrait, handwritten ink-no-plaque on tray/boat/object. ARC-tag: cross-cutting legibility. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Mentioned everywhere, measured almost nowhere.** `label` in 276/537 files, `plaque` 75, `legib*` 50 — but cap-34 standard cited in only 31 files, `contrast` in 38, portrait `412` in 18. So ≤7% of the corpus even names the measurable gate; the rest assert legibility in prose. Census verdict: no corpus-wide cap/contrast/phone measurement table exists to audit against — legibility is currently an opinion field, not a checked one.
2. **Concrete defects cluster B021–B035 and are stale-unclosed, not fixed.** Known FAILs recorded: B021–035 labels 13–16px (below 27 floor), B031–035 chips cap ~20 (×1.7 to reach 34 overlaps 9+ pairs and destroys size×history position=meaning), B021-025 cap ≈16–22px / contrast 4.72–5.53:1 measured against f9f36ea. Staged fixes exist on paper (cream plaque cap 35–38, ink-on-cream ~15:1) but repeatedly marked NOT verified in player / tray contrast in situ / phone cap 34×412/1280=10.9px borderline. Until player frames re-measure cap+contrast+overlap on live head, these count OPEN, not closed.
3. **Structural blockers make the gate unmachine-checkable.** Recurring across files: plaque-vs-handwritten/ink ruling OPEN (8 files), ink-no-plaque unverified incl. houseboat/house/boatness plate assets (12), zero-size label parent boxes w/h=0 defeating overlap/legibility validators (4), `on_screen_text=[]` contradicting plaque/chip nodes on screen (41), History-plaque vs spoken "age" mismatch (32). A validator cannot pass/fail what is undeclared, zero-boxed, or unruled; Ravi/Hadi ruling + on-screen-text inventory + non-zero child geometry must precede any legibility PASS or plan_ready.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-637,ALL,DOC,18:12,18:13,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
