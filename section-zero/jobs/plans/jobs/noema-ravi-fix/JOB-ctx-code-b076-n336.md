---
id: N-336
row: CTX-CODE-B076
beat: B076
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:24 EST"
attempts: 1
report: JOB-ctx-code-b076-n336.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:21"
end: "17:24"
branch: muse/sz-jobs
---

# N-336 CODE B076 observe (read-only text, no code run)

ARC intended: ARC-9 house tour duplicating boat sequence — cabin+manor recall at house tip, both share house direction, local positions distinct; materials separation is B077, must not leak. 13-arrow rule in force. Src: `sz-jobs/.../plans/context/B076.md`, `sz-jobs/.../jobs/B076-080.md` §0.3/§1/§4.3, N-273 (W).

Preflight: PASS for text — B076.md read; sz-jobs JSON `jobs/J0118-values-merge/work128/sc/section-zero/b073-077.json` and staged `hidden_files/p076-exec/stage/.../b073-077.json` read as text. No code/player run; picture claims text-only, not frame-verified. B076.md STABLE: not in live video.

3 load-bearing claims, 0 duplicates vs B076.md/N-273:
1. **sz-jobs JSON has no B076 picture at all, and the only staged picture is on a clock ~10.8s away with a null voice shell.** sz-jobs `b073-077.json`: `"nodes": {}, "signals": {}, "cues": {}, "tracks": {}` — only beat B076 509.201–516.367, Ravi asset `ravi-b076` 6.269s, `voice-b076` 509.301–515.570. Staged p076 beat B076 498.361–505.261 `INFERRED_PROVISIONAL_script_est_do_not_key`, voice `UNKNOWN_PLACED_CLIP_unmoved_shell`, asset `voice-shell-b076` src null `do_not_integrate_until_copied_verbatim`; its whole group ends 510.0277 and `say-house-b076` cue 503.761 (est. final-house onset 503.931) vs sz-jobs voice ending 515.570. Decision: nothing here is integratable as-is; re-key staged nodes onto measured 509.201 clock (or rule which clock wins) before any merge, else cabin/manor/pulse land ~11s before their words. B076.md frontmatter also falsely says `gaps_open: 0` while listing gaps[0..2]+grounded — fix before PLAN trusts it.
2. **Cabin/manor enter ~2s before they are named and exit before "share" lands.** Staged node times: `wire-cabin-b076`+label full 498.5777 (+0.22 into beat), `wire-manor-b076`+label full 499.6077 (+1.25), both out 503.3167–503.5667 (+5.21 of 6.9s beat). Plan §4.3: cabin enters 491.10–491.40, 0.46s before TIMber 491.56 (+2.06 into beat); manor 492.47–492.72, 0.30s before STONE 492.77 (+3.43); props stay through B077 house-map exit. As staged, both props pre-empt their naming (temporal contiguity inverted — viewer sees answers during "We can read the house map the same way") and vanish before the shared-direction claim/pulse at cue 503.761 completes. Gap: re-time entries to word−0.2..0.46s on placed Ravi onsets; hold props+labels through "share the direction for house" into B077.
3. **Label/direction budget forces deleting ARC carry, and arrow count is 12 members + 12 material duplicates, never 13.** Staged readme: "Label budget <=5/frame… purpose+boatness exit B076 decision-7 proposal pending Ravi ruling; cabin/manor off at exit; cluster material-coloured at exit". B076 tableau needs house+timber-cabin+stone-manor plus carried boatness/patrol/sport/transport (plan §0.3 five named directions continue, no exit) = 7 labels — either ≤5 is violated or boatness/purpose directions the ARC carry depends on are exited on an unruled proposal. Cluster nodes are `house-cluster-00..11` (12, house #D8B986) each duplicated as `-wood/-brick/-stone` material copy (24 shaft nodes + tips) — no 13th member arrow exists in code, so 13-arrow compliance depends entirely on whether house-arrow counts and material copies never co-draw; neither is stated in JSON. Decision for Ravi: rule label budget vs five-direction carry, and 13th-arrow construction, before PLAN.

Gaps: placed Ravi word onsets, clock ruling (509.201 vs 498.361), live/sz-jobs sync, player frames (keep-out, px/frame, label count), 13th-arrow + label-budget rulings, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-336,B076,CODE,17:21,17:24,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
