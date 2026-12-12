---
id: N-367
row: CTX-CODE-B107
beat: B107
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:28 EST"
attempts: 1
report: JOB-ctx-code-b107-n367.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:25"
end: "17:28"
branch: muse/sz-jobs
---

# N-367 CODE B107 observe (read-only text, no code run)

ARC intended: bank-by-river payoff of B105 same-word/context → B106 bank-as-money at computer → B107 "Meet me at the bank… here by the river, where would you go?", feeding B108 attention (B107.md hadi_direction ENDING: bank→river kept, prediction named not taught; N-304 ARC-16 stay-inside vs locked river-exit conflict OPEN — context only, not re-claimed). 13-arrow rule in force for local views; this beat is the river exit, so no local arrow view is specified.

Preflight: PASS for text — `plans/context/B107.md` read; scene JSON `jobs/J0118-values-merge/work128/sc/section-zero/b102-107.json` B105–B108 + voice-b107 read as text, second copy `jobs/J0125-p086v082/frag_new/b102-107.json` B107/voice-b107 compared as text. No code/player run; picture claims text-only, not frame-verified. B107.md STABLE: not in live video. Primary W blocker stands (N-304 SKIP, grounded/continuity absent) — not repeated as a claim.

3 load-bearing claims, 0 duplicates vs B107.md/N-304:
1. **No picture exists for B107 — Ravi voice over an empty fragment, and the visual note splices two different cuts.** Fragment `nodes:{} signals:{} cues:{} tracks:{}`, `on_screen_text:[]`. Note: "Current cut. The existing window-to-river movement plays under the original narration and score. The added river sound effect was removed from the mix. Earlier cut. Continue the same camera move across the sill. The canoe, water and far shore become clear…" No named inherited subtree/clip supplies window, sill, canoe, water, shore, or the camera move, and current-vs-earlier cut is unresolved in one note; `sfx:[]`/`sfx_note:"not inventoried"` and music "not inventoried per beat" leave the removed-river-sfx decision unencoded. Decision: PLAN must name the inherited cut subtree/clip and pick one cut's move, or author window→sill→river nodes; integrating as-is ships placeholder voice (807.884–812.684, J0118 clock) over nothing.
2. **The coded timing defeats the note's own hold, and no onset is keyable.** Beat 807.784–813.184 (5.40s), voice 4.80s ending 812.684, leaving 0.50s before B108 starts — but the note ends "Let the river view hold after the final question." Half a second is not a hold, and with `cues:{}` there are no measured onsets for "bank" / "by the river" / "where would you go?" to key the sill crossing or river reveal to, nor a named continuity link from B106's CRT/workshop/casements pull-back into B107's window move. Decision: extend B107 or trim B108 entry to give a real post-question hold, add measured word cues from the placed take, and name the B106→B107 inherited camera/subtree.
3. **Two JSON copies disagree on clock/voice schema; neither is named authoritative.** J0118: B107 807.784–813.184, voice 807.884–812.684, `voice_mode:"ravi (hadi take exists… P063 adds the hadi variant)"`, Hadi take cited at `assets-intake/grounded/takes/voice93.wav` (absent on this machine, N-304). J0125 frag_new: 801.237–806.637 (6.547s earlier, same duration) and adds `voices:{hadi:null, ravi:"ravi-b107", previous:null}` absent in J0118 — an unlocked hadi-variant path in a Ravi-only-sensitive stretch. B107.md compounds it: `gaps_open:0 sources_read:0 plan_ready:no` while listing gaps[0..2]. Decision: name one authoritative copy/clock, lock voice_mode=ravi with no hadi variant here, fix gaps_open.

Gaps: authoritative copy/clock, inherited cut clip/subtree + current-vs-earlier choice, placed Ravi word onsets, post-question hold length, river-sfx/music inventory, continuity/grounded primary (N-304), player frames (river legibility, label check), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-367,B107,CODE,17:25,17:28,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
