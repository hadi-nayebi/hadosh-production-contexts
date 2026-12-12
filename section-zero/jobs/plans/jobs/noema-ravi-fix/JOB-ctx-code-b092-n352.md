---
id: N-352
row: CTX-CODE-B092
beat: B092
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:24 EST"
attempts: 1
report: JOB-ctx-code-b092-n352.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:22"
end: "17:24"
branch: muse/sz-jobs
---

# N-352 CODE B092 observe (read-only text, no code run)

ARC intended: ARC-12 language space / dictionary — a definition must land on (near) the same direction as boatness, second definition kept, before B092a circles / B093 changed-word container. Src: `plans/context/B092.md` hadi_direction[3] DICTIONARY; `jobs/B087-107.md` §0.7 (b086e-092, B092 keep 7.8), §1 B092 row.

Preflight: PASS for text — `plans/context/B092.md` read; JSON `jobs/J0118-values-merge/work128/sc/section-zero/b088-092b.json` read as text (only B092-bearing scene fragment in sz-jobs tree). No code/player run; picture claims text-only, not frame-verified.

3 load-bearing claims, 0 duplicates vs B092.md/N-289 (W SKIP):
1. **JSON is a skeleton: the intended two-arrows picture is not built, and its only visual note leaks into B093.** `nodes/signals/cues/tracks` are all `{}`, B092 `on_screen_text: []` — no gold boatness ray/label, no aqua definition ray, no lead line, no land-close cue, despite narration "the two arrows land close" and §1 picture ("the concept of boatness" over the definition row; aqua "boat" ray). `visual.notes` also disagrees on labels (gold "boatness" kept + aqua labeled "boat" vs §1 "the concept of boatness") and says the aqua label "settles out as the container comparison begins" — that is B093's beat, with no cue in either fragment to execute it. Decision: pick one label scheme, build rays+land-close/settle cues in b088-092b (or record upstream pose it inherits), before PLAN treats narration as picture.
2. **Clock/voice are placed and Ravi, but a Hadi swap path is wired in the metadata.** B092 655.987–663.868 (7.881s, matches §0.7 keep 7.8); `voice-b092` = `ravi-b092` 656.087–663.368, gain 0.861, 0.500s tail to B092a — no long static hold. But `voice_mode: "ravi (hadi take exists…; P063 adds the hadi variant)"` and `audio.voice` points at `assets-intake/five/five/assets/092.wav`: in Ravi-only mode swapping that variant in is a hard FAIL (zero non-Ravi), so the variant must stay unplaced. Absolute times are +50.587s vs §1 cut clock (605.4–613.2) — never copy §1 times into this fragment.
3. **Metadata will mislead PLAN: stale collection, zeroed counts, draft purpose.** `B092.md` frontmatter: `collection: b091-095` (B090/B091 retired; JSON correctly jumps B089→B092), `gaps_open: 0, sources_read: 0, passes_done: 0, plan_ready: no` while listing gaps[0..2] OPEN and narration `src: none, maturity: raw`, "Not in the live video". JSON agrees it is unbuilt (`status: cut only (rebuild as-is…)`, purpose/title "A second route to boatness — draft: needs Hadi", `motifs: [M12]` undefined in-fragment) vs §0.7 role "second definition". Fix collection/counts/title before PLAN trusts either file; do not retire B092.

Gaps: upstream inherited pose (gold ray origin), placed Ravi word onsets for land-close cue, player frames (label legibility, aqua/gold separation), live/sz-jobs JSON sync, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-352,B092,CODE,17:22,17:24,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
