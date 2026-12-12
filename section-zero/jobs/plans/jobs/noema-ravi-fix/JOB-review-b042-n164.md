---
id: N-164
row: REVIEW-B042
beat: B042
family: REVIEW
stage: review
status: done-unreviewed
owner: noema
updated: 2026-12-11 15:29 EST
attempts: 1
report: JOB-review-b042-n164.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 7, minutes: 1}
start: 15:28
end: 15:29
branch: muse/sz-jobs
base: 349ac63
plan_ready: no
---

# REVIEW Ravi B042.md (sz-jobs blob 349ac63) — N-164

Verdict: **FAIL plan-ready (honestly self-declared), effective=no as PLAN input yet.**
Strong CODE recipe, unsafe clocks/counts. Checked vs final_script.json B042 and audit b041-045.json B042.

## Verified ok (7)
1. Narration exact "Look at the houseboat and the cutter."; final_script start 291.22 dur 2.8 speech 2.0 kind same.
2. Story function: B041 question → reveal closest pair → B043 size/history/speed comparison.
3. Fixed camera; pair selection = houseboat+cutter; non-pair dim, pair emphasis, staggered tip rings (pair.py cites).
4. Focus recipe quantified: ramp 0.20–1.05s into line, plates ~0.65s, green ~0.71s.
5. Ring recipe quantified: houseboat 0.55–1.61s, cutter 1.70–2.76s local.
6. Conflicts named: houseboat tag/no-dup rule; teal-flash port below cut (no dim/rings).
7. plan_ready:no, C-pass + live-unbuilt named.

## Wrong / load-bearing defects
1. **Three clocks, no placed anchor.** CLOCK 271.54–273.46 vs final_clock 271.833–274.067 (Δ0.29/0.61s) vs script 291.22 vs audit scene 275.815–278.615. film_t0 null. PLAN copying any one misplaces rings/dim; conversion table absent.
2. **Stale STABLE.** Sources say film ends B035 / live fragment fetch failed; live has since built B036–B039 (ends 278.907). B042 still unbuilt, but entry pose/continuity must be rechecked against current live, not reset-era state. No live_base sha.
3. **Count contradiction:** 13 vessels/rays vs EVENTS/visual "all 14 tags". Cutter added vessel — is tag count 13 or 14? PLAN cannot lay out tags until resolved.
4. **Colour contradiction:** CODE active plate teal (25,77,76), selected rays green (32,95,77); W/H say tags "turn green". Which surface is green in cut vs code? Unresolved, affects asset/JSON colour spec.
5. **Mis-mapped Hadi quote:** 2026-12-07 material/durability comment (wooden homes, later beats) pasted into B042 by topic, maturity raw, "verify mapping" — counts as sourced, changes no B042 decision. Duplicate/generic Hadi rules repeated in PROPOSED + HADI + second PROPOSED.
6. **Duplication/raw bulk:** two PROPOSED + two PASSES sections; 29 raw vs 20 checked items, 8 src:none (collection/status/cut_range/gaps). W visual/story duplicated by CODE/H passes without dedup/hash.
7. **EVENTS not measured:** rows reuse W frames, cut partial, "dimmed ~40% by eye" vs code 26% alpha — eye estimate contradicts recipe, unflagged. No word onsets for houseboat/cutter vs ring peaks (pulse standard unverified).
8. **No PLAN spec:** no node ids, label cap/contrast/phone check, pulse amount/spacing, neighbour entry/exit contract (B040 thumbnails leaving = open), owner for C/CLK pass. CONCEPTS no C### id.

## Fix to make effective
- CLK pass: one placed anchor + cut→placed conversion per event; word onsets vs ring peaks.
- Re-fetch live b041-045 + live_base sha; entry continuity from B041 as built.
- Resolve 13-vs-14 tags and teal-vs-green with frame grabs (C pass).
- Delete mis-mapped Hadi quote or move to its beat; dedup PROPOSED sections, duplicates=0.
- Add PLAN acceptance: caps ≥34px, contrast, pulse 0.10/spacing, thumbnail exit time, owner.

STATS: N-164,B042,REVIEW,15:28,15:29,1,15,7,7,8,6,8,no,ravi,0,0,0,no,y
