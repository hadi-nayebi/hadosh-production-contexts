---
id: N-470
row: CTX-CODE-B031
beat: B031
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:41 EST"
attempts: 1
report: JOB-ctx-code-b031-n470.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:41"
end: "17:45"
branch: muse/sz-jobs
---

# N-470 CODE B031 observe — live JSON beat is 2.77s word-map cross-fade, not B031.md's 7.77s radial re-trace (read-only text, no code run)

ARC intended: 2D plane → word map bridge; more vessel words join by direction so B032 can teach similar-direction = similar-meaning, then canoe/hovercraft counter-example motivates more numbers (story map: 2D tilt/lift → computer local space; B031 serves the direction=meaning setup, not a GAP). Preflight PASS: `sz-jobs/section-zero/jobs/plans/context/B031.md` + scene fragment `integrated/section-zero/b031-035.json` (beats[0]=B031) + plan `sz-jobs/section-zero/jobs/B031-035.md` all read as text; nothing executed/rendered.

3 load-bearing claims, 0 duplicates vs B031.md (its PICTURE/CONCEPTS/PROPOSED are radial-package based):
1. **B031.md picture/clock are stale vs live JSON — do not plan from them.** JSON B031 = 195.878–198.645 (2.767s), title "More vessel words", status "built in system (batch 7… awaiting Hadi review)"; plan B031-035.md:13 agrees (3D boats cross-fade into WORD MAP, chips stagger ~0.33s). B031.md instead describes radial frames 5858–6090 (7.77s, 12 pins re-traced, no new labels) and lists clock/STABLE as open gaps with final_script start 210.31. That is the ChatGPT-cut radial package, not the live build: in live, new chips DO arrive and clock is measured. Decision: B031.md gaps "clock unmeasured / live unsynced" are closable from JSON+plan; its clutter/density PROPOSED (12 traces in 7.8s) must be re-judged against 2.77s cross-fade + stagger, not carried forward.
2. **Chip count disagrees 12 (JSON) vs 14 (plan) — resolve before any chip re-typeset/layout job.** JSON: visual.notes "Seven new plaques… beginning with coracle" + layer why "five known boats… then seven new vessel words" = 12; on_screen_text lists exactly 12 vessel words; node ids chip-{canoe,kayak,coracle,longship,trireme,carrack,galleon,yacht,runabout,speedboat,houseboat,hovercraft} = 12. Plan B031-035.md:13 says "5 known… then 9 more chips" = 14, and :89 budgets "all 16 chip assets (14 cream + teal + amber)" at cap ≥34px. Implementing either source literally breaks the other (layout fit, stagger timing in 2.767s, B032 ray pairs). PLAN must name the 2 missing/extra words or correct the plan count; CODE must not author 14-chip layout against 12-chip JSON.
3. **B031 cross-fade is cross-fragment and its voice identity is unstated in JSON — Ravi-only audit cannot pass from the beat record.** Fragment owns wordmap-names/word-map/snapshot + B031–B035 voice (plan :7), but JSON B031 layers reference props vessels, arrows/arrow-*, pulses, plane-marks/*, plane-labels owned by b021-025/b026-030 — the objects→words transition (the ARC point: rays/directions carry meaning, chips replace 3D objects) fails if those fragments' fade keys drift, and no single fragment verifies it. Audio: beat clips=["voice-031"], audio.voice points to `assets/voice/lines/B031_add-more-vessel-words.wav`, purpose + on_screen_text_note both "draft: needs Hadi"; a `placeholder-ravi/B031_ravi.wav` exists in integrated assets but the beat record does not state which voice voice-031 resolves to. Per Ravi-only zero rule, identity must be audited clip-level in player/root audio_runs, never inferred from this JSON.

Gaps: B031.md needs live-sync rewrite (clock/STABLE/PICTURE), 12-vs-14 chip count unresolved, cross-fragment fade verification unowned, voice-031 identity + Hadi draft fields open, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-470,B031,CODE,17:41,17:45,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
