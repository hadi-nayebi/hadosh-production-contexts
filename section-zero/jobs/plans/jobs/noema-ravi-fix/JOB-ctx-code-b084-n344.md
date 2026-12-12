---
id: N-344
row: CTX-CODE-B084
beat: B084
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:24 EST"
attempts: 1
report: JOB-ctx-code-b084-n344.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:21"
end: "17:24"
branch: muse/sz-jobs
---

# N-344 CODE B084 observe (read-only text, no code run)

ARC intended: ARC-12 language space — single boat→barco landing only ("In English, it's boat. In Spanish, it's barco. See where the Spanish example lands."); recognizability verdict is B085, translation step/casa B086a, neither leaks here. Src: `plans/context/B084.md` narration + hadi_direction LANG; N-281 ARC line. 13-arrow rule in force for local views.

Preflight: PASS for text — B084.md read; scene JSON `sz-jobs/.../J0118-values-merge/work128/sc/section-zero/b083-086a.json` (235 lines) and second copy `J0125-p086v082/frag_new/b083-086a.json` read/diffed as text. No code/player run; picture claims text-only, not frame-verified. B084.md STABLE: not in live video.

3 load-bearing claims, 0 duplicates vs B084.md/N-281:
1. **The JSON has no picture at all for B084 — voice over an empty fragment.** `nodes:{} signals:{} cues:{} tracks:{}`, `on_screen_text:[]` ("not frame-verified; other labels not inventoried"), `motifs:[]` (B083/B085 carry M13). The visual note's promise — "approach English and Spanish through that same atlas; matching gold rays and their words appear on the spoken examples" — has zero executable nodes/cues/labels in either copy. Title/purpose also misname the beat "English as one neighborhood — draft: needs Hadi", not the boat→barco landing. Decision: integrating this fragment as-is ships Ravi placeholder voice (595.805–602.485) with no gold rays, no boat/barco words, no landing; PLAN must author nodes+cues or explicitly inherit a named prior-stretch subtree — neither is recorded.
2. **Two JSON copies disagree on the clock by 6.547s and neither keys the three spoken pulses.** J0118 copy: B084 595.705–602.985, voice 595.805–602.485. J0125 frag_new: B084 589.158–596.438, voice 589.258–595.938 (same 7.28s duration, shifted). No cues in either, so English/boat, Spanish/barco, lands onsets are unkeyable from JSON and a builder picking the wrong copy misplaces the whole stretch. B084.md compounds it: frontmatter `gaps_open:0 sources_read:0 plan_ready:no` while listing gaps[0..2] (W unread, C unkeyed, H memory-only). Decision: name one authoritative copy/clock before PLAN; add measured say-boat/say-barco/say-lands cues from the placed Ravi take; fix gaps_open.
3. **Visual notes embed two contradictory stagings and an unresolved decision, in beat order that would collapse the sentence.** Current-cut note: start wide, approach both, rays+words on spoken examples. Earlier-cut note in same field: "Reveal the Spanish neighborhood first. Its gold direction and barco label arrive together on the word" — barco pictured before English/boat is named, erasing the English→Spanish→lands sequence the narration teaches. Status still carries open Hadi comment #28 (language-space entry/Google; "gold-ray link proposed, no Google") with no ruling recorded in JSON or B084.md. Decision: delete or quarantine the earlier-cut staging from the build field, record #28 ruling, and stage strictly boat first, barco second, landing hold last (B085 owns recognizability).

Gaps: authoritative copy/clock, placed Ravi word onsets, current-cut frames (C pass, separate-fans vs shared-atlas), #28 ruling, player frames (13-arrow count, label legibility), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-344,B084,CODE,17:21,17:24,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
