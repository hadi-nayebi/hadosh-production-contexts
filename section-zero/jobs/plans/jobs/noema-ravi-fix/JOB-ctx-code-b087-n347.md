---
id: N-347
row: CTX-CODE-B087
beat: B087
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:25 EST"
attempts: 1
report: JOB-ctx-code-b087-n347.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:22"
end: "17:25"
branch: muse/sz-jobs
---

# N-347 CODE B087 observe (read-only text, no code run)

ARC intended: ARC-12 language space — question beat only: "The word boat points us toward boatness. Can a phrase take us there too?"; combining a phrase's word directions is B088 ("A vessel made to travel on water. Each word brings its own direction."), landing same idea is later. Src: `plans/context/B087.md` + `B088.md` narration; N-284 ARC/staging. 13-arrow rule in force if local view shown.

Preflight: PASS for text — B087.md read; scene JSON `sz-jobs/.../J0118-values-merge/work128/sc/section-zero/b086b-087.json` and second copy `J0125-p086v082/frag_new/b086b-087.json` read/diffed as text. No code/player run; picture claims text-only, not frame-verified. B087.md STABLE: not in live video; plan_ready:no.

3 load-bearing claims, 0 duplicates vs B087.md/N-284:
1. **JSON has no picture for B087 — voice over an empty fragment.** `nodes:{} signals:{} cues:{} tracks:{}`, `on_screen_text:[]` ("draft: needs Hadi … not frame-verified; other labels not inventoried"). The visual note's staging — English gold ray into existing dictionary diagram, word boat returning on its spoken name, phrase covered — has zero executable nodes/cues/labels in either copy, and no recorded inheritance of a named prior-stretch subtree. Decision: integrating as-is ships Ravi placeholder voice with no gold ray, no boat label, no dictionary diagram, no covered phrase; PLAN must author nodes+cues or explicitly inherit a named subtree.
2. **Two copies disagree on the clock by 6.547s, no cues key the spoken pulses, and voice_mode is nonstandard.** J0118: B087 642.326–647.466, voice 642.426–646.666. J0125 frag_new: 635.779–640.919 (same 5.14s duration, shifted; also adds `voices:{hadi:null,ravi:…}` blocks J0118 lacks). No cues in either, so boat / boatness / phrase onsets are unkeyable and wrong-copy choice misplaces the stretch. B087 alone carries `voice_mode:"ravi (hadi take exists, see beat audio.voice; P063 adds the hadi variant)"` vs plain `"ravi"` on B086b–e — a strict Ravi-only string audit would flag/miss this clip. Decision: name one authoritative copy/clock, normalize voice_mode to the enum with hadi-variant noted elsewhere, add measured say-boat/say-boatness/say-phrase cues from placed Ravi take.
3. **Visual field embeds two stagings that contradict each other and N-284's authored staging, with open items unruled.** Current-cut note: "The phrase remains covered until the next beat." Earlier-cut note in same field: "introduce the dictionary card with boat still visible as the narration asks whether a phrase can take us there" — card introduced here, not covered. N-284's `next-session.md` staging instead shows the entire phrase 'the concept of boatness' above the held arrow as the unanswered question. Status still: purpose "draft: needs Hadi", "Open: Hadi comment #31/#32 (B087 side) — deferred, out of scope", no ruling in JSON or B087.md; B087.md frontmatter `gaps_open:0 sources_read:0` while listing gaps[0..2] (W unread, C unkeyed, H memory-only). Decision: rule covered-vs-shown phrase and #31/#32 before PLAN, quarantine earlier-cut staging from build field, fix gaps_open; do not combine phrase directions here (B088 owns it).

Gaps: authoritative copy/clock, placed Ravi word onsets, covered-vs-shown phrase ruling, #31/#32 ruling, current-cut frames (C pass), player frames (13-arrow count, label legibility), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-347,B087,CODE,17:22,17:25,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
