---
id: N-335
row: CTX-CODE-B075
beat: B075
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:22 EST"
attempts: 1
report: JOB-ctx-code-b075-n335.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:19"
end: "17:22"
branch: muse/sz-jobs
---

# N-335 CODE B075 observe (read-only text, no code run)

ARC intended: ARC-8/9 kinds inside a family — other boats' local steps generalise cutter→patrol into sport/transport directions from the shared origin, ending calm with house+boatness+patrol+sport+transport legible for B075a kinds/B076 house-map recall. Src: `brief-b066/B071-075_v2.1.md` §1 B075 row, §4.8-9; `sz-jobs/.../plans/context/B075.md` LADDER.

Preflight: PASS for text — B075.md read; staged JSON `hidden_files/p076-exec/stage/.../b073-077.json` reachable, B075 beat/nodes/cues read as text. No b073-077 scene JSON in sz-jobs tree; staged file is rough 2D fallback, not live (B075.md STABLE: not in live video). No code/player run; picture claims text-only, not frame-verified.

3 load-bearing claims, 0 duplicates vs B075.md/N-272:
1. **JSON clock is inferred and ~3.88s late vs plan, with no sport/transport cues to re-anchor by.** Beat B075 487.661–493.161 `INFERRED_PROVISIONAL_script_est_do_not_key`, voice `UNKNOWN_PLACED_CLIP_unmoved_shell`; plan B075 483.778–489.045, `voice65a.wav` @483.918, SPORT onset est 486.66 / TRANSport 487.79, labels entering 0.22s before each word. JSON cues contain only `say-boats-b075: 488.001` (estimated onset 488.171) — no say-sport/say-transport cue — and node times are film−2.1333, so label-sport opacity node 488.4577 = film 490.591, label-transport film 491.651. Decision: do not integrate on these keys; re-anchor whole stretch to placed Ravi take and add measured sport/transport cues, or label-vs-word contiguity is unverifiable. B075.md frontmatter also falsely says `gaps_open: 0` while listing gaps[0..2]+grounded — fix before PLAN trusts it.
2. **Carry is mean-only, and the end tableau is dimmed away under B075a/B076.** 12 `step-*-b075` dashed paths fade to 0.8 staggered from node 486.7667, but `sport-carry-dashed`/`transport-carry-dashed` are single precomputed mean paths translating (+31.5,+26.6) avg→origin — no individual boat step is ever carried, so "steps of their own → point toward sport/transport" is asserted by a mean, not shown per boat (plan §4.8: each group's copies carry, then average). Worse, sport/transport rays drop opacity 1→0.15 at node 496.5167–497.0167 (film 498.650–499.150, inside B075a 493.161–498.361→B076) and both labels exit film ~498.900–499.150, contradicting plan §4.9 calm legible hand-off and B075a's kinds tableau. Gap: carry copies or record mean-only deviation for Ravi; hold rays+labels full through B075a.
3. **Purpose colours in JSON do not match primary assignments, and patrol steps are redrawn in the sport/transport beat.** JSON sport `#D679A8`, transport `#73D3A7`, patrol steps `#5EB7E6`, cruise `#EAC56F`; primary (via N-272) sport (168,121,214)=`#A879D6`, transport (167,211,115)=`#A7D373`, patrol (230,183,94)=`#E6B75E`, home (111,197,234)=`#6FC5EA` — channels permuted, so B075 colours will not match B073/B074 home/patrol or later recurring-category reuse unless one palette wins. The 12 steps also include longship+trireme (patrol, already resolved B074) alongside sport/transport/home-cruise, so the "other boats" draw re-opens patrol instead of isolating the two new kinds. Decision: single shared purpose-colour table across stretches; scope B075 steps to sport+transport (patrol held, not redrawn).

Gaps: placed Ravi onsets/clip existence, live/sz-jobs JSON sync, player frames (label keep-out, px/frame, ≤5 labels), mean-vs-copies ruling, palette ruling, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-335,B075,CODE,17:19,17:22,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
