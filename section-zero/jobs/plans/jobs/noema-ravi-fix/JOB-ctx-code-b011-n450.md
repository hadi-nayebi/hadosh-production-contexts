---
id: N-450
row: CTX-CODE-B011
beat: B011
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:41 EST"
attempts: 1
report: JOB-ctx-code-b011-n450.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:38"
end: "17:41"
branch: muse/sz-jobs
plan_ready: no
---

# N-450 CODE B011 observe — sz-jobs B011.md + b011-015.json vs intended/ARC (read-only text, no code run)

ARC intended: 1D name-tag — one number (yacht = 4, relying on C006-010-6) serves as identifier, sets up B012 numbers-only trouble (C011-015-2); no 13-arrow view pre-computer. Preflight PASS: `sz-jobs/section-zero/jobs/plans/context/B011.md` + integrated `hidden_files/ravi-fix/integrated/section-zero/b011-015.json` (beats[B011] L7-47, tag nodes L2847-3150, signals/cues/assets/audio_runs L9067-9230) + root cue table in `integrated/section-zero-b001-035.final.json` L9497-9504, all plain-text read. Deduped vs N-432 (W primary cue map/materials/verification clock — not repeated; this audits doc↔JSON↔root fit).

CLAIMS (3 load-bearing, 0 duplicates):
1. **Clock split: tag animation cues fire ~2.8s before the beat/voice they illustrate.** Fragment beat B011 = 50.812–54.278, voice-11 = 50.987–53.267, narration "So one number can serve as a name tag." But fragment `cues:{}`/`tracks:{}` (L9116-9117) and root cues are tag-single 48.193, tag-number 48.453, tag-beautifully 49.093, tag-name 49.913, tag-tag 50.173, name-tag-cut 50.933 — the cord catch (tag-linen-loop catch track tag-name→tag-tag, L3019-3030) completes before the line starts, and cue words "single"/"beautifully" are not in the narration at all. Either beat/voice metadata was retimed without the tag cues, or picture intentionally precedes a shortened line; as written, word-sync cannot be claimed. Ravi ruling + retime (or documented offset) required before plan_ready. src: b011-015.json L10-18, L9116, L9143-9160; final.json L9497-9504
2. **Ravi-only depends on root switch; B011 Ravi take is a placeholder excluded from the re-measure set.** voice-11 default `asset: voice-11-revised` (Hadi), `voices:{hadi: voice-11-revised, ravi: ravi-b011}`; fragment assets register only ravi-b011..b015, ravi-b011 src `assets/audio/voice/placeholder-ravi/B011_ravi.wav` (sha256 87fbdc83…), no voice-11-revised asset entry. Signals re-measured on "NEW Ravi takes B012-B015" start at pulse-2-b012 — no B011 signal/pulse exists, so neither Ravi identity/duration vs the 2.28s window nor tag-cue sync to the Ravi wording is evidenced. One Hadi clip in Ravi-only = hard FAIL; verify root selects ravi-b011 and that placeholder is a real Ravi take. src: b011-015.json L9067-9115, L9118-9122, L9143-9160
3. **B011.md is stale-thin and its stated gap is now closable, but intended state remains draft.** B011.md: sources_read 0, gaps_open 2, "Live fragment b011-015.json not opened this pass (repo path 404)", only a CONCEPTS line (TEACHES C011-015-1) — yet the integrated fragment is locally reachable with full beat/nodes/voice, so the 404 gap should be closed by a doc update citing node ids (tag-eye/tag-stud/tag-linen-loop) rather than carried. Closing it does not make plan_ready: JSON purpose/on_screen_text_note/teaching-why all say "draft: needs Hadi", status "awaiting Hadi review", on_screen_text lists duplicate "4" (canoe/yacht/galleon/2/4/8/4) with no distinction between tick-4 and counter-4 despite visual.notes requiring numeral and plaque stay distinct. src: B011.md frontmatter+GAPS; b011-015.json L13, L20-36, L47

GAPS: cue/beat clock ruling, Ravi placeholder identity + root voice-mode selection unverified in player, B011.md fragment gap unclosed in doc, draft status unruled. gaps_closed=0, decision_changed=0, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-450,B011,CODE,17:38,17:41,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
