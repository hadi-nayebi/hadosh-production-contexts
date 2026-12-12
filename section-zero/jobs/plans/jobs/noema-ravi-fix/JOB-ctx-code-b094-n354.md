---
id: N-354
row: CTX-CODE-B094
beat: B094
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:27 EST"
attempts: 1
report: JOB-ctx-code-b094-n354.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:23"
end: "17:27"
branch: muse/sz-jobs
---

# N-354 CODE B094 observe incl. b094e–h ness highway (read-only text, no code run)

ARC intended: ARC-12 language space — B094 names the text calculator (change input → output direction changes), then tree burst B094a–d, then ness highway B094e–h (boat+ness add → ness moves to house → phrases point same way → roads join "things people make", sort by newness toward inventions), payoff B094i–j. Src: `plans/context/B094.md`–`B094j.md` narration + hadi_direction ARC-LOCK/NESS-HIGHWAY/NESS-SEQ/BOATNESS-PLANT; N-291 ARC/sequence line. 13-arrow rule in force for local views.

Preflight: PASS for text — B094*.md (B094, a–j) read; scene JSON `sz-jobs/.../J0118-values-merge/work128/sc/section-zero/b093-094d.json` (271 lines) + `b094e-094j.json` (265 lines) read, second copies `J0125-p086v082/frag_new/` (301/295 lines) diffed as text. No code/player run; picture claims text-only, not frame-verified. All B094* STABLE: not in live video.

3 load-bearing claims, 0 duplicates vs B094*.md/N-291/N-353:
1. **Calculator + entire ness highway ship as voice over empty fragments — not even B094's title is placed.** Both JSONs: `nodes:{} signals:{} cues:{} tracks:{}`, every beat `on_screen_text:[]`. B094's visual note promises "'Text calculator' appears above the example. Reuse the input words, the combined direction and the contrasting result" — no title node, no input/result nodes, no named inherited subtree supplies them (extends N-291 D12: the JSON lacks even the title the cut had). B094e–h visual notes are only "New beat: built by its stretch job (PLN-P062 §2)" — no road/wagon/perpendicular-ness/join/sort spec in the fragment at all. Integrating as-is plays ~64s (B094 685.659 → B094j 749.567, J0118 clock) of Ravi placeholder voice with zero calculator event, zero vector addition, zero road join. Decision: P082/P083 must author nodes+cues (input swap keyed to "Change what goes in", boat+ness add, ness detach/move preserving the same arrow, roads join + newness sort) or explicitly inherit a named prior subtree; do not integrate voice-only.
2. **B094e–g lecture as fact what the direction fields say must stay indirect and never be claimed.** BOATNESS-PLANT (B094e.md): payoff "indirectly in one ride B094e–B094j, never lectured"; NESS-SEQ honesty: "never claim model knows boatness, houseness". Yet narration asserts "boat is a token, ness is a token, and their directions simply add" (e), "Move that part to house: houseness" (f), "Each phrase points the same way" (g) — tokenization and houseness stated as model facts, src:none, with the only sketch caveat in the stretch spent on tree origins at B094d, none in e–h. Conflict stays OPEN (not worker-resolved): either reword e–g toward the indirect ride + an honesty caveat, or record a Hadi ruling superseding BOATNESS-PLANT/NESS-SEQ before voice is treated as final (current takes are Ravi placeholders, `voice_mode:"ravi"`, no Hadi take).
3. **Two JSON copies disagree on clock/schema and B094e–h context docs fail the frontmatter gate.** J0118: B094 685.659–691.185, B094e 712.615–719.148, B094h 729.993–736.272. J0125 frag_new: same durations 6.547s earlier (B094 679.112–684.638, e 706.068–712.601, h 723.446–729.725) and adds `voices:{hadi:null, ravi:"ravi-b094…", previous:null}` per clip, absent in J0118. Neither copy is named authoritative, and with `cues:{}` no add/remove/move/join/sort onset is keyable in either. Metadata compounds it: B094.md frontmatter `gaps_open:0 sources_read:0 plan_ready:no` while listing gaps[0..2]; B094a–j.md have no frontmatter at all, so e–h are invisible to the script-readable dashboard gate. Decision: name one authoritative copy/clock, add measured word cues from placed takes, fix gaps_open and add r-022 frontmatter to B094a–j.

Gaps: authoritative copy/clock, placed Ravi word onsets, current-cut frames (C pass), grounded/ primary (N-291 blocker stands), player frames (13-arrow count, road/label legibility), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-354,B094,CODE,17:23,17:27,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
