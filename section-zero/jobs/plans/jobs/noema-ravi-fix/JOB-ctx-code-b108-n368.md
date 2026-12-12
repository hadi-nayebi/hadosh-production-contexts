---
id: N-368
row: CTX-CODE-B108
beat: B108
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:29 EST"
attempts: 1
report: JOB-ctx-code-b108-n368.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:25"
end: "17:29"
branch: muse/sz-jobs
---

# N-368 CODE B108 observe — narration/clock/voice placed, picture unexecutable here, ID collision with parked U09 (read-only text, no code run)

ARC intended: ending setup — word directions not pure → learned attention space → prediction named, not taught, leave the computer (Hadi 2026-12-11 03:30 ENDING, `plans/context/B108.md` hadi_direction[3]; `jobs/DECISIONS.md:217`). B108/B109 wording Ravi-drafted, Hadi to judge in context; ending A/B/C choice is Hadi's — this pass decides nothing about the ending.

Preflight: PASS for text — `plans/context/B108.md` + `B109.md` read; scene JSON `jobs/J0118-values-merge/work128/sc/section-zero/b102-107.json` B107–B109 read (only local copy containing B108; `_readme`: "B108-B109 added by P068/J0107 (P089 ending)"); `jobs/JOBS.md:211` J0226 and `jobs/B087-107.md` B108 rows read. No code/player run; the actual B108 build branch `muse/sz-b108-109` is not checked out here, so picture claims are text-only.

3 load-bearing claims, 0 duplicates:
1. **Narration, clock and Ravi voice are placed and contiguous; the picture is not executable in this fragment.** JSON B108 narration matches `B108.md` verbatim ("So a word's direction is never quite pure… how much of every earlier word each new word should carry"), start 813.184 = B107 end, end 822.778 = B109 start; `voice-b108` asset `ravi-b108` placed 813.284–822.278, gain 0.861, voice_mode ravi (no Hadi take of current wording). But the fragment ships `nodes:{} signals:{} cues:{} tracks:{}`, so the visual note ("Faint threads run from earlier words into 'bank'; thickness shows how much…") has zero executable nodes/cues here. The real build is J0226 on `muse/sz-b108-109@3aa3be8`, status paused, VERIFY render still pending — and its resume note keys frames 806.6–829.7, which no longer matches this clock (B108 813.184–822.778, B109 to 836.258), so that verify range is stale. Decision: nobody marks B108 built from this fragment; re-key J0226 verify to 813.2–836.3 on fresh live before any PASS.
2. **Beat-ID collision: "B108" means two incompatible beats in the repo.** `jobs/B087-107.md:13,54,145` reserves B108+ for the parked U09/U10 attention unit of the *next* video ("Attention + Prediction are NOT in this video… B108+ stays reserved"), where B108 = river sentence "After paddling for an hour, I pulled my canoe onto the bank" with bank's arrow borrowing from neighbours. Current JSON/context B108 = the attention-space ending inside this video. A worker grepping B108 hits both and can build the parked beat into the ending slot (or vice versa). Decision: mark the B087-107 §5 B108 row superseded/renumber the parked unit before any B108 PLAN/EXECUTE claim; until then every B108 job must state which B108 it means. Which ending ships remains Hadi's call — not decided here.
3. **ARC/13-arrow gap: narration announces an attention *space*, picture spec is threads with no local-space anchor.** B108 `on_screen_text: []`, `motifs: []`, visual note only faint threads into "bank" — no 13-arrow local view, no labelled axes, nothing tying "attention space" to the film's established space language, and threads run into "bank" while narration says "each new word" carries earlier ones (bank is the carried-into word only if the sentence order is staged, which no node does). This is exactly the unbuilt seam J0226 was to rough in. Decision: PLAN must specify the 13-arrow local-space staging (or record a Hadi ruling that threads-only is intended) and stage sentence order so "new word" is visible; do not integrate voice-over-empty-fragment as an ending.

Gaps: `muse/sz-b108-109` branch not local (picture unverified), W/C passes pending (`B108.md` gaps[0..2]), H pass memory-only, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-368,B108,CODE,17:25,17:29,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
